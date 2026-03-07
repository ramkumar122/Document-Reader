"""
One-time migration for existing DBs: add pgvector extension and new columns.
Run from backend dir: python -m scripts.migrate_pgvector
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text  # noqa: E402
from app.core.config import settings  # noqa: E402


def main():
    engine = create_engine(settings.sync_db_uri)
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        stmts = [
            "ALTER TABLE documents ADD COLUMN IF NOT EXISTS "
            "index_status VARCHAR(20) DEFAULT 'pending'",
            "ALTER TABLE documents ADD COLUMN IF NOT EXISTS page_count INTEGER",
            "ALTER TABLE documents ADD COLUMN IF NOT EXISTS index_error TEXT",
            "ALTER TABLE chunks ADD COLUMN IF NOT EXISTS "
            "embedding_vector vector(768)",
        ]
        for stmt in stmts:
            try:
                conn.execute(text(stmt))
            except Exception as e:
                print(f"Note: {e}")
        conn.commit()
    print("Migration done: pgvector extension and new columns added.")


if __name__ == "__main__":
    main()
