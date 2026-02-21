import os
import shutil
import datetime

from app import app, db


def get_db_path():
    # Matches SQLALCHEMY_DATABASE_URI = 'sqlite:///placement_pro.db'
    base = os.path.dirname(__file__)
    return os.path.join(base, 'placement_pro.db')


def backup_db(path):
    if os.path.exists(path):
        stamp = datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')
        bak = f"{path}.{stamp}.bak"
        shutil.copy2(path, bak)
        print(f"Backed up database: {path} -> {bak}")
    else:
        print(f"No existing database found at {path}; will create new.")


def reset_schema():
    db_path = get_db_path()
    backup_db(db_path)

    with app.app_context():
        print("Dropping all tables...")
        db.drop_all()
        print("Creating all tables...")
        db.create_all()
        print("Database schema recreated successfully.")


if __name__ == '__main__':
    reset_schema()