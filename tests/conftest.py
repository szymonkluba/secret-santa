import os

import pytest_asyncio
from httpx import ASGITransport, AsyncClient

os.environ["ADMIN_PASSWORD"] = "test-admin-pass"
os.environ["SECRET_KEY"] = "test-secret-key"

from app.database import get_db, init_db, set_db_path  # noqa: E402
from app.main import app  # noqa: E402


@pytest_asyncio.fixture(autouse=True)
async def setup_db(tmp_path):
    db_path = str(tmp_path / "test.db")
    set_db_path(db_path)
    await init_db()
    yield
    set_db_path("secret_santa.db")


@pytest_asyncio.fixture
async def db(tmp_path):
    return await get_db()


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest_asyncio.fixture
async def seeded_db():
    db = await get_db()
    participants = [
        ("Anna", "code-anna"),
        ("Bartek", "code-bartek"),
        ("Celina", "code-celina"),
        ("Darek", "code-darek"),
    ]
    for name, code in participants:
        await db.execute(
            "INSERT INTO participants (name, personal_code) VALUES (?, ?)", (name, code)
        )
    await db.commit()
    await db.close()
    return participants


ADMIN_AUTH = "Bearer test-admin-pass"
