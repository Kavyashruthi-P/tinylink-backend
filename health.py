from fastapi import APIRouter
from datetime import datetime

router = APIRouter()

@router.get("/healthz")
async def health():
    return {"ok": True, "timestamp": datetime.utcnow().isoformat()}