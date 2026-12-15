from app import app
from extensions import db
import models  # noqa: F401 — ensures all model classes are registered


def reset_database():
    with app.app_context():
        db.drop_all()
        print("All existing tables dropped successfully!")

        db.create_all()
        print("All tables recreated successfully!")


if __name__ == "__main__":
    reset_database()
