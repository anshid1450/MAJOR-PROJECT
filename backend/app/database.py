from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from backend.app.core.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    Base.metadata.create_all(bind=engine)
    # Ensure backward-compatible SQLite column migrations
    if "sqlite" in settings.DATABASE_URL:
        import sqlite3
        try:
            db_path = settings.DATABASE_URL.replace("sqlite:///", "")
            conn = sqlite3.connect(db_path)
            cols = [c[1] for c in conn.execute("PRAGMA table_info(assessments)").fetchall()]
            if "active_tests_approved" not in cols:
                conn.execute("ALTER TABLE assessments ADD COLUMN active_tests_approved BOOLEAN DEFAULT 0")
            if "allow_local_scope" not in cols:
                conn.execute("ALTER TABLE assessments ADD COLUMN allow_local_scope BOOLEAN DEFAULT 0")
            conn.commit()
            conn.close()
        except Exception:
            pass

