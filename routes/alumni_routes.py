"""
Alumni Connect Portal Routes
Handles:
- Alumni profile management
- Job referrals & tracking
- Mentorship slots & bookings
- Mock interviews
- Networking events
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import login_required, current_user
from models import (
    db, User, StudentProfile, AlumniProfile, JobReferral, ReferralApplication,
    MentorshipSlot, MentorshipBooking, MockInterview, AlumniNetworking, NetworkingEventRegistration
)
from datetime import datetime, timedelta
from functools import wraps
from sqlalchemy import func, and_, or_

alumni_bp = Blueprint('alumni', __name__, url_prefix='/alumni')


def alumni_required(f):
    """Decorator to ensure user is logged in and is an alumni"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please login first.', 'warning')
            return redirect(url_for('login'))
        
        if current_user.role != 'alumni':
            flash('This page is only for alumni.', 'danger')
            return redirect(url_for('index'))
        
        return f(*args, **kwargs)
    return decorated_function


# ============ DASHBOARD & PROFILE ============

@alumni_bp.route('/dashboard')
@alumni_required
def dashboard():
    """Alumni dashboard with overview stats"""
    alumni_profile = AlumniProfile.query.filter_by(user_id=current_user.id).first()
    
    if not alumni_profile:
        flash('Complete your profile first!', 'info')
        return redirect(url_for('alumni.edit_profile'))
    
    # Get stats
    job_referrals = JobReferral.query.filter_by(alumni_id=alumni_profile.id).all()
    active_referrals = [ref for ref in job_referrals if ref.is_active]
    
    mentorship_slots = MentorshipSlot.query.filter_by(mentor_id=alumni_profile.id).all()
    bookings = MentorshipBooking.query.filter(
        MentorshipBooking.slot_id.in_([s.id for s in mentorship_slots])
    ).all()
    
    mock_interviews = MockInterview.query.filter_by(mentor_id=alumni_profile.id).all()
    completed_interviews = [m for m in mock_interviews if m.status == 'completed']
    
    organized_events = AlumniNetworking.query.filter_by(organized_by_id=alumni_profile.id).all()
    
    # Total applications across all referrals
    total_applications = sum(ref.applications_count for ref in job_referrals)
    
    stats = {
        'job_referrals': len(active_referrals),
        'total_applications': total_applications,
        'mentorship_slots': len(mentorship_slots),
        'upcoming_bookings': len([b for b in bookings if b.status == 'booked']),
        'mock_interviews_completed': len(completed_interviews),
        'events_organized': len(organized_events)
    }
    
    # Recent activities
    recent_applications = ReferralApplication.query.join(JobReferral).filter(
        JobReferral.alumni_id == alumni_profile.id
    ).order_by(ReferralApplication.applied_at.desc()).limit(5).all()
    
    recent_bookings = MentorshipBooking.query.filter(
        MentorshipBooking.slot_id.in_([s.id for s in mentorship_slots])
    ).order_by(MentorshipBooking.booked_at.desc()).limit(5).all()
    
    return render_template('alumni/dashboard.html',
                         alumni_profile=alumni_profile,
                         stats=stats,
                         recent_applications=recent_applications,
                         recent_bookings=recent_bookings)


@alumni_bp.route('/profile', methods=['GET', 'POST'])
@alumni_required
def edit_profile():
    """Edit alumni profile"""
    alumni_profile = AlumniProfile.query.filter_by(user_id=current_user.id).first()
    
    if not alumni_profile:
        alumni_profile = AlumniProfile(user_id=current_user.id)
        db.session.add(alumni_profile)
        db.session.commit()
    
    if request.method == 'POST':
        try:
            alumni_profile.current_company = request.form.get('current_company')
            alumni_profile.current_designation = request.form.get('current_designation')
            alumni_profile.current_ctc = request.form.get('current_ctc')
            alumni_profile.years_of_experience = int(request.form.get('years_of_experience', 0))
            alumni_profile.phone = request.form.get('phone')
            alumni_profile.linkedin_url = request.form.get('linkedin_url')
            alumni_profile.portfolio_url = request.form.get('portfolio_url')
            alumni_profile.bio = request.form.get('bio')
            alumni_profile.is_mentor = request.form.get('is_mentor') == 'on'
            alumni_profile.is_referrer = request.form.get('is_referrer') == 'on'
            alumni_profile.updated_at = datetime.utcnow()
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('alumni.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating profile: {str(e)}', 'danger')
    
    return render_template('alumni/edit_profile.html', alumni_profile=alumni_profile)


