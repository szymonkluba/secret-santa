import pytest

from app.database import get_db
from app.services.draw_service import (
    AlreadyDrawnError,
    DrawImpossibleError,
    _filter_safe_candidates,
    get_draw_result,
    perform_draw,
)


class TestFilterSafeCandidates:
    def test_basic_filtering(self):
        result = _filter_safe_candidates(
            drawer_id=1,
            candidates=[2, 3],
            remaining_drawers=[1, 2, 3],
            all_participant_ids={1, 2, 3},
            already_drawn_ids=set(),
        )
        assert set(result) == {2, 3}

    def test_prevents_deadlock_two_people(self):
        result = _filter_safe_candidates(
            drawer_id=1,
            candidates=[2, 3],
            remaining_drawers=[1, 3],
            all_participant_ids={1, 2, 3},
            already_drawn_ids={1},
        )
        assert 3 in result

    def test_single_candidate(self):
        result = _filter_safe_candidates(
            drawer_id=1,
            candidates=[2],
            remaining_drawers=[1],
            all_participant_ids={1, 2},
            already_drawn_ids=set(),
        )
        assert result == [2]


class TestPerformDraw:
    @pytest.mark.asyncio
    async def test_draw_returns_valid_name(self, seeded_db):
        db = await get_db()
        try:
            name = await perform_draw(db, 1)
            assert name in ["Anna", "Bartek", "Celina", "Darek"]
            assert name != "Anna"
        finally:
            await db.close()

    @pytest.mark.asyncio
    async def test_cannot_draw_twice(self, seeded_db):
        db = await get_db()
        try:
            await perform_draw(db, 1)
            with pytest.raises(AlreadyDrawnError):
                await perform_draw(db, 1)
        finally:
            await db.close()

    @pytest.mark.asyncio
    async def test_all_participants_draw_successfully(self, seeded_db):
        drawn_names = set()
        for pid in range(1, 5):
            db = await get_db()
            try:
                name = await perform_draw(db, pid)
                drawn_names.add(name)
            finally:
                await db.close()
        assert len(drawn_names) == 4

    @pytest.mark.asyncio
    async def test_no_self_draw(self, seeded_db):
        for _ in range(50):
            db = await get_db()
            try:
                await db.execute("DELETE FROM draws")
                await db.commit()
            finally:
                await db.close()

            pid_names = {1: "Anna", 2: "Bartek", 3: "Celina", 4: "Darek"}
            for pid in range(1, 5):
                db = await get_db()
                try:
                    name = await perform_draw(db, pid)
                    assert name != pid_names[pid], f"Participant {pid} drew themselves"
                finally:
                    await db.close()

    @pytest.mark.asyncio
    async def test_two_participants(self):
        db = await get_db()
        try:
            await db.execute(
                "INSERT INTO participants (name, personal_code) VALUES (?, ?)", ("A", "ca")
            )
            await db.execute(
                "INSERT INTO participants (name, personal_code) VALUES (?, ?)", ("B", "cb")
            )
            await db.commit()

            async with db.execute("SELECT id FROM participants WHERE name='A'") as cur:
                a_id = (await cur.fetchone())["id"]
            async with db.execute("SELECT id FROM participants WHERE name='B'") as cur:
                b_id = (await cur.fetchone())["id"]

            name1 = await perform_draw(db, a_id)
            assert name1 == "B"
            name2 = await perform_draw(db, b_id)
            assert name2 == "A"
        finally:
            await db.close()

    @pytest.mark.asyncio
    async def test_single_participant_fails(self):
        db = await get_db()
        try:
            await db.execute(
                "INSERT INTO participants (name, personal_code) VALUES (?, ?)", ("Solo", "cs")
            )
            await db.commit()
            async with db.execute("SELECT id FROM participants WHERE name='Solo'") as cur:
                solo_id = (await cur.fetchone())["id"]
            with pytest.raises(DrawImpossibleError):
                await perform_draw(db, solo_id)
        finally:
            await db.close()


class TestGetDrawResult:
    @pytest.mark.asyncio
    async def test_no_draw_returns_none(self, seeded_db):
        db = await get_db()
        try:
            result = await get_draw_result(db, 1)
            assert result is None
        finally:
            await db.close()

    @pytest.mark.asyncio
    async def test_returns_drawn_name(self, seeded_db):
        db = await get_db()
        try:
            drawn = await perform_draw(db, 1)
            result = await get_draw_result(db, 1)
            assert result == drawn
        finally:
            await db.close()
