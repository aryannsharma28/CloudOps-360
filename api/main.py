import os
from contextlib import closing
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

def connect():
    if os.getenv("TEST_DB"):
        import sqlite3
        return sqlite3.connect(os.environ["TEST_DB"])
    import psycopg
    return psycopg.connect(host="db", dbname="shop", user="shop",
                           password=os.environ["POSTGRES_PASSWORD"], connect_timeout=3)

class Item(BaseModel):
    product_id: int = Field(gt=0, strict=True)
    quantity: int = Field(ge=1, le=20, strict=True)

def create_app(role):
    api = FastAPI(title=role)
    count = 0

    @api.middleware("http")
    async def requests(request, call_next):
        nonlocal count
        if request.url.path.startswith("/api/"):
            count += 1
        return await call_next(request)

    @api.get("/health")
    def health():
        return {"status": "alive"}

    @api.get("/ready")
    def ready():
        try:
            with closing(connect()) as db:
                db.execute("SELECT id FROM products LIMIT 1")
                db.execute("SELECT id FROM orders LIMIT 1")
        except Exception:
            raise HTTPException(503, "Database unavailable")
        return {"status": "ready"}

    @api.get("/metrics", response_class=PlainTextResponse)
    def metrics():
        return f'cloudops_requests_total{{service="{role}"}} {count}\n'

    if role == "product":
        @api.get("/api/products")
        def products():
            with closing(connect()) as db:
                return [dict(id=i, name=n, price=p) for i,n,p in
                        db.execute("SELECT id,name,price FROM products ORDER BY id")]
    elif role == "order":
        @api.get("/api/orders")
        def orders():
            with closing(connect()) as db:
                return [dict(id=i, name=n, quantity=q, total=t) for i,n,q,t in
                        db.execute("""SELECT o.id,p.name,o.quantity,o.total FROM orders o
                        JOIN products p ON o.product_id=p.id ORDER BY o.id DESC LIMIT 50""")]

        @api.post("/api/orders", status_code=201)
        def place(item: Item):
            sql = """INSERT INTO orders(product_id,quantity,total)
                     SELECT id,%s,price * %s FROM products WHERE id=%s RETURNING id,total"""
            if os.getenv("TEST_DB"):
                sql = sql.replace("%s", "?")
            with closing(connect()) as db:
                row = db.execute(sql,(item.quantity,item.quantity,item.product_id)).fetchone()
                if not row:
                    raise HTTPException(404, "Unknown product")
                db.commit()
                return dict(id=row[0], total=row[1])
    else:
        raise ValueError(role)
    return api

app = create_app(os.getenv("ROLE", "product"))
