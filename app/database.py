import aiosqlite

from app.config import DATABASE_PATH

_db_path: str = DATABASE_PATH


def set_db_path(path: str) -> None:
    global _db_path
    _db_path = path


async def get_db() -> aiosqlite.Connection:
    db = await aiosqlite.connect(_db_path)
    db.row_factory = aiosqlite.Row
    await db.execute("PRAGMA journal_mode=WAL")
    await db.execute("PRAGMA foreign_keys=ON")
    return db


async def init_db() -> None:
    db = await get_db()
    try:
        await db.executescript("""
            CREATE TABLE IF NOT EXISTS participants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                personal_code TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS draws (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                drawer_id INTEGER NOT NULL UNIQUE,
                drawn_id INTEGER NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (drawer_id) REFERENCES participants(id),
                FOREIGN KEY (drawn_id) REFERENCES participants(id),
                CHECK (drawer_id != drawn_id)
            );
        """)
        await db.commit()
    finally:
        await db.close()
