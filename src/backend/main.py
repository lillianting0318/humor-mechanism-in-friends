"""
main.py
-------
Entry point for the Friends Corpus FastAPI server.

Usage
-----
Run from the backend directory:
python main.py

Then it will open browser at:
    http://localhost:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import search
import webbrowser
import threading
import uvicorn

def open_browser():
    webbrowser.open("http://localhost:8000/docs")

if __name__ == "__main__":
    threading.Timer(1.0, open_browser).start()
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

app = FastAPI(title="Friends Corpus Interface", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# Register the search router — all endpoints will be prefixed with /api
app.include_router(search.router, prefix="/api")

@app.get("/")
def root():
    """Health check — confirms the server is running."""
    return {"status": "ok", "message": "Friends Corpus API is running."}
