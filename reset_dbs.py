import os
from flask import Flask
from models import db

TARGETS = [
    os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'placement_pro.db')),
    os.path.abspath(os.path.join(os.path.dirname(__file__), 'instance', 'placement_pro.db')),
    os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'instance', 'placement_pro.db')),
]

def recreate_db(db_path):
    print(f"Recreating DB at: {db_path}")
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    with app.app_context():
        if os.path.exists(db_path):
            print("Dropping existing tables...")
        else:
            print("No existing DB file; will create new.")
        db.drop_all()
        db.create_all()
        print("Done")

if __name__ == '__main__':
    for p in TARGETS:
        try:
            recreate_db(p)
        except Exception as e:
            print(f"Error recreating {p}: {e}")
