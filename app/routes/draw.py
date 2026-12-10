from fastapi import APIRouter, Header, HTTPException
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.config import SECRET_KEY
from app.database import get_db
from app.models import DrawResponse, ParticipantLogin, TokenResponse
from app.services.draw_service import (
    AlreadyDrawnError,
    DrawImpossibleError,
    get_draw_result,
    perform_draw,
)

router = APIRouter(prefix="/api", tags=["participant"])

_serializer = URLSafeTimedSerializer(SECRET_KEY)


def _make_token(participant_id: int, name: str) -> str:
    return _serializer.dumps({"id": participant_id, "name": name})


def _verify_token(authorization: str | None) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Brak tokenu uwierzytelniającego")
    token = authorization[7:]
    try:
        data = _serializer.loads(token, max_age=7200)
    except SignatureExpired:
        raise HTTPException(status_code=401, detail="Token wygasł — zaloguj się ponownie")
    except BadSignature:
        raise HTTPException(status_code=401, detail="Nieprawidłowy token")
    return data


@router.post("/login", response_model=TokenResponse)
async def login(data: ParticipantLogin):
    db = await get_db()
    try:
        async with db.execute(
            "SELECT id, name FROM participants WHERE name = ? AND personal_code = ?",
            (data.name.strip(), data.personal_code.strip()),
        ) as cursor:
            row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=401, detail="Nieprawidłowa nazwa lub kod")

        participant_id = row["id"]
        name = row["name"]
        token = _make_token(participant_id, name)

        drawn_name = await get_draw_result(db, participant_id)
        return TokenResponse(
            token=token,
            participant_id=participant_id,
            name=name,
            has_drawn=drawn_name is not None,
            drawn_name=drawn_name,
        )
    finally:
        await db.close()


@router.post("/draw", response_model=DrawResponse)
async def draw(authorization: str = Header()):
    token_data = _verify_token(authorization)
    participant_id = token_data["id"]

    db = await get_db()
    try:
        drawn_name = await perform_draw(db, participant_id)
        return DrawResponse(drawn_name=drawn_name)
    except AlreadyDrawnError:
        raise HTTPException(status_code=400, detail="Już wylosowałeś/aś osobę")
    except DrawImpossibleError as e:
        raise HTTPException(status_code=409, detail=str(e))
    finally:
        await db.close()


@router.get("/my-draw", response_model=DrawResponse | None)
async def my_draw(authorization: str = Header()):
    token_data = _verify_token(authorization)
    participant_id = token_data["id"]

    db = await get_db()
    try:
        drawn_name = await get_draw_result(db, participant_id)
        if not drawn_name:
            return None
        return DrawResponse(drawn_name=drawn_name)
    finally:
        await db.close()
