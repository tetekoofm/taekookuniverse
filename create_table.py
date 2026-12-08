import sys
from app import app
from extensions import db
import models  # noqa: F401 — ensures all model classes are registered before create_all()


def reset_database(force=False):
    if not force:
        confirm = input(
            "WARNING: This will drop ALL tables and data in taekook.db. Continue? (y/N): "
        ).strip().lower()
        if confirm != "y":
            print("Aborted.")
            return

    with app.app_context():
        db.drop_all()
        print("Tables dropped successfully in taekook.db!")
        db.create_all()
        print("Tables created successfully in taekook.db!")


if __name__ == "__main__":
    reset_database(force="--force" in sys.argv)