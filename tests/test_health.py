import pytest


class TestHealthCheck:
    def test_health_check_success(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data

    def test_root_endpoint(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "企业费用标准规则引擎系统"
        assert data["status"] == "running"
        assert data["docs"] == "/docs"
