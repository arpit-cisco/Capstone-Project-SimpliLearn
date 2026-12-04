from collections.abc import Iterator
from contextlib import contextmanager
from os import getenv
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    pass


def make_engine(url: str):
    database = create_engine(url, hide_parameters=True, connect_args={"check_same_thread": False})

    @event.listens_for(database, "connect")
    def enable_foreign_keys(connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")

    return database


engine = make_engine(getenv("NETPULSE_DATABASE_URL", "sqlite:///./netpulse.db"))
SessionLocal = sessionmaker(engine)


@contextmanager
def session_scope(factory=SessionLocal, *, write: bool = False) -> Iterator[Session]:
    session = factory()
    try:
        # Read scopes share a snapshot. Write scopes lock before reading previous state.
        session.connection().exec_driver_sql("BEGIN IMMEDIATE" if write else "BEGIN")
        yield session
        session.commit()
    except BaseException:
        session.rollback()
        raise
    finally:
        session.close()


def get_session(request: Request) -> Iterator[Session]:
    with session_scope(write=request.method in {"POST", "PATCH"}) as session:
        yield session


DatabaseSession = Annotated[Session, Depends(get_session, scope="function")]
