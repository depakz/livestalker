from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import json
import asyncio

app = FastAPI(title="LiveStalker OSINT Dashboard API")
BASE_DIR = Path(__file__).resolve().parent
FRONTEND_FILE = BASE_DIR / "frontend" / "index.html"

# Enable CORS so your frontend (React/Vue) can talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/", response_class=FileResponse)
async def frontend_dashboard():
        if not FRONTEND_FILE.exists():
                raise HTTPException(status_code=404, detail="Frontend file not found")
        return FileResponse(FRONTEND_FILE)


@app.get("/api")
async def api_info():
    return {
        "name": "LiveStalker OSINT Dashboard API",
        "status": "ok",
        "docs": "/docs",
        "frontend": "/",
        "search_example": "/api/search?name=John%20Doe",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


async def run_osint_search(name: str):
    """
    Triggers the Node.js OSINT bot and returns gathered intelligence.
    """
    if not name:
        raise HTTPException(status_code=400, detail="Target name is required")

    try:
        process = await asyncio.create_subprocess_exec(
            "node",
            "index.js",
            name,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(BASE_DIR),
        )

        stdout, stderr = await process.communicate()

        if process.returncode != 0:
            raise HTTPException(
                status_code=500,
                detail=f"Node process failed with exit code {process.returncode}: {stderr.decode().strip()}",
            )

        if stderr:
            print(f"Extraction Warning: {stderr.decode().strip()}")

        try:
            output_lines = [line for line in stdout.decode().split("\n") if line.strip()]
            results_data = json.loads(output_lines[-1])
        except Exception:
            results_data = {
                "message": "Search initiated",
                "raw_output": stdout.decode(),
            }

        return {
            "status": "success",
            "target": name,
            "data": results_data,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/search")
async def perform_search(name: str = Query(..., min_length=1, description="Target name")):
    return await run_osint_search(name.strip())


@app.get("/search")
async def perform_search_legacy(name: str = Query(..., min_length=1, description="Target name")):
    return await run_osint_search(name.strip())


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
