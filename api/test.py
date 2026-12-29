import os, sqlite3, tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from main import create_app
with tempfile.TemporaryDirectory() as folder:
    os.environ["TEST_DB"] = folder+"/test.db"
    db = sqlite3.connect(os.environ["TEST_DB"])
    db.executescript(Path("init.sql").read_text().replace("GENERATED ALWAYS AS IDENTITY",""))
    db.close()
    p = TestClient(create_app("product"))
    o = TestClient(create_app("order"))
    assert p.get("/ready").status_code == 200
    assert len(p.get("/api/products").json()) == 3
    def buy(i,q):
        return o.post("/api/orders", json={"product_id":i,"quantity":q})
    assert buy(1,0).status_code == 422
    assert buy(100,1).status_code == 404
    assert buy(2,2).json() == {"id":1,"total":298}
    assert TestClient(create_app("order")).get("/api/orders").json()[0]["total"] == 298
    print("API checks passed (SQLite)")
