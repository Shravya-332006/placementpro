from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'admin', 'student', 'alumni'
    security_question = db.Column(db.String(200))  # Security question
    security_answer = db.Column(db.String(200))    # Hashed security answer

class StudentProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    usn = db.Column(db.String(20), unique=True)
    tenth_percentage = db.Column(db.Float, default=0.0)
    twelfth_percentage = db.Column(db.Float, default=0.0)
    cgpa = db.Column(db.Float, default=0.0)
    branch = db.Column(db.String(50))
    backlogs = db.Column(db.Integer, default=0)
    passout_year = db.Column(db.Integer, default=2026)
    
    # Extended profile fields
    skills = db.Column(db.Text)
    projects = db.Column(db.Text)
    certifications = db.Column(db.Text)
    resume_path = db.Column(db.String(200))
    
    # Resume Builder Fields
    # Professional Summary
    professional_summary = db.Column(db.Text)
    
    # Work Experience (JSON: list of {title, company, duration, description})
    work_experience = db.Column(db.Text)
    
    # Internships (JSON: list of {title, company, duration, description})
    internships = db.Column(db.Text)
    
    # Education (for resume - beyond academics)
    additional_education = db.Column(db.Text)
    
    # Projects with details (JSON: list of {name, description, technologies, link})
    detailed_projects = db.Column(db.Text)
    
    # Technical Skills (organized by category)
    technical_skills = db.Column(db.Text)
    
    # Certifications with dates
    detailed_certifications = db.Column(db.Text)
    
    # Languages
    languages = db.Column(db.Text)
    
    # Achievements/Awards
    achievements = db.Column(db.Text)
    
    # Phone and LinkedIn
    phone = db.Column(db.String(20))
    linkedin_url = db.Column(db.String(200))
    github_url = db.Column(db.String(200))
    portfolio_url = db.Column(db.String(200))
    
    # Resume preferences
    resume_template = db.Column(db.String(50), default='professional')  # professional, modern, simple
    
    user = db.relationship('User', backref='student_profile')

