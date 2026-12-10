import secrets

import aiosqlite


class AlreadyDrawnError(Exception):
    pass


class DrawImpossibleError(Exception):
    pass


def _filter_safe_candidates(
    drawer_id: int,
    candidates: list[int],
    remaining_drawers: list[int],
    all_participant_ids: set[int],
    already_drawn_ids: set[int],
) -> list[int]:
    """Filter candidates to avoid leaving future drawers in a deadlock."""
    safe = []
    for candidate in candidates:
        new_drawn = already_drawn_ids | {candidate}
        new_drawers = [d for d in remaining_drawers if d != drawer_id]
        feasible = True
        for future_drawer in new_drawers:
            future_candidates = [
                p for p in all_participant_ids if p not in new_drawn and p != future_drawer
            ]
            if not future_candidates:
                feasible = False
                break
        if feasible:
            safe.append(candidate)
    return safe


async def perform_draw(db: aiosqlite.Connection, drawer_id: int) -> str:
    async with db.execute("SELECT drawn_id FROM draws WHERE drawer_id = ?", (drawer_id,)) as cursor:
        existing = await cursor.fetchone()
        if existing:
            raise AlreadyDrawnError("Ten uczestnik już losował")

    async with db.execute("SELECT id FROM participants") as cursor:
        all_rows = await cursor.fetchall()
    all_ids = {row["id"] for row in all_rows}

    async with db.execute("SELECT drawn_id FROM draws") as cursor:
        drawn_rows = await cursor.fetchall()
    already_drawn_ids = {row["drawn_id"] for row in drawn_rows}

    async with db.execute(
        "SELECT drawer_id FROM draws WHERE drawer_id IN ({})".format(",".join("?" * len(all_ids))),
        tuple(all_ids),
    ) as cursor:
        drawer_rows = await cursor.fetchall()
    already_drew = {row["drawer_id"] for row in drawer_rows}
    remaining_drawers = [pid for pid in all_ids if pid not in already_drew]

    candidates = [pid for pid in all_ids if pid not in already_drawn_ids and pid != drawer_id]

    if not candidates:
        raise DrawImpossibleError("Brak dostępnych osób do wylosowania")

    safe_candidates = _filter_safe_candidates(
        drawer_id, candidates, remaining_drawers, all_ids, already_drawn_ids
    )

    if not safe_candidates:
        raise DrawImpossibleError(
            "Losowanie utknęło — skontaktuj się z administratorem, aby zresetować"
        )

    chosen_id = secrets.choice(safe_candidates)

    await db.execute(
        "INSERT INTO draws (drawer_id, drawn_id) VALUES (?, ?)",
        (drawer_id, chosen_id),
    )
    await db.commit()

    async with db.execute("SELECT name FROM participants WHERE id = ?", (chosen_id,)) as cursor:
        row = await cursor.fetchone()
    return row["name"]


async def get_draw_result(db: aiosqlite.Connection, drawer_id: int) -> str | None:
    async with db.execute(
        """
        SELECT p.name FROM draws d
        JOIN participants p ON d.drawn_id = p.id
        WHERE d.drawer_id = ?
        """,
        (drawer_id,),
    ) as cursor:
        row = await cursor.fetchone()
    return row["name"] if row else None
