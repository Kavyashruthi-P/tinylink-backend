from fastapi import APIRouter, HTTPException, Body
from app.database import db, ensure_indexes
from app.utils import validate_code, generate_code
from datetime import datetime

router = APIRouter()

@router.on_event("startup")
async def startup_indexes():
    await ensure_indexes()

def _format(doc):
    return {
        "code": doc["code"],
        "target_url": doc["target_url"],
        "clicks": doc.get("clicks", 0),
        "last_clicked": doc.get("last_clicked"),
        "created_at": doc["created_at"]
    }

@router.post("", status_code=201)
async def create_link(payload: dict = Body(...)):
    target_url = payload.get("target_url")
    code = payload.get("code")
    if not target_url:
        raise HTTPException(status_code=422, detail="target_url is required")
    if code:
        if not validate_code(code):
            raise HTTPException(422, "code must match [A-Za-z0-9]{6,8}")
        exists = await db.links.find_one({"code": code})
        if exists:
            raise HTTPException(409, "code already exists")
    else:
        tries = 0
        code = generate_code(6)
        while await db.links.find_one({"code": code}) and tries < 5:
            code = generate_code(6)
            tries += 1
    doc = {
        "code": code,
        "target_url": target_url,
        "clicks": 0,
        "last_clicked": None,
        "created_at": datetime.utcnow()
    }
    await db.links.insert_one(doc)
    return _format(doc)

@router.get("")
async def list_links():
    cursor = db.links.find().sort("created_at", -1)
    res=[]
    async for d in cursor:
        res.append(_format(d))
    return res

@router.get("/{code}")
async def get_link(code: str):
    doc = await db.links.find_one({"code": code})
    if not doc: raise HTTPException(404, "Not found")
    return _format(doc)

@router.delete("/{code}", status_code=204)
async def delete_link(code: str):
    r = await db.links.delete_one({"code": code})
    if r.deleted_count == 0:
        raise HTTPException(404, "Not found")
    return {}

@router.post("/{code}/click")
async def click(code: str):
    now = datetime.utcnow()
    r = await db.links.find_one_and_update(
        {"code": code},
        {"$inc": {"clicks": 1}, "$set": {"last_clicked": now}},
        return_document=True
    )
    if not r: raise HTTPException(404, "Not found")
    return {"target_url": r["target_url"]}