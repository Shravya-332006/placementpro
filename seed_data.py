from app import app, db
from models import User, StudentProfile
from werkzeug.security import generate_password_hash

def seed_database():
    with app.app_context():
        # Clear existing data to avoid USN conflicts during demo
        db.drop_all()
        db.create_all()

        # 1. Create a Sample Admin (TPO)
        admin = User(
            full_name="Dr. Placement Officer",
            email="admin@yit.edu.in",
            password=generate_password_hash("admin123"),
            role="admin"
        )
        db.session.add(admin)

        # 2. Create 10 Sample Students
        students_data = [
            ("Rahul Kumar", "rahul@yit.edu.in", "4YI22CS001", 8.5, "CS", 0),
            ("Priya Sharma", "priya@yit.edu.in", "4YI22CS002", 7.2, "CS", 0),
            ("Sneha Rao", "sneha@yit.edu.in", "4YI22IS045", 6.8, "IS", 1),
            ("Vikram Singh", "vikram@yit.edu.in", "4YI22MC010", 9.1, "MCA", 0),
            ("Ananya Hegde", "ananya@yit.edu.in", "4YI22CS015", 7.9, "CS", 0),
            ("Karthik M", "karthik@yit.edu.in", "4YI22IS022", 6.2, "IS", 2),
            ("Megha Nair", "megha@yit.edu.in", "4YI22MC005", 8.2, "MCA", 0),
            ("Sohan Bhat", "sohan@yit.edu.in", "4YI22CS033", 7.5, "CS", 0),
            ("Zoya Khan", "zoya@yit.edu.in", "4YI22IS009", 8.8, "IS", 0),
            ("Aditya P", "aditya@yit.edu.in", "4YI22CS088", 5.9, "CS", 3),
        ]

        for name, email, usn, cgpa, branch, backlogs in students_data:
            # Create User entry
            u = User(
                full_name=name,
                email=email,
                password=generate_password_hash("student123"),
                role="student"
            )
            db.session.add(u)
            db.session.flush() # Get user ID before committing

            # Create Profile entry
            p = StudentProfile(
                user_id=u.id,
                usn=usn,
                cgpa=cgpa,
                branch=branch,
                backlogs=backlogs
            )
            db.session.add(p)

        db.session.commit()
        print("✅ Database Seeded Successfully with 10 Students!")

if __name__ == "__main__":
    seed_database()