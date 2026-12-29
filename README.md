# CloudOps 360 • Day 1

Local learning lab with synthetic cricket kit orders. No authentication or payments. Keep it on localhost.

## Run on Windows
Start Docker Desktop with Linux containers and Compose v2. Extract the entire ZIP. Open PowerShell inside CloudOps-360 and run:

    .\start.cmd

The script generates .env only on first launch, builds images and waits for the APIs. Internet access is needed to download dependencies. Keep .env private and retain it for the existing database.

Open http://localhost:8080 and order two bat grips. Expect ₹298. Record the order number.

    Invoke-RestMethod http://localhost:8080/api/orders
    docker compose down
    docker compose up -d --wait
    Invoke-RestMethod http://localhost:8080/api/orders

Check that the same ID and total remain. The named data volume keeps PostgreSQL records across container recreation. Adding -v to down removes that volume and its data.

## Learn the stack
Nginx serves the React build and routes requests to product or order over the Compose network. Both FastAPI containers use internal port 8000 in separate containers and share one codebase selected by ROLE. Only Nginx publishes a host port. Each order contains one type of item. The database calculates totals from the stored price.

    docker compose ps
    docker compose logs --tail=30 order
    docker compose exec product python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:8000/metrics').read())"

Stop the order service with docker compose stop order and request the orders endpoint. Observe the failure. Run docker compose start order and retry. Use docker compose down to stop the lab.

## Optional API tests
From this folder in a Python 3.12 virtual environment run:

    python -m pip install fastapi==0.115.12 httpx==0.28.1
    python api/test.py

These tests substitute SQLite. Use the Windows order check for PostgreSQL integration.

## Next milestones
Commit only after checking git status and verifying .env is ignored. The PDF in docs is the longer plan. This starter combines frontend and Nginx and uses a shared API image definition. Adapt the example Kubernetes service names accordingly. Kubernetes, cloud deployment, CI and dashboards are future work.
