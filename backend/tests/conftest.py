import pytest
import os
import shutil
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import Base, get_db
from app.main import app
from app.models.user import User
from app.api.auth import hash_password, create_access_token

# Test database
TEST_DB_PATH = settings.WORKSPACE_DIR / "test_securefile.db"
TEST_DATABASE_URL = f"sqlite:///{TEST_DB_PATH}"

test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    # Setup test directories
    os.makedirs(settings.QUARANTINE_DIR, exist_ok=True)
    os.makedirs(settings.TRUSTED_DIR, exist_ok=True)
    Base.metadata.create_all(bind=test_engine)
    
    yield
    
    # Cleanup after tests
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()
    if TEST_DB_PATH.exists():
        try:
            os.remove(TEST_DB_PATH)
        except Exception:
            pass

@pytest.fixture
def db_session():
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
            pass
            
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture
def admin_headers(db_session):
    admin = db_session.query(User).filter(User.email == "admin@secureshield.edu").first()
    if not admin:
        admin = User(
            email="admin@secureshield.edu",
            hashed_password=hash_password("Admin@123"),
            full_name="SOC Chief Administrator",
            role="admin"
        )
        db_session.add(admin)
        db_session.commit()
        db_session.refresh(admin)
    token = create_access_token({"sub": str(admin.id), "role": admin.role})
    return {"Authorization": f"Bearer {token}"}

