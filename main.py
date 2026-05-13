from pathlib import Path
import uvicorn
from dotenv import load_dotenv
from Api.server import app

PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
