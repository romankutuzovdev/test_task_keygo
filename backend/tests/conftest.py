import sys
from pathlib import Path

# Ensure `backend/` is on PYTHONPATH for `import app.*` regardless of pytest cwd.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.repos.in_memory import InMemoryInternalTaskRepository


@pytest.fixture()
def app():
    repo = InMemoryInternalTaskRepository()
    return create_app(repo=repo)


@pytest.fixture()
def client(app):
    return TestClient(app)

