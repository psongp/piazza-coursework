\# Piazza



A topic-based discussion platform developed for the Advanced Cloud Computing module at Birkbeck.



\## Current Implementation



FastAPI application with a working health check endpoint.



\## Installation



Create a virtual environment:



python -m venv .venv



Install dependencies:



.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt



\## Running the Application



.\\.venv\\Scripts\\python.exe -m uvicorn main:app --port 8000



\## Health Check



http://127.0.0.1:8000/health



Expected response: {"status": "ok"}



\## API Documentation



http://127.0.0.1:8000/docs

