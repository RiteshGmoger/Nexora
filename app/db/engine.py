from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[2]


def make_engine(url: str):
    location = make_url(url)
    if location.get_backend_name() == "sqlite" and location.database not in (None, "", ":memory:"):
        db_file = Path(location.database)
        db_file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        db_file.touch(mode=0o600, exist_ok=True)
    engine = create_engine(location, pool_pre_ping=True)
    if location.get_backend_name() == "sqlite":
        @event.listens_for(engine, "connect")
        def foreign_keys(connection, _):
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("PRAGMA busy_timeout = 5000")
    return engine


def migrate(engine):
    cfg = Config()
    cfg.set_main_option("script_location", str(ROOT / "migrations"))
    with engine.connect() as connection:
        cfg.attributes["connection"] = connection
        command.upgrade(cfg, "head")
