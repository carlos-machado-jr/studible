from fastapi import FastAPI
from app.api.routes import process, health
import logging
from dotenv import load_dotenv
load_dotenv()

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

app = FastAPI(title="Studible API - Agents", version="0.1.0")

# Incluir routers
app.include_router(health.router)
app.include_router(process.router)

@app.get("/")
def read_root():
    return {"message": "Studible Agents API"}

