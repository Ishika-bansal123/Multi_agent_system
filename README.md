# Multi-Agent Research System

## Run locally in VS Code (Windows)

Install Python 3.10 or newer and Node.js 20.19+ or 22.12+ with npm. Open this
folder in VS Code using **File → Open Folder**. Open two PowerShell terminals.

### Terminal 1 — backend

From the project root run

~~~powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
code .env

uvicorn app:app --reload --port 8000
~~~

Enter your Google Gemini and Tavily API keys in backend/.env and save it.
If you already have the keys in the original project, you can copy that
backend/.env instead. Keep this file private.

~~~powershell
.\.venv\Scripts\python.exe -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
~~~

Check http://127.0.0.1:8000/health or http://127.0.0.1:8000/docs.

### Terminal 2 — frontend

From the project root run

~~~powershell
cd frontend
npm.cmd ci
npm.cmd run dev
~~~

Open http://localhost:5173. Leave both terminals running. Turn demo mode off
to send a real research request. Real research uses your API keys and may incur
provider charges.

## How the connection works

The browser sends POST /api/research to Vite. Vite removes the /api prefix
and forwards the request to http://127.0.0.1:8000/research. No frontend .env
file is needed locally. Remove any old VITE_RESEARCH_API_URL override from
frontend/.env or frontend/.env.local and restart Vite if you add one.

To check the proxy, open http://localhost:5173/api/health. It should return
{"status":"ok"}. If it fails, check that the backend is running on port 8000.
If research fails after health succeeds, inspect the backend terminal for the
provider error and check your keys, network access and provider quota.

For a deployed frontend, set VITE_RESEARCH_API_URL to the full public backend
research URL at frontend build time. Configure FRONTEND_ORIGINS in the backend
environment with the deployed frontend origin, without a path. The Vite dev
proxy is available only during local development.

## Tests

From the backend directory, after installing dependencies

~~~powershell
.\.venv\Scripts\python.exe -m unittest test_app
~~~

These tests mock the research pipeline and do not call paid services.
