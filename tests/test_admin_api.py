import pytest

from tests.conftest import ADMIN_AUTH


class TestAdminParticipants:
    @pytest.mark.asyncio
    async def test_add_participant(self, client):
        res = await client.post(
            "/api/admin/participants",
            json={"name": "Jan", "personal_code": "code-jan"},
            headers={"Authorization": ADMIN_AUTH},
        )
        assert res.status_code == 200
        data = res.json()
        assert data["name"] == "Jan"
        assert data["has_drawn"] is False

    @pytest.mark.asyncio
    async def test_add_duplicate_fails(self, client):
        headers = {"Authorization": ADMIN_AUTH}
        await client.post(
            "/api/admin/participants",
            json={"name": "Jan", "personal_code": "code-jan"},
            headers=headers,
        )
        res = await client.post(
            "/api/admin/participants",
            json={"name": "Jan", "personal_code": "code-jan2"},
            headers=headers,
        )
        assert res.status_code == 400

    @pytest.mark.asyncio
    async def test_list_participants(self, client, seeded_db):
        res = await client.get(
            "/api/admin/participants",
            headers={"Authorization": ADMIN_AUTH},
        )
        assert res.status_code == 200
        data = res.json()
        assert len(data) == 4

    @pytest.mark.asyncio
    async def test_remove_participant(self, client, seeded_db):
        res = await client.delete(
            "/api/admin/participants/1",
            headers={"Authorization": ADMIN_AUTH},
        )
        assert res.status_code == 200

        res2 = await client.get(
            "/api/admin/participants",
            headers={"Authorization": ADMIN_AUTH},
        )
        assert len(res2.json()) == 3

    @pytest.mark.asyncio
    async def test_requires_auth(self, client):
        res = await client.get(
            "/api/admin/participants",
            headers={"Authorization": "Bearer wrong"},
        )
        assert res.status_code == 401


class TestAdminReset:
    @pytest.mark.asyncio
    async def test_reset_clears_draws(self, client, seeded_db):
        login_res = await client.post(
            "/api/login", json={"name": "Anna", "personal_code": "code-anna"}
        )
        token = login_res.json()["token"]
        await client.post("/api/draw", headers={"Authorization": f"Bearer {token}"})

        status = await client.get("/api/admin/status", headers={"Authorization": ADMIN_AUTH})
        assert status.json()["drawn_count"] == 1

        await client.post("/api/admin/reset", headers={"Authorization": ADMIN_AUTH})

        status2 = await client.get("/api/admin/status", headers={"Authorization": ADMIN_AUTH})
        assert status2.json()["drawn_count"] == 0

    @pytest.mark.asyncio
    async def test_cannot_remove_after_draws(self, client, seeded_db):
        login_res = await client.post(
            "/api/login", json={"name": "Anna", "personal_code": "code-anna"}
        )
        token = login_res.json()["token"]
        await client.post("/api/draw", headers={"Authorization": f"Bearer {token}"})

        res = await client.delete(
            "/api/admin/participants/2",
            headers={"Authorization": ADMIN_AUTH},
        )
        assert res.status_code == 400
