from app.config import Settings
from app.db.engine import make_engine, migrate

if __name__ == "__main__":
    migrate(make_engine(Settings().database_url))
