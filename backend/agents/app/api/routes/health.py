"""
Endpoints de health check
"""
from fastapi import APIRouter, HTTPException, status
from app.core.config import settings
from app.services.storage_service import StorageService
import logging
import openai
try:
    from google import genai
    HAS_GOOGLE_GENAI = True
except ImportError:
    HAS_GOOGLE_GENAI = False

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """Health check básico"""
    return {
        "status": "healthy",
        "service": "Studible Agents API"
    }


@router.get("/health/detailed")
async def detailed_health_check():
    """
    Health check detalhado
    Verifica conectividade com serviços externos
    """
    health_status = {
        "status": "healthy",
        "checks": {}
    }
    
    # Verificar OpenAI
    try:
        if settings.OPENAI_API_KEY:
            client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            # Apenas verifica se a chave parece válida (opcional: fazer uma chamada leve)
            health_status["checks"]["openai"] = {
                "status": "configured",
                "model": settings.OPENAI_MODEL
            }
        else:
            health_status["checks"]["openai"] = {
                "status": "not_configured",
                "error": "OPENAI_API_KEY not set"
            }
    except Exception as e:
        health_status["checks"]["openai"] = {
            "status": "error",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    # Verificar Google Cloud (Gemini)
    try:
        if settings.GOOGLE_API_KEY:
            health_status["checks"]["gemini"] = {
                "status": "configured",
                "has_library": HAS_GOOGLE_GENAI
            }
        else:
            health_status["checks"]["gemini"] = {
                "status": "not_configured",
                "error": "GOOGLE_API_KEY not set"
            }
    except Exception as e:
        health_status["checks"]["gemini"] = {
            "status": "error",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    # Verificar MinIO
    try:
        storage_service = StorageService()
        # Tentar listar buckets (operação simples)
        storage_service.client.list_buckets()
        health_status["checks"]["minio"] = {
            "status": "connected",
            "endpoint": settings.MINIO_ENDPOINT
        }
    except Exception as e:
        health_status["checks"]["minio"] = {
            "status": "error",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    return health_status

