import pytest
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, make_engine
from app.db import models  # noqa: F401


@pytest.fixture
def test_engine(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def factory(test_engine):
    return sessionmaker(test_engine)
