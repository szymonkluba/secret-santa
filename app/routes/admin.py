from fastapi import APIRouter, Header, HTTPException

from app.config import ADMIN_PASSWORD
from app.database import get_db
from app.models import ParticipantCreate, ParticipantOut, StatusResponse

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _verify_admin(authorization: str | None) -> None:
    if not authorization or authorization != f"Bearer {ADMIN_PASSWORD}":
        raise HTTPException(status_code=401, detail="Nieprawidłowe hasło administratora")


@router.get("/participants", response_model=list[ParticipantOut])
async def list_participants(authorization: str = Header()):
    _verify_admin(authorization)
    db = await get_db()
    try:
        async with db.execute("""
            SELECT p.id, p.name, (d.id IS NOT NULL) as has_drawn
            FROM participants p
            LEFT JOIN draws d ON p.id = d.drawer_id
            ORDER BY p.name
        """) as cursor:
            rows = await cursor.fetchall()
        return [
            ParticipantOut(id=row["id"], name=row["name"], has_drawn=bool(row["has_drawn"]))
            for row in rows
        ]
    finally:
        await db.close()


@router.post("/participants", response_model=ParticipantOut)
async def add_participant(data: ParticipantCreate, authorization: str = Header()):
    _verify_admin(authorization)
    db = await get_db()
    try:
        try:
            await db.execute(
                "INSERT INTO participants (name, personal_code) VALUES (?, ?)",
                (data.name.strip(), data.personal_code.strip()),
            )
            await db.commit()
        except Exception:
            raise HTTPException(
                status_code=400, detail="Uczestnik o tej nazwie lub kodzie już istnieje"
            )
        async with db.execute(
            "SELECT id FROM participants WHERE name = ?", (data.name.strip(),)
        ) as cursor:
            row = await cursor.fetchone()
        return ParticipantOut(id=row["id"], name=data.name.strip(), has_drawn=False)
    finally:
        await db.close()


@router.delete("/participants/{participant_id}")
async def remove_participant(participant_id: int, authorization: str = Header()):
    _verify_admin(authorization)
    db = await get_db()
    try:
        async with db.execute("SELECT COUNT(*) as cnt FROM draws") as cursor:
            row = await cursor.fetchone()
        if row["cnt"] > 0:
            raise HTTPException(
                status_code=400,
                detail="Nie można usunąć uczestnika po rozpoczęciu losowania. Najpierw zresetuj.",
            )
        result = await db.execute("DELETE FROM participants WHERE id = ?", (participant_id,))
        await db.commit()
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Uczestnik nie znaleziony")
        return {"success": True}
    finally:
        await db.close()


@router.post("/reset")
async def reset_draws(authorization: str = Header()):
    _verify_admin(authorization)
    db = await get_db()
    try:
        await db.execute("DELETE FROM draws")
        await db.commit()
        return {"success": True}
    finally:
        await db.close()


@router.get("/status", response_model=StatusResponse)
async def get_status(authorization: str = Header()):
    _verify_admin(authorization)
    db = await get_db()
    try:
        async with db.execute("""
            SELECT p.id, p.name, (d.id IS NOT NULL) as has_drawn
            FROM participants p
            LEFT JOIN draws d ON p.id = d.drawer_id
            ORDER BY p.name
        """) as cursor:
            rows = await cursor.fetchall()
        participants = [
            ParticipantOut(id=row["id"], name=row["name"], has_drawn=bool(row["has_drawn"]))
            for row in rows
        ]
        total = len(participants)
        drawn_count = sum(1 for p in participants if p.has_drawn)
        return StatusResponse(total=total, drawn_count=drawn_count, participants=participants)
    finally:
        await db.close()
