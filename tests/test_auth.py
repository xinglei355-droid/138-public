import pytest


class TestAuth:
    def test_login_success(self, client, admin_user):
        response = client.post(
            "/api/v1/auth/login",
            data={
                "username": "test_admin",
                "password": "admin123"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client, admin_user):
        response = client.post(
            "/api/v1/auth/login",
            data={
                "username": "test_admin",
                "password": "wrong_password"
            }
        )
        assert response.status_code == 401
        assert response.json()["detail"] == "用户名或密码错误"

    def test_login_nonexistent_user(self, client):
        response = client.post(
            "/api/v1/auth/login",
            data={
                "username": "nonexistent",
                "password": "test123"
            }
        )
        assert response.status_code == 401

    def test_get_current_user(self, client, auth_token):
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "test_admin"
        assert data["is_admin"] is True

    def test_get_current_user_without_token(self, client):
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 401