# ============ JOB REFERRALS ============

@alumni_bp.route('/referrals')
@alumni_required
def referrals_list():
    """View all job referrals posted by alumni"""
    alumni_profile = AlumniProfile.query.filter_by(user_id=current_user.id).first()
    
    if not alumni_profile or not alumni_profile.is_referrer:
        flash('You need referrer permissions for this.', 'warning')
        return redirect(url_for('alumni.dashboard'))
    
    referrals = JobReferral.query.filter_by(alumni_id=alumni_profile.id).order_by(
        JobReferral.posted_at.desc()
    ).all()
    
    return render_template('alumni/referrals_list.html', referrals=referrals)


@alumni_bp.route('/referral/new', methods=['GET', 'POST'])
@alumni_required
def create_referral():
    """Create a new job referral"""
    alumni_profile = AlumniProfile.query.filter_by(user_id=current_user.id).first()
    
    if not alumni_profile or not alumni_profile.is_referrer:
        flash('You need referrer permissions for this.', 'warning')
        return redirect(url_for('alumni.dashboard'))
    
    if request.method == 'POST':
        try:
            referral = JobReferral(
                alumni_id=alumni_profile.id,
                company_name=request.form.get('company_name'),
                job_title=request.form.get('job_title'),
                job_link=request.form.get('job_link'),
                description=request.form.get('description'),
                min_cgpa=float(request.form.get('min_cgpa', 0.0)),
                eligible_branches=request.form.get('eligible_branches'),
                eligible_passout_years=request.form.get('eligible_passout_years'),
                is_active=True
            )
            
            deadline_str = request.form.get('deadline')
            if deadline_str:
                referral.deadline = datetime.fromisoformat(deadline_str)
            
            db.session.add(referral)
            db.session.commit()
            flash('Job referral posted successfully!', 'success')
            return redirect(url_for('alumni.referrals_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating referral: {str(e)}', 'danger')
    
    return render_template('alumni/create_referral.html')


@alumni_bp.route('/referral/<int:referral_id>/applications')
@alumni_required
def referral_applications(referral_id):
    """View applications for a specific referral"""
    referral = JobReferral.query.get_or_404(referral_id)
    
    # Ensure alumni owns this referral
    if referral.alumni.user_id != current_user.id:
        flash('You cannot view this.', 'danger')
        return redirect(url_for('alumni.dashboard'))
    
    applications = ReferralApplication.query.filter_by(referral_id=referral_id).order_by(
        ReferralApplication.applied_at.desc()
    ).all()
    
    return render_template('alumni/referral_applications.html',
                         referral=referral,
                         applications=applications)


@alumni_bp.route('/application/<int:app_id>/update-status', methods=['POST'])
@alumni_required
def update_application_status(app_id):
    """Update status of a referral application"""
    application = ReferralApplication.query.get_or_404(app_id)
    
    # Verify ownership
    if application.referral.alumni.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        new_status = request.json.get('status')
        if new_status not in ['applied', 'shortlisted', 'rejected', 'offered']:
            return jsonify({'error': 'Invalid status'}), 400
        
        application.status = new_status
        application.notes = request.json.get('notes', '')
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Status updated'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============ MENTORSHIP ============

@alumni_bp.route('/mentorship/slots')
@alumni_required
def mentor_slots():
    """View mentor's mentorship slots"""
    alumni_profile = AlumniProfile.query.filter_by(user_id=current_user.id).first()
    
    if not alumni_profile or not alumni_profile.is_mentor:
        flash('You need mentor permissions for this.', 'warning')
        return redirect(url_for('alumni.dashboard'))
    
    slots = MentorshipSlot.query.filter_by(mentor_id=alumni_profile.id).all()
    
    return render_template('alumni/mentor_slots.html', slots=slots)


@alumni_bp.route('/mentorship/slot/new', methods=['GET', 'POST'])
@alumni_required
def create_mentor_slot():
    """Create a new mentorship slot"""
    alumni_profile = AlumniProfile.query.filter_by(user_id=current_user.id).first()
    
    if not alumni_profile or not alumni_profile.is_mentor:
        flash('You need mentor permissions for this.', 'warning')
        return redirect(url_for('alumni.dashboard'))
    
    if request.method == 'POST':
        try:
            slot = MentorshipSlot(
                mentor_id=alumni_profile.id,
                day_of_week=request.form.get('day_of_week'),
                start_time=request.form.get('start_time'),
                end_time=request.form.get('end_time'),
                session_duration_minutes=int(request.form.get('session_duration_minutes', 30)),
                max_students=int(request.form.get('max_students', 1)),
                timezone=request.form.get('timezone', 'IST'),
                is_available=True
            )
            
            db.session.add(slot)
            db.session.commit()
            flash('Mentorship slot created!', 'success')
            return redirect(url_for('alumni.mentor_slots'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating slot: {str(e)}', 'danger')
    
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    return render_template('alumni/create_mentor_slot.html', days=days)


@alumni_bp.route('/mentorship/slot/<int:slot_id>/delete', methods=['POST'])
@alumni_required
def delete_mentor_slot(slot_id):
    """Delete a mentorship slot"""
    slot = MentorshipSlot.query.get_or_404(slot_id)
    
    if slot.mentor.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        db.session.delete(slot)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Slot deleted'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@alumni_bp.route('/mentorship/bookings')
@alumni_required
def mentor_bookings():
    """View bookings for mentor's slots"""
    alumni_profile = AlumniProfile.query.filter_by(user_id=current_user.id).first()
    
    if not alumni_profile or not alumni_profile.is_mentor:
        flash('You need mentor permissions for this.', 'warning')
        return redirect(url_for('alumni.dashboard'))
    
    slot_ids = [s.id for s in alumni_profile.mentorship_slots]
    bookings = MentorshipBooking.query.filter(
        MentorshipBooking.slot_id.in_(slot_ids)
    ).order_by(MentorshipBooking.scheduled_date).all()
    
    return render_template('alumni/mentor_bookings.html', bookings=bookings)


@alumni_bp.route('/mentorship/booking/<int:booking_id>/confirm', methods=['POST'])
@alumni_required
def confirm_mentorship_booking(booking_id):
    """Confirm a mentorship booking"""
    booking = MentorshipBooking.query.get_or_404(booking_id)
    
    # Verify ownership
    if booking.slot.mentor.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        booking.meeting_link = request.json.get('meeting_link')
        booking.notes = request.json.get('notes')
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Booking confirmed'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============ MOCK INTERVIEWS ============

@alumni_bp.route('/mock-interviews')
@alumni_required
def mock_interviews():
    """View mock interviews where alumni is mentor"""
    alumni_profile = AlumniProfile.query.filter_by(user_id=current_user.id).first()
    
    if not alumni_profile or not alumni_profile.is_mentor:
        flash('You need mentor permissions for this.', 'warning')
        return redirect(url_for('alumni.dashboard'))
    
    interviews = MockInterview.query.filter_by(mentor_id=alumni_profile.id).order_by(
        MockInterview.scheduled_at.desc()
    ).all()
    
    return render_template('alumni/mock_interviews.html', interviews=interviews)


@alumni_bp.route('/mock-interview/<int:interview_id>/complete', methods=['POST'])
@alumni_required
def complete_mock_interview(interview_id):
    """Mark mock interview as completed and add feedback"""
    interview = MockInterview.query.get_or_404(interview_id)
    
    if interview.mentor.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        interview.status = 'completed'
        interview.actual_end_time = datetime.utcnow()
        interview.performance_rating = int(request.json.get('performance_rating'))
        interview.strengths = request.json.get('strengths')
        interview.areas_of_improvement = request.json.get('areas_of_improvement')
        interview.mentor_feedback = request.json.get('mentor_feedback')
        interview.followup_needed = request.json.get('followup_needed', False)
        interview.followup_notes = request.json.get('followup_notes', '')
        interview.updated_at = datetime.utcnow()
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'Interview completed'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# ============ NETWORKING EVENTS ============

@alumni_bp.route('/events')
@alumni_required
def networking_events():
    """View and organize networking events"""
    alumni_profile = AlumniProfile.query.filter_by(user_id=current_user.id).first()
    
    # Events organized by this alumni
    organized = AlumniNetworking.query.filter_by(organized_by_id=alumni_profile.id).all()
    
    return render_template('alumni/networking_events.html', organized_events=organized)


@alumni_bp.route('/event/new', methods=['GET', 'POST'])
@alumni_required
def create_event():
    """Create a new networking event"""
    alumni_profile = AlumniProfile.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST':
        try:
            event_date_str = request.form.get('event_date')
            event = AlumniNetworking(
                organized_by_id=alumni_profile.id,
                title=request.form.get('title'),
                description=request.form.get('description'),
                event_type=request.form.get('event_type'),
                event_date=datetime.fromisoformat(event_date_str),
                duration_minutes=int(request.form.get('duration_minutes', 60)),
                location=request.form.get('location'),
                meeting_link=request.form.get('meeting_link'),
                is_online=request.form.get('is_online') == 'on',
                max_participants=int(request.form.get('max_participants', 50)),
                agenda=request.form.get('agenda'),
                is_active=True
            )
            
            db.session.add(event)
            db.session.commit()
            flash('Event created successfully!', 'success')
            return redirect(url_for('alumni.networking_events'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating event: {str(e)}', 'danger')
    
    return render_template('alumni/create_event.html')


@alumni_bp.route('/event/<int:event_id>/registrations')
@alumni_required
def event_registrations(event_id):
    """View registrations for an event"""
    event = AlumniNetworking.query.get_or_404(event_id)
    
    if event.organized_by_id and event.organizer.user_id != current_user.id:
        flash('You cannot view this.', 'danger')
        return redirect(url_for('alumni.networking_events'))
    
    registrations = NetworkingEventRegistration.query.filter_by(event_id=event_id).all()
    
    return render_template('alumni/event_registrations.html',
                         event=event,
                         registrations=registrations)


# ============ STUDENT-FACING ENDPOINTS ============

@alumni_bp.route('/discover')
def discover_alumni():
    """Students discover alumni mentors and view referrals"""
    if not current_user.is_authenticated or current_user.role not in ['student', 'alumni']:
        flash('Please login as student to access this.', 'warning')
        return redirect(url_for('login'))
    
    # Active mentors
    mentors = AlumniProfile.query.filter_by(is_mentor=True).all()
    
    # Active job referrals
    referrals = JobReferral.query.filter_by(is_active=True).order_by(
        JobReferral.posted_at.desc()
    ).all()
    
    # Upcoming networking events
    now = datetime.utcnow()
    events = AlumniNetworking.query.filter(
        and_(AlumniNetworking.is_active == True, AlumniNetworking.event_date >= now)
    ).order_by(AlumniNetworking.event_date).all()
    
    return render_template('alumni/discover.html',
                         mentors=mentors,
                         referrals=referrals,
                         events=events)


@alumni_bp.route('/mentor/<int:mentor_id>')
def mentor_profile(mentor_id):
    """View a specific mentor's profile"""
    mentor = AlumniProfile.query.get_or_404(mentor_id)
    
    if not mentor.is_mentor:
        flash('This user is not a mentor.', 'warning')
        return redirect(url_for('alumni.discover_alumni'))
    
    slots = MentorshipSlot.query.filter_by(mentor_id=mentor_id, is_available=True).all()
    
    return render_template('alumni/mentor_profile.html', mentor=mentor, slots=slots)


@alumni_bp.route('/referral/<int:referral_id>/apply', methods=['POST'])
@login_required
def apply_for_referral(referral_id):
    """Student applies for a job referral"""
    if current_user.role not in ['student', 'alumni']:
        return jsonify({'error': 'Only students can apply'}), 403
    
    referral = JobReferral.query.get_or_404(referral_id)
    student_profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if not student_profile:
        return jsonify({'error': 'Student profile not found'}), 404
    
    try:
        # Check if already applied
        existing = ReferralApplication.query.filter_by(
            referral_id=referral_id,
            student_id=student_profile.id
        ).first()
        
        if existing:
            return jsonify({'error': 'Already applied'}), 409
        
        application = ReferralApplication(
            referral_id=referral_id,
            student_id=student_profile.id,
            status='applied'
        )
        
        referral.applications_count += 1
        db.session.add(application)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Applied successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@alumni_bp.route('/event/<int:event_id>/register', methods=['POST'])
@login_required
def register_for_event(event_id):
    """Student registers for a networking event"""
    if current_user.role not in ['student', 'alumni']:
        return jsonify({'error': 'Only students can register'}), 403
    
    event = AlumniNetworking.query.get_or_404(event_id)
    student_profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if not student_profile:
        return jsonify({'error': 'Student profile not found'}), 404
    
    try:
        # Check if already registered
        existing = NetworkingEventRegistration.query.filter_by(
            event_id=event_id,
            attendee_id=student_profile.id
        ).first()
        
        if existing:
            return jsonify({'error': 'Already registered'}), 409
        
        # Check capacity
        registration_count = NetworkingEventRegistration.query.filter_by(
            event_id=event_id,
            status='registered'
        ).count()
        
        if event.max_participants and registration_count >= event.max_participants:
            return jsonify({'error': 'Event is full'}), 409
        
        registration = NetworkingEventRegistration(
            event_id=event_id,
            attendee_id=student_profile.id,
            status='registered'
        )
        
        db.session.add(registration)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Registered successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
