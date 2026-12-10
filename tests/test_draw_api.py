import pytest


class TestLogin:
    @pytest.mark.asyncio
    async def test_login_success(self, client, seeded_db):
        res = await client.post("/api/login", json={"name": "Anna", "personal_code": "code-anna"})
        assert res.status_code == 200
        data = res.json()
        assert data["name"] == "Anna"
        assert data["has_drawn"] is False
        assert "token" in data

    @pytest.mark.asyncio
    async def test_login_wrong_code(self, client, seeded_db):
        res = await client.post("/api/login", json={"name": "Anna", "personal_code": "wrong"})
        assert res.status_code == 401

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client, seeded_db):
        res = await client.post("/api/login", json={"name": "Nobody", "personal_code": "code-anna"})
        assert res.status_code == 401


class TestDraw:
    @pytest.mark.asyncio
    async def test_draw_success(self, client, seeded_db):
        login_res = await client.post(
            "/api/login", json={"name": "Anna", "personal_code": "code-anna"}
        )
        token = login_res.json()["token"]

        draw_res = await client.post("/api/draw", headers={"Authorization": f"Bearer {token}"})
        assert draw_res.status_code == 200
        assert "drawn_name" in draw_res.json()
        assert draw_res.json()["drawn_name"] != "Anna"

    @pytest.mark.asyncio
    async def test_draw_twice_fails(self, client, seeded_db):
        login_res = await client.post(
            "/api/login", json={"name": "Anna", "personal_code": "code-anna"}
        )
        token = login_res.json()["token"]

        await client.post("/api/draw", headers={"Authorization": f"Bearer {token}"})
        res2 = await client.post("/api/draw", headers={"Authorization": f"Bearer {token}"})
        assert res2.status_code == 400

    @pytest.mark.asyncio
    async def test_draw_without_auth(self, client, seeded_db):
        res = await client.post("/api/draw")
        assert res.status_code == 422


class TestMyDraw:
    @pytest.mark.asyncio
    async def test_my_draw_before_drawing(self, client, seeded_db):
        login_res = await client.post(
            "/api/login", json={"name": "Anna", "personal_code": "code-anna"}
        )
        token = login_res.json()["token"]

        res = await client.get("/api/my-draw", headers={"Authorization": f"Bearer {token}"})
        assert res.status_code == 200
        assert res.json() is None

    @pytest.mark.asyncio
    async def test_my_draw_after_drawing(self, client, seeded_db):
        login_res = await client.post(
            "/api/login", json={"name": "Anna", "personal_code": "code-anna"}
        )
        token = login_res.json()["token"]

        draw_res = await client.post("/api/draw", headers={"Authorization": f"Bearer {token}"})
        drawn = draw_res.json()["drawn_name"]

        my_draw_res = await client.get("/api/my-draw", headers={"Authorization": f"Bearer {token}"})
        assert my_draw_res.status_code == 200
        assert my_draw_res.json()["drawn_name"] == drawn
