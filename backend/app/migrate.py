"""
Jednorazowy skrypt migracji - dodaje brakujące kolumny do istniejącej bazy.
Uruchamiany automatycznie przy starcie aplikacji.
"""
from sqlalchemy import text
from app.database import engine


def run_migrations():
    with engine.connect() as conn:
        # Dodaj raw_score jeśli nie istnieje
        try:
            conn.execute(text("ALTER TABLE eeg_sessions ADD COLUMN raw_score FLOAT"))
            conn.commit()
            print("Migracja: dodano kolumnę raw_score")
        except Exception:
            conn.rollback()
            pass  # Kolumna już istnieje


if __name__ == "__main__":
    run_migrations()
