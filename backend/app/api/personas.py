from fastapi import APIRouter

from ..personas import PERSONAS
from ..schemas import PersonaOut

router = APIRouter()


@router.get("/personas", response_model=list[PersonaOut])
async def list_personas():
    return [
        PersonaOut(id=p.id, name=p.name, avatar=p.avatar, description=p.description)
        for p in PERSONAS
    ]
