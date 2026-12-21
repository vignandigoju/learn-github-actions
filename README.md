# learn-github-actions

A small React + FastAPI project for practising GitHub Actions.

- `frontend/` – React page (Vite) that calls the backend
- `backend/` – FastAPI app with tests; `/weather` calls the free Open-Meteo API
- `.github/workflows/ci.yml` – tests and builds both apps on every push and pull request
- `.github/workflows/weather-snapshot.yml` – calls the public API on a schedule or on demand

## Run the backend locally

    cd backend
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt -r requirements-dev.txt
    pytest
    uvicorn app.main:app --reload    # http://localhost:8000/docs

## Run the frontend locally

    cd frontend
    npm install
    npm run dev                      # http://localhost:5173
