import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.database import Base, get_db


@pytest.fixture(scope="session")
def test_database_url():
    return settings.TEST_DATABASE_URL or settings.DATABASE_URL


@pytest.fixture(scope="session")
def test_engine(test_database_url):
    engine = create_engine(test_database_url)
    return engine


@pytest.fixture(scope="session")
def TestingSessionLocal(test_engine):
    return sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session")
def setup_test_database(test_engine):
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db_session(setup_test_database, TestingSessionLocal):
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            db_session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):
    from app.models import User
    from app.auth import get_password_hash

    user = db_session.query(User).filter(User.username == "test_user").first()
    if not user:
        user = User(
            username="test_user",
            email="test@example.com",
            full_name="测试用户",
            hashed_password=get_password_hash("test123"),
            is_admin=False,
            is_active=True
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
    return user


@pytest.fixture
def admin_user(db_session):
    from app.models import User
    from app.auth import get_password_hash

    admin = db_session.query(User).filter(User.username == "test_admin").first()
    if not admin:
        admin = User(
            username="test_admin",
            email="admin@example.com",
            full_name="测试管理员",
            hashed_password=get_password_hash("admin123"),
            is_admin=True,
            is_active=True
        )
        db_session.add(admin)
        db_session.commit()
        db_session.refresh(admin)
    return admin


@pytest.fixture
def auth_token(client, admin_user):
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "test_admin",
            "password": "admin123"
        }
    )
    return response.json()["access_token"]


@pytest.fixture
def api_key_header():
    return {"X-API-Key": settings.MOCK_API_KEY}