class RecruitmentDrive(db.Model):
    """Represents a recruitment drive created by TPO"""
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(100), nullable=False)
    package = db.Column(db.String(20), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    drive_date = db.Column(db.DateTime, nullable=False)
    eligible_students = db.relationship('EligibleStudent', backref='drive', cascade='all, delete-orphan')
    interview_slots = db.relationship('InterviewSlot', backref='drive', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='drive', cascade='all, delete-orphan')
    admin = db.relationship('User', backref='recruitment_drives')

class EligibilityCriteria(db.Model):
    """Stores eligibility criteria for a drives"""
    id = db.Column(db.Integer, primary_key=True)
    drive_id = db.Column(db.Integer, db.ForeignKey('recruitment_drive.id'), nullable=False)
    min_tenth_percentage = db.Column(db.Float, default=0.0)
    min_twelfth_percentage = db.Column(db.Float, default=0.0)
    min_cgpa = db.Column(db.Float, default=0.0)
    max_backlogs = db.Column(db.Integer, default=0)
    eligible_branches = db.Column(db.String(200))  # Comma-separated: "CSE, ISE, ECE"
    eligible_passout_years = db.Column(db.String(100))  # Comma-separated: "2026, 2027"
    drive = db.relationship('RecruitmentDrive', backref='criteria')

class EligibleStudent(db.Model):
    """Tracks which students are eligible for which drives"""
    id = db.Column(db.Integer, primary_key=True)
    drive_id = db.Column(db.Integer, db.ForeignKey('recruitment_drive.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    is_notified = db.Column(db.Boolean, default=False)
    notification_sent_at = db.Column(db.DateTime)
    student = db.relationship('StudentProfile', backref='eligible_drives')

class InterviewSlot(db.Model):
    """Interview scheduling system"""
    id = db.Column(db.Integer, primary_key=True)
    drive_id = db.Column(db.Integer, db.ForeignKey('recruitment_drive.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'))
    interview_time = db.Column(db.DateTime, nullable=False)
    venue = db.Column(db.String(200), default="Main Campus")
    status = db.Column(db.String(20), default="scheduled")  # scheduled, completed, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    student = db.relationship('StudentProfile', backref='interviews')

class Notification(db.Model):
    """Notification tracking system"""
    id = db.Column(db.Integer, primary_key=True)
    drive_id = db.Column(db.Integer, db.ForeignKey('recruitment_drive.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    notification_type = db.Column(db.String(50))  # 'eligibility', 'interview_scheduled', 'round_update'
    message = db.Column(db.Text)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    student = db.relationship('StudentProfile', backref='notifications')

class JobDrive(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(100))
    min_cgpa = db.Column(db.Float)
    eligible_branches = db.Column(db.String(200)) # e.g., "CS, MCA"

class PasswordResetLog(db.Model):
    """Logs all password reset attempts for admin monitoring"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    action = db.Column(db.String(50), nullable=False)  # 'requested', 'completed', 'expired', 'failed'
    ip_address = db.Column(db.String(45))
    token = db.Column(db.String(500))
    reason = db.Column(db.Text)  # Additional info like failure reason
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref='password_reset_logs')


# ============ ALUMNI CONNECT PORTAL MODELS ============

class AlumniProfile(db.Model):
    """Extended profile for alumni users with professional info"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    student_profile_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'))
    
    # Professional Information
    current_company = db.Column(db.String(100))
    current_designation = db.Column(db.String(100))
    current_ctc = db.Column(db.String(50))  # e.g., "12 LPA"
    years_of_experience = db.Column(db.Integer, default=0)
    
    # Contact Info
    phone = db.Column(db.String(20))
    linkedin_url = db.Column(db.String(200))
    portfolio_url = db.Column(db.String(200))
    
    # Profile Details
    bio = db.Column(db.Text)
    profile_image_path = db.Column(db.String(200))
    is_mentor = db.Column(db.Boolean, default=False)
    is_referrer = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='alumni_profile', uselist=False)
    student_profile = db.relationship('StudentProfile')
    mentorship_slots = db.relationship('MentorshipSlot', backref='mentor', cascade='all, delete-orphan')
    job_referrals = db.relationship('JobReferral', backref='alumni', cascade='all, delete-orphan')
    mock_interviews = db.relationship('MockInterview', foreign_keys='MockInterview.mentor_id', backref='mentor_obj', cascade='all, delete-orphan')


class JobReferral(db.Model):
    """Alumni can post job referrals for current/juniors"""
    id = db.Column(db.Integer, primary_key=True)
    alumni_id = db.Column(db.Integer, db.ForeignKey('alumni_profile.id'), nullable=False)
    
    # Job Details
    company_name = db.Column(db.String(100), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    job_link = db.Column(db.String(500))
    description = db.Column(db.Text)
    
    # Requirements
    min_cgpa = db.Column(db.Float, default=0.0)
    eligible_branches = db.Column(db.String(200))  # "CSE, ISE"
    eligible_passout_years = db.Column(db.String(100))  # "2025, 2026"
    
    # Timeline
    posted_at = db.Column(db.DateTime, default=datetime.utcnow)
    deadline = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Tracking
    views_count = db.Column(db.Integer, default=0)
    applications_count = db.Column(db.Integer, default=0)
    
    # Relationships
    referral_applications = db.relationship('ReferralApplication', backref='referral', cascade='all, delete-orphan')


class ReferralApplication(db.Model):
    """Students can apply for alumni job referrals"""
    id = db.Column(db.Integer, primary_key=True)
    referral_id = db.Column(db.Integer, db.ForeignKey('job_referral.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    
    # Application Details
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='applied')  # 'applied', 'shortlisted', 'rejected', 'offered'
    notes = db.Column(db.Text)
    
    # Relationships
    student = db.relationship('StudentProfile', backref='referral_applications')


class MentorshipSlot(db.Model):
    """Alumni mentorship availability slots"""
    id = db.Column(db.Integer, primary_key=True)
    mentor_id = db.Column(db.Integer, db.ForeignKey('alumni_profile.id'), nullable=False)
    
    # Slot Details
    day_of_week = db.Column(db.String(20), nullable=False)  # 'Monday', 'Tuesday', etc.
    start_time = db.Column(db.String(10), nullable=False)  # "10:00" (24-hour format)
    end_time = db.Column(db.String(10), nullable=False)     # "12:00"
    session_duration_minutes = db.Column(db.Integer, default=30)  # How long each session is
    
    # Availability
    is_available = db.Column(db.Boolean, default=True)
    timezone = db.Column(db.String(50), default='IST')
    
    # Capacity
    max_students = db.Column(db.Integer, default=1)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    bookings = db.relationship('MentorshipBooking', backref='slot', cascade='all, delete-orphan')


class MentorshipBooking(db.Model):
    """Students book mentorship slots with alumni"""
    id = db.Column(db.Integer, primary_key=True)
    slot_id = db.Column(db.Integer, db.ForeignKey('mentorship_slot.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    
    # Booking Details
    scheduled_date = db.Column(db.Date, nullable=False)
    booked_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='booked')  # 'booked', 'completed', 'cancelled'
    
    # Meeting Info
    meeting_link = db.Column(db.String(500))  # For online mentorship (Zoom, Teams, etc.)
    notes = db.Column(db.Text)
    feedback = db.Column(db.Text)  # Feedback after mentorship
    
    # Relationships
    student = db.relationship('StudentProfile', backref='mentorship_bookings')


class MockInterview(db.Model):
    """Mock interviews: alumni mentor juniors"""
    id = db.Column(db.Integer, primary_key=True)
    mentor_id = db.Column(db.Integer, db.ForeignKey('alumni_profile.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    
    # Interview Details
    company = db.Column(db.String(100))  # Company they're preparing for
    interview_type = db.Column(db.String(50))  # 'technical', 'hr', 'coding', 'aptitude'
    
    # Schedule
    scheduled_at = db.Column(db.DateTime, nullable=False)
    actual_start_time = db.Column(db.DateTime)
    actual_end_time = db.Column(db.DateTime)
    
    # Outcome
    status = db.Column(db.String(20), default='scheduled')  # 'scheduled', 'completed', 'cancelled'
    performance_rating = db.Column(db.Integer)  # 1-5 stars
    strengths = db.Column(db.Text)  # What went well
    areas_of_improvement = db.Column(db.Text)  # What needs work
    mentor_feedback = db.Column(db.Text)
    
    # Follow-up
    followup_needed = db.Column(db.Boolean, default=False)
    followup_notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student = db.relationship('StudentProfile', backref='mock_interviews')


class AlumniNetworking(db.Model):
    """Alumni networking events and meetups"""
    id = db.Column(db.Integer, primary_key=True)
    
    # Event Details
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    event_type = db.Column(db.String(50))  # 'meetup', 'webinar', 'workshop', 'networking'
    
    # Organizer
    organized_by_id = db.Column(db.Integer, db.ForeignKey('alumni_profile.id'))
    
    # Schedule
    event_date = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer)
    timezone = db.Column(db.String(50), default='IST')
    
    # Location/Meeting
    location = db.Column(db.String(200))  # Physical location if offline
    meeting_link = db.Column(db.String(500))  # Video conference link
    is_online = db.Column(db.Boolean, default=True)
    
    # Details
    max_participants = db.Column(db.Integer)
    agenda = db.Column(db.Text)
    
    # Enrollment
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    organizer = db.relationship('AlumniProfile', backref='organized_events', foreign_keys=[organized_by_id])
    registrations = db.relationship('NetworkingEventRegistration', backref='event', cascade='all, delete-orphan')


class NetworkingEventRegistration(db.Model):
    """Students register for alumni networking events"""
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('alumni_networking.id'), nullable=False)
    attendee_id = db.Column(db.Integer, db.ForeignKey('student_profile.id'), nullable=False)
    
    # Registration
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='registered')  # 'registered', 'attended', 'no-show', 'cancelled'
    
    # Relationships
    attendee = db.relationship('StudentProfile', backref='networking_registrations')