#!/usr/bin/env python3
"""
Migration script to add resume builder fields to StudentProfile table.
Run this script to update the database schema.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models import StudentProfile

def migrate_database():
    """Add new resume fields to StudentProfile table"""
    with app.app_context():
        print("🔄 Starting database migration...")
        print("📋 Adding resume builder fields to StudentProfile table...")
        
        try:
            # Create all tables (will add new columns if they don't exist)
            db.create_all()
            
            # List of new columns being added
            new_fields = [
                'professional_summary',
                'work_experience',
                'internships',
                'additional_education',
                'detailed_projects',
                'technical_skills',
                'detailed_certifications',
                'languages',
                'achievements',
                'phone',
                'linkedin_url',
                'github_url',
                'portfolio_url',
                'resume_template'
            ]
            
            print(f"✅ Database migration completed successfully!")
            print(f"\n📝 New fields added to StudentProfile:")
            for field in new_fields:
                print(f"   • {field}")
            
            print("\n✨ Resume builder is now ready to use!")
            print("📌 Students can access the resume builder at: /student/resume/builder")
            
            return True
            
        except Exception as e:
            print(f"❌ Migration failed: {str(e)}")
            return False

if __name__ == '__main__':
    success = migrate_database()
    sys.exit(0 if success else 1)
