from flask import Flask, render_template, redirect, url_for, request, session, flash, jsonify, send_file
from flask_login import LoginManager, login_required, current_user, login_user, logout_user
from models import db, User, StudentProfile, JobDrive, RecruitmentDrive, EligibilityCriteria, EligibleStudent, InterviewSlot, Notification, PasswordResetLog
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from utils.bot_logic import placement_bot
from utils.pdf_helper import generate_resume
from sqlalchemy.exc import IntegrityError
from datetime import datetime
import os
import json
from io import BytesIO
import smtplib
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from email.message import EmailMessage
from routes import alumni_bp  # Import alumni blueprint

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)


# Jinja filter to parse JSON stored as text in DB
@app.template_filter('fromjson')
def fromjson_filter(s):
    if not s:
        return []
    try:
        return json.loads(s)
    except Exception:
        return []

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    """Load user from database"""
    return User.query.get(int(user_id))

# Register blueprints
app.register_blueprint(alumni_bp)


def send_email(to_address, subject, body, html_body=None):
    """Send email using SMTP settings from app config. Supports both plain text and HTML."""
    mail_server = app.config.get('MAIL_SERVER')
    mail_port = app.config.get('MAIL_PORT')
    mail_username = app.config.get('MAIL_USERNAME')
    mail_password = app.config.get('MAIL_PASSWORD')
    mail_use_tls = app.config.get('MAIL_USE_TLS', True)
    default_sender = app.config.get('MAIL_DEFAULT_SENDER') or mail_username

    # If mail server not configured, log warning and return gracefully
    if not mail_server or not mail_username or not mail_password:
        app.logger.warning(f'Email not sent (mail server not configured): {to_address} - {subject}')
        print(f"\n⚠️  EMAIL WOULD HAVE BEEN SENT:")
        print(f"   To: {to_address}")
        print(f"   Subject: {subject}")
        print(f"\n   To enable email, set these environment variables:")
        print(f"   - MAIL_SERVER (e.g., smtp.gmail.com)")
        print(f"   - MAIL_USERNAME (your email)")
        print(f"   - MAIL_PASSWORD (app password from Gmail)")
        print(f"   - MAIL_PORT (default: 587)")
        print(f"   - MAIL_USE_TLS (default: True)\n")
        return True  # Return success to not break the flow

    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = default_sender
    msg['To'] = to_address
    msg.set_content(body)
    
    # Attach HTML alternative if provided
    if html_body:
        msg.add_alternative(html_body, subtype='html')

    try:
        smtp = smtplib.SMTP(mail_server, mail_port, timeout=10)
        try:
            if mail_use_tls:
                smtp.starttls()
            smtp.login(mail_username, mail_password)
            smtp.send_message(msg)
            print(f"✓ Email sent to {to_address}")
            return True
        finally:
            smtp.quit()
    except Exception as e:
        app.logger.error(f'Failed to send email: {str(e)}')
        print(f"✗ Failed to send email: {str(e)}")
        raise


def get_client_ip():
    """Get client IP address from request"""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0]
    return request.remote_addr or 'unknown'


def log_password_reset(user_id, email, action, reason=None, token=None):
    """Log password reset attempts for security auditing"""
    try:
        log_entry = PasswordResetLog(
            user_id=user_id,
            email=email,
            action=action,
            ip_address=get_client_ip(),
            reason=reason,
            token=token[:50] if token else None  # Store only first 50 chars for security
        )
        db.session.add(log_entry)
        db.session.commit()
    except Exception as e:
        app.logger.warning(f'Failed to log password reset: {str(e)}')


def generate_password_reset_email(user_name, reset_link, expiry_hours=1):
    """Generate HTML email for password reset"""
    html_body = f"""
    <html>
        <head>
            <style>
                body {{ font-family: 'Arial', sans-serif; background-color: #f5f5f5; margin: 0; padding: 0; }}
                .container {{ max-width: 600px; margin: 20px auto; background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 28px; }}
                .content {{ padding: 30px; color: #333; }}
                .content p {{ line-height: 1.6; margin: 10px 0; }}
                .reset-btn {{ display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 12px 30px; border-radius: 5px; text-decoration: none; margin: 20px 0; font-weight: bold; }}
                .warning {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 20px 0; border-radius: 4px; }}
                .footer {{ background: #f9f9f9; padding: 20px; text-align: center; color: #999; font-size: 12px; border-top: 1px solid #eee; }}
                .expiry-notice {{ color: #d32f2f; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔒 Password Reset Request</h1>
                </div>
                <div class="content">
                    <p>Hello <strong>{user_name}</strong>,</p>
                    <p>We received a request to reset the password for your PlacementPro account.</p>
                    <p style="text-align: center;">
                        <a href="{reset_link}" class="reset-btn">Reset Your Password</a>
                    </p>
                    <p style="margin-top: 20px;">Or copy this link in your browser:</p>
                    <p style="word-break: break-all; background: #f5f5f5; padding: 10px; border-radius: 4px; font-size: 12px;"><code>{reset_link}</code></p>
                    <div class="warning">
                        <p style="margin: 0;"><strong>⏰ Security Notice</strong></p>
                        <p style="margin: 0;">This link will expire in <span class="expiry-notice">{expiry_hours} hour(s)</span>.</p>
                    </div>
                    <p style="margin-top: 20px; color: #777;">If you did not request this password reset, please ignore this email. Your account is secure.</p>
                    <p style="font-size: 12px; color: #999;">For security reasons, never share this email or the reset link with anyone else.</p>
                </div>
                <div class="footer">
                    <p>&copy; 2026 PlacementPro | Placement Management System</p>
                    <p>This is an automated message, please do not reply to this email.</p>
                </div>
            </div>
        </body>
    </html>
    """
    return html_body


def generate_reset_token(email):
    s = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    return s.dumps(email, salt='password-reset-salt')


def confirm_reset_token(token, expiration=3600):
    s = URLSafeTimedSerializer(app.config['SECRET_KEY'])
    try:
        email = s.loads(token, salt='password-reset-salt', max_age=expiration)
    except (SignatureExpired, BadSignature):
        return None
    return email

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/help')
def help():
    return render_template('help.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    # Predefined security questions
    security_questions = [
        "What is your mother's maiden name?",
        "What was the name of your first pet?",
        "What is your favorite book?",
        "What city were you born in?",
        "What is the name of your best friend from childhood?",
        "What was the name of your first school?",
        "What is your favorite color?",
        "What is your favorite movie?"
    ]
    
    if request.method == 'POST':
        email = request.form['email']
        
        # Check if email already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please use a different email or login.', 'warning')
            return render_template('register.html', security_questions=security_questions)
        
        try:
            hashed_pw = generate_password_hash(request.form['password'])
            
            # Get security question and answer from form (optional for backward compatibility)
            security_question = request.form.get('security_question', None)
            security_answer = request.form.get('security_answer', None)
            hashed_answer = None
            
            if security_answer:
                hashed_answer = generate_password_hash(security_answer.lower().strip())
            
            new_user = User(
                full_name=request.form['name'],
                email=email,
                password=hashed_pw,
                role=request.form['role'],
                security_question=security_question,
                security_answer=hashed_answer
            )
            db.session.add(new_user)
            db.session.commit()
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Registration error: {str(e)}')
            flash('An error occurred during registration. Please try again.', 'danger')
    
    return render_template('register.html', security_questions=security_questions)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and check_password_hash(user.password, request.form['password']):
            # Use Flask-Login to properly authenticate user
            login_user(user)
            session['user_id'] = user.id
            session['role'] = user.role
            # Role-based redirect
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user.role == 'alumni':
                return redirect(url_for('alumni.dashboard'))
            else:  # student or default
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    return render_template('login.html')


# ===== ALUMNI SPECIFIC ROUTES =====
@app.route('/alumni/signin', methods=['GET', 'POST'])
def alumni_login():
    """Alumni-specific login page"""
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and user.role == 'alumni' and check_password_hash(user.password, request.form['password']):
            # Use Flask-Login to properly authenticate user
            login_user(user)
            session['user_id'] = user.id
            session['role'] = user.role
            return redirect(url_for('alumni.dashboard'))
        else:
            flash('Invalid email or password for alumni account', 'danger')
    return render_template('alumni_login.html')


@app.route('/alumni/signup', methods=['GET', 'POST'])
def alumni_register():
    """Alumni-specific registration page"""
    security_questions = [
        "What is your mother's maiden name?",
        "What was the name of your first pet?",
        "What is your favorite book?",
        "What city were you born in?",
        "What is the name of your best friend from childhood?",
        "What was the name of your first school?",
        "What is your favorite color?",
        "What is your favorite movie?"
    ]
    
    if request.method == 'POST':
        email = request.form['email']
        
        # Check if email already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please use a different email or login.', 'warning')
            return render_template('alumni_register.html', security_questions=security_questions)
        
        try:
            hashed_pw = generate_password_hash(request.form['password'])
            security_question = request.form.get('security_question', None)
            security_answer = request.form.get('security_answer', None)
            hashed_answer = None
            
            if security_answer:
                hashed_answer = generate_password_hash(security_answer.lower().strip())
            
            new_user = User(
                full_name=request.form['name'],
                email=email,
                password=hashed_pw,
                role='alumni',  # Force alumni role
                security_question=security_question,
                security_answer=hashed_answer
            )
            db.session.add(new_user)
            db.session.commit()
            flash('Alumni account created successfully! Please log in.', 'success')
            return redirect(url_for('alumni_login'))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Alumni registration error: {str(e)}')
            flash('An error occurred during registration. Please try again.', 'danger')
    
    return render_template('alumni_register.html', security_questions=security_questions)


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        
        # If user exists, verify security answer (if set)
        if user:
            # Check if user has security question/answer set
            if hasattr(user, 'security_answer') and user.security_answer:
                security_answer = request.form.get('security_answer', '').lower().strip()
                
                # Check if security answer is correct
                if not check_password_hash(user.security_answer, security_answer):
                    # Wrong security answer
                    log_password_reset(user.id, user.email, 'failed', reason='Invalid security answer')
                    flash('Invalid security answer. Please try again.', 'danger')
                    return render_template('forgot_password.html')
            
            # If we reach here, either user has no security answer or answer is correct
            try:
                token = generate_reset_token(user.email)
                reset_link = url_for('reset_password', token=token, _external=True)
                subject = '🔒 PlacementPro - Password Reset Request'
                
                # Generate HTML email
                html_body = generate_password_reset_email(user.full_name, reset_link, expiry_hours=1)
                plain_body = f"Hello {user.full_name},\n\nTo reset your password, click this link:\n{reset_link}\n\nThis link expires in 1 hour.\n\nIf you didn't request this, ignore this email.\n\nRegards,\nPlacementPro Team"
                
                send_email(user.email, subject, plain_body, html_body)
                log_password_reset(user.id, user.email, 'requested', token=token)
                
            except Exception as e:
                app.logger.exception('Failed to send password reset email')
                log_password_reset(user.id, user.email, 'failed', reason=str(e))
                flash('Could not send reset email. Please contact admin.', 'danger')
                return redirect(url_for('login'))
            
            flash('If an account with that email exists, a password reset link has been sent to your email.', 'info')
            return redirect(url_for('login'))
        else:
            # User not found - log attempt
            try:
                log_password_reset(0, email, 'failed', reason='Email not found')
            except:
                pass  # Logging should not fail the request
        
        # Still show neutral message to prevent account enumeration
        flash('If an account with that email exists, a password reset link has been sent.', 'info')
        return redirect(url_for('login'))
    
    return render_template('forgot_password.html')

@app.route('/student/dashboard')
def student_dashboard():
    if session.get('role') != 'student':
        return redirect(url_for('login'))
    
    # Get the logged-in student's profile
    student = StudentProfile.query.filter_by(user_id=session['user_id']).first()

    # Build personalized live feed: show drives student is eligible for
    eligible_drives = []
    drives = RecruitmentDrive.query.order_by(RecruitmentDrive.drive_date).all()
    for d in drives:
        crit = EligibilityCriteria.query.filter_by(drive_id=d.id).first()
        if not crit or not student:
            continue

        # numeric checks
        if student.tenth_percentage < crit.min_tenth_percentage:
            continue
        if student.twelfth_percentage < crit.min_twelfth_percentage:
            continue
        if student.cgpa < crit.min_cgpa:
            continue
        if student.backlogs > crit.max_backlogs:
            continue

        # branch/year matching (normalize)
        branches = [b.strip().upper() for b in (crit.eligible_branches or '').split(',') if b.strip()]
        years = [int(y.strip()) for y in (crit.eligible_passout_years or '').split(',') if y.strip().isdigit()]

        br = (student.branch or '').upper()
        year_ok = (not years) or (int(student.passout_year) in years)
        branch_ok = False
        if not branches:
            branch_ok = True
        else:
            for code in branches:
                if br == code or code in br or br in code:
                    branch_ok = True
                    break

        if branch_ok and year_ok:
            eligible_drives.append({'drive': d, 'criteria': crit})

    return render_template('student/dashboard.html', student=student, eligible_drives=eligible_drives)

@app.route('/student/profile', methods=['GET', 'POST'])
def student_profile():
    if session.get('role') != 'student':
        return redirect(url_for('login'))
    # Prefer session user_id but fall back to current_user
    user_id = session.get('user_id') or (current_user.id if current_user and current_user.is_authenticated else None)
    if not user_id:
        return redirect(url_for('login'))

    student = StudentProfile.query.filter_by(user_id=user_id).first()

    if request.method == 'POST':
        usn = (request.form.get('usn') or '').strip()
        try:
            if student:
                # Update existing profile. Ensure USN isn't used by another account.
                if usn and usn != (student.usn or ''):
                    existing = StudentProfile.query.filter_by(usn=usn).first()
                    if existing and existing.user_id != user_id:
                        flash('USN already in use by another account.', 'danger')
                        return redirect(url_for('student_profile'))
                    student.usn = usn

                student.branch = request.form.get('branch')
                student.tenth_percentage = float(request.form.get('tenth_percentage') or 0)
                student.twelfth_percentage = float(request.form.get('twelfth_percentage') or 0)
                student.cgpa = float(request.form.get('cgpa') or 0)
                student.backlogs = int(request.form.get('backlogs') or 0)
                student.skills = request.form.get('skills')
                student.projects = request.form.get('projects')
                student.certifications = request.form.get('certifications')
                student.passout_year = int(request.form.get('passout_year') or student.passout_year or 0)
            else:
                # Creating new profile: validate USN uniqueness first
                if usn:
                    existing = StudentProfile.query.filter_by(usn=usn).first()
                    if existing:
                        flash('USN already in use by another account. Please use a unique USN.', 'danger')
                        return redirect(url_for('student_profile'))

                student = StudentProfile(
                    user_id=user_id,
                    usn=usn or None,
                    branch=request.form.get('branch'),
                    tenth_percentage=float(request.form.get('tenth_percentage') or 0),
                    twelfth_percentage=float(request.form.get('twelfth_percentage') or 0),
                    cgpa=float(request.form.get('cgpa') or 0),
                    backlogs=int(request.form.get('backlogs') or 0),
                    skills=request.form.get('skills'),
                    projects=request.form.get('projects'),
                    certifications=request.form.get('certifications'),
                    passout_year=int(request.form.get('passout_year') or 0)
                )
                db.session.add(student)

            db.session.commit()
            flash('Profile saved successfully!', 'success')
            return redirect(url_for('student_dashboard'))
        except IntegrityError as ie:
            db.session.rollback()
            app.logger.exception('IntegrityError saving student profile')
            flash('Error saving profile: duplicate field (USN may already exist).', 'danger')
        except Exception as e:
            db.session.rollback()
            app.logger.exception('Error saving student profile')
            flash(f'Error saving profile: {str(e)}', 'danger')

    return render_template('student/profile.html', student=student)

@app.route('/student/apply/<int:drive_id>', methods=['POST', 'GET'])
def apply_for_drive(drive_id):
    """Allow students to apply for a recruitment drive"""
    if session.get('role') != 'student':
        flash('Only students can apply for drives.', 'danger')
        return redirect(url_for('login'))
    
    user_id = session.get('user_id')
    student = StudentProfile.query.filter_by(user_id=user_id).first()
    
    if not student:
        flash('Please complete your profile first before applying.', 'warning')
        return redirect(url_for('student_profile'))
    
    drive = RecruitmentDrive.query.get(drive_id)
    if not drive:
        flash('Drive not found.', 'danger')
        return redirect(url_for('student_dashboard'))
    
    # Check if student is already marked as eligible/applied for this drive
    existing = EligibleStudent.query.filter_by(drive_id=drive_id, student_id=student.id).first()
    
    if existing:
        flash(f'You have already applied for {drive.company_name}.', 'info')
    else:
        # Add student as eligible/applied for this drive
        eligible_entry = EligibleStudent(drive_id=drive_id, student_id=student.id)
        db.session.add(eligible_entry)
        db.session.commit()
        flash(f'✓ Successfully applied for {drive.company_name}! Good luck!', 'success')
    
    return redirect(url_for('student_dashboard'))

@app.route('/student/resume/builder', methods=['GET', 'POST'])
@login_required
def resume_builder():
    """Resume builder interface for students"""
    if current_user.role != 'student':
        return redirect(url_for('login'))
    
    student = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if request.method == 'POST':
        # Handle form submission
        if student:
            student.phone = request.form.get('phone')
            student.linkedin_url = request.form.get('linkedin_url')
            student.github_url = request.form.get('github_url')
            student.portfolio_url = request.form.get('portfolio_url')
            student.professional_summary = request.form.get('professional_summary')
            
            # Save JSON data for complex fields
            if request.form.get('work_experience'):
                student.work_experience = request.form.get('work_experience')
            if request.form.get('internships'):
                student.internships = request.form.get('internships')
            if request.form.get('detailed_projects'):
                student.detailed_projects = request.form.get('detailed_projects')
            if request.form.get('technical_skills'):
                student.technical_skills = request.form.get('technical_skills')
            if request.form.get('detailed_certifications'):
                student.detailed_certifications = request.form.get('detailed_certifications')
            if request.form.get('languages'):
                student.languages = request.form.get('languages')
            if request.form.get('additional_education'):
                student.additional_education = request.form.get('additional_education')
            if request.form.get('achievements'):
                student.achievements = request.form.get('achievements')
            
            db.session.commit()
            flash('Resume saved successfully!', 'success')
            return jsonify({'success': True, 'message': 'Resume saved'})
        else:
            return jsonify({'success': False, 'message': 'Student profile not found'})
    
    return render_template('student/resume_builder.html', student=student)

@app.route('/student/resume/save', methods=['POST'])
@login_required
def save_resume():
    """AJAX endpoint to save resume data"""
    if current_user.role != 'student':
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    try:
        student = StudentProfile.query.filter_by(user_id=current_user.id).first()
        
        if not student:
            return jsonify({'success': False, 'message': 'Student profile not found'}), 404
        
        # Update resume fields
        student.phone = request.form.get('phone', '')
        student.linkedin_url = request.form.get('linkedin_url', '')
        student.github_url = request.form.get('github_url', '')
        student.portfolio_url = request.form.get('portfolio_url', '')
        student.professional_summary = request.form.get('professional_summary', '')
        student.work_experience = request.form.get('work_experience', '[]')
        student.internships = request.form.get('internships', '[]')
        student.detailed_projects = request.form.get('detailed_projects', '[]')
        student.technical_skills = request.form.get('technical_skills', '[]')
        student.detailed_certifications = request.form.get('detailed_certifications', '[]')
        student.languages = request.form.get('languages', '[]')
        student.additional_education = request.form.get('additional_education', '[]')
        student.achievements = request.form.get('achievements', '[]')
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'Resume saved successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error saving resume: {str(e)}'}), 500

@app.route('/student/resume/preview')
@login_required
def resume_preview():
    """Display professional resume preview"""
    if current_user.role != 'student':
        return redirect(url_for('login'))
    
    student = StudentProfile.query.filter_by(user_id=current_user.id).first()
    
    if not student:
        flash('Please complete your profile first', 'warning')
        return redirect(url_for('student_profile'))
    
    return render_template('student/resume_preview.html', student=student)


@app.route('/student/resume/download')
@login_required
def resume_download():
    """Render resume preview as PDF and send as download."""
    if current_user.role != 'student':
        return redirect(url_for('login'))

    student = StudentProfile.query.filter_by(user_id=current_user.id).first()
    if not student:
        flash('Please complete your profile first', 'warning')
        return redirect(url_for('student_profile'))

    # Render HTML
    html = render_template('student/resume_preview.html', student=student)

    # Try WeasyPrint first
    try:
        from weasyprint import HTML, CSS
        css_path = os.path.join(app.root_path, 'static', 'css', 'resume.css')
        pdf_bytes = HTML(string=html, base_url=request.host_url).write_pdf(stylesheets=[CSS(css_path)])
        return send_file(BytesIO(pdf_bytes), mimetype='application/pdf', as_attachment=True,
                         download_name=f"{current_user.full_name.replace(' ', '_')}_resume.pdf")
    except Exception:
        app.logger.info('WeasyPrint not available or failed, trying pdfkit fallback')

    # Fallback to pdfkit (wkhtmltopdf) if WeasyPrint not available
    try:
        import pdfkit
        options = {'enable-local-file-access': None}
        css_path = os.path.join(app.root_path, 'static', 'css', 'resume.css')
        # Create a temporary HTML file with proper base
        pdf = pdfkit.from_string(html, False, options=options)
        return send_file(BytesIO(pdf), mimetype='application/pdf', as_attachment=True,
                         download_name=f"{current_user.full_name.replace(' ', '_')}_resume.pdf")
    except Exception as e:
        app.logger.exception('PDF generation failed')
        flash('PDF generation is not available on the server. Install WeasyPrint or wkhtmltopdf.', 'danger')
        return redirect(url_for('resume_preview'))

@app.route('/logout')
def logout():
    logout_user()
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/admin/password-reset-logs')
def admin_password_reset_logs():
    """View password reset attempts for security auditing"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    # Pagination
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get logs with pagination
    logs = PasswordResetLog.query.order_by(PasswordResetLog.created_at.desc()).paginate(page=page, per_page=per_page)
    
    # Statistics
    stats = {
        'total_attempts': PasswordResetLog.query.count(),
        'requested': PasswordResetLog.query.filter_by(action='requested').count(),
        'completed': PasswordResetLog.query.filter_by(action='completed').count(),
        'failed': PasswordResetLog.query.filter_by(action='failed').count(),
        'today': PasswordResetLog.query.filter(PasswordResetLog.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)).count()
    }
    
    return render_template('admin/password_reset_logs.html', logs=logs, stats=stats)

# --- PLACEMENT MANAGEMENT SYSTEM (TPO ADMIN) ---

@app.route('/admin/dashboard')
def admin_dashboard():
    """Main TPO Admin Control Center"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    # Get all recruitment drives
    drives = RecruitmentDrive.query.filter_by(created_by=session['user_id']).all()
    
    # Get statistics
    stats = {
        'total_drives': len(drives),
        'active_drives': len([d for d in drives if d.drive_date > datetime.utcnow()]),
        'total_interviews_scheduled': len(InterviewSlot.query.all()),
        'notifications_sent': len(Notification.query.filter_by(student_id=session['user_id']).all())
    }
    
    return render_template('admin/dashboard.html', drives=drives, stats=stats)

@app.route('/admin/create-drive', methods=['GET', 'POST'])
def create_drive():
    """Create a new recruitment drive"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            drive = RecruitmentDrive(
                company_name=request.form['company_name'],
                position=request.form['position'],
                package=request.form['package'],
                drive_date=datetime.strptime(request.form['drive_date'], '%Y-%m-%d'),
                created_by=session['user_id']
            )
            db.session.add(drive)
            db.session.commit()
            
            # Redirect to set criteria for this drive
            flash(f'Drive created! Now set eligibility criteria.', 'success')
            return redirect(url_for('set_criteria', drive_id=drive.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating drive: {str(e)}', 'danger')
    
    return render_template('admin/create_drive.html')

@app.route('/admin/set-criteria/<int:drive_id>', methods=['GET', 'POST'])
def set_criteria(drive_id):
    """Set eligibility criteria for a recruitment drive"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    drive = RecruitmentDrive.query.get_or_404(drive_id)
    existing_criteria = EligibilityCriteria.query.filter_by(drive_id=drive_id).first()
    
    if request.method == 'POST':
        try:
            if existing_criteria:
                # Update existing criteria
                existing_criteria.min_tenth_percentage = float(request.form['min_tenth_percentage'])
                existing_criteria.min_twelfth_percentage = float(request.form['min_twelfth_percentage'])
                existing_criteria.min_cgpa = float(request.form['min_cgpa'])
                existing_criteria.max_backlogs = int(request.form['max_backlogs'])
                existing_criteria.eligible_branches = request.form['eligible_branches']
                existing_criteria.eligible_passout_years = request.form['eligible_passout_years']
            else:
                # Create new criteria
                criteria = EligibilityCriteria(
                    drive_id=drive_id,
                    min_tenth_percentage=float(request.form['min_tenth_percentage']),
                    min_twelfth_percentage=float(request.form['min_twelfth_percentage']),
                    min_cgpa=float(request.form['min_cgpa']),
                    max_backlogs=int(request.form['max_backlogs']),
                    eligible_branches=request.form['eligible_branches'],
                    eligible_passout_years=request.form['eligible_passout_years']
                )
                db.session.add(criteria)
            
            db.session.commit()
            flash('Eligibility criteria set successfully!', 'success')
            return redirect(url_for('filter_eligible', drive_id=drive_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error setting criteria: {str(e)}', 'danger')
    
    return render_template('admin/set_criteria.html', drive=drive, criteria=existing_criteria)

@app.route('/admin/filter-eligible/<int:drive_id>')
def filter_eligible(drive_id):
    """Filter and display eligible students for a drive"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    drive = RecruitmentDrive.query.get_or_404(drive_id)
    criteria = EligibilityCriteria.query.filter_by(drive_id=drive_id).first()
    
    if not criteria:
        flash('Please set eligibility criteria first!', 'warning')
        return redirect(url_for('set_criteria', drive_id=drive_id))
    
    # Parse eligible branches and years (normalize)
    eligible_branches = [b.strip().upper() for b in (criteria.eligible_branches or '').split(',') if b.strip()]
    eligible_years = [int(y.strip()) for y in (criteria.eligible_passout_years or '').split(',') if y.strip().isdigit()]

    # First apply numeric filters in the DB for performance
    candidates = StudentProfile.query.filter(
        StudentProfile.tenth_percentage >= criteria.min_tenth_percentage,
        StudentProfile.twelfth_percentage >= criteria.min_twelfth_percentage,
        StudentProfile.cgpa >= criteria.min_cgpa,
        StudentProfile.backlogs <= criteria.max_backlogs
    ).all()

    # Now perform more flexible branch/year matching in Python to handle variations
    eligible_students = []
    for s in candidates:
        br = (s.branch or '').upper()
        year = int(s.passout_year) if s.passout_year else None

        branch_ok = False
        if not eligible_branches:
            branch_ok = True
        else:
            for code in eligible_branches:
                # accept exact match or substring match (e.g., 'COMPUTER SCIENCE' vs 'CSE')
                if br == code or code in br or br in code:
                    branch_ok = True
                    break

        year_ok = (not eligible_years) or (year in eligible_years)

        if branch_ok and year_ok:
            eligible_students.append(s)

    # Clear old eligible students and add new ones (use bulk delete)
    EligibleStudent.query.filter_by(drive_id=drive_id).delete(synchronize_session=False)
    for student in eligible_students:
        eligible_entry = EligibleStudent(drive_id=drive_id, student_id=student.id)
        db.session.add(eligible_entry)
    
    db.session.commit()
    
    return render_template('admin/filter_eligible.html', 
                          drive=drive, 
                          eligible_students=eligible_students,
                          criteria=criteria,
                          count=len(eligible_students))

@app.route('/admin/notify-eligible/<int:drive_id>', methods=['POST'])
def notify_eligible(drive_id):
    """Send notifications to all eligible students"""
    if session.get('role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 403
    
    drive = RecruitmentDrive.query.get_or_404(drive_id)
    eligible = EligibleStudent.query.filter_by(drive_id=drive_id).all()
    
    notification_count = 0
    for entry in eligible:
        if not entry.is_notified:
            # Create notification record
            notification = Notification(
                drive_id=drive_id,
                student_id=entry.student_id,
                notification_type='eligibility',
                message=f"You are eligible for {drive.company_name} - {drive.position} (Package: {drive.package})"
            )
            db.session.add(notification)
            entry.is_notified = True
            entry.notification_sent_at = datetime.utcnow()
            notification_count += 1
    
    db.session.commit()
    
    flash(f'Notifications sent to {notification_count} eligible students!', 'success')
    return redirect(url_for('schedule_interviews', drive_id=drive_id))

@app.route('/admin/schedule-interviews/<int:drive_id>', methods=['GET', 'POST'])
def schedule_interviews(drive_id):
    """Interview scheduling interface"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    drive = RecruitmentDrive.query.get_or_404(drive_id)
    eligible = EligibleStudent.query.filter_by(drive_id=drive_id).all()
    scheduled_slots = InterviewSlot.query.filter_by(drive_id=drive_id).all()
    
    if request.method == 'POST':
        try:
            student_id = int(request.form['student_id'])
            interview_time = datetime.strptime(request.form['interview_time'], '%Y-%m-%dT%H:%M')
            venue = request.form.get('venue', 'Main Campus')
            
            # Check for time slot conflicts
            conflict = InterviewSlot.query.filter(
                InterviewSlot.drive_id == drive_id,
                InterviewSlot.interview_time == interview_time
            ).first()
            
            if conflict:
                flash('This time slot is already booked! Please select another.', 'warning')
            else:
                slot = InterviewSlot(
                    drive_id=drive_id,
                    student_id=student_id,
                    interview_time=interview_time,
                    venue=venue
                )
                db.session.add(slot)
                
                # Send interview scheduled notification
                notification = Notification(
                    drive_id=drive_id,
                    student_id=student_id,
                    notification_type='interview_scheduled',
                    message=f"Your interview for {drive.company_name} is scheduled on {interview_time.strftime('%Y-%m-%d %H:%M')} at {venue}"
                )
                db.session.add(notification)
                db.session.commit()
                
                flash('Interview slot scheduled successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error scheduling interview: {str(e)}', 'danger')
    
    # Get students not yet scheduled
    scheduled_student_ids = [s.student_id for s in scheduled_slots]
    unscheduled = [e.student for e in eligible if e.student_id not in scheduled_student_ids]
    
    return render_template('admin/schedule_interviews.html',
                          drive=drive,
                          eligible_students=eligible,
                          scheduled_slots=scheduled_slots,
                          unscheduled_students=unscheduled)

@app.route('/admin/interviews/<int:drive_id>')
def view_interviews(drive_id):
    """View interview schedule for a drive"""
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    drive = RecruitmentDrive.query.get_or_404(drive_id)
    interviews = InterviewSlot.query.filter_by(drive_id=drive_id).order_by(InterviewSlot.interview_time).all()
    
    return render_template('admin/view_interviews.html', drive=drive, interviews=interviews)

# --- OLD CRITERIA ENGINE (KEPT FOR COMPATIBILITY) ---
# ... (existing routes like /login and /admin/dashboard) ...

@app.route('/admin/criteria', methods=['GET', 'POST'])
def admin_criteria():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))

    students = []
    if request.method == 'POST':
        min_cgpa = float(request.form.get('min_cgpa', 0))
        branch = request.form.get('branch', 'All')
        max_backlogs = int(request.form.get('max_backlogs', 0))

        # Query the database based on form inputs
        query = StudentProfile.query.filter(StudentProfile.cgpa >= min_cgpa, StudentProfile.backlogs <= max_backlogs)
        
        if branch != 'All':
            query = query.filter(StudentProfile.branch == branch)
            
        students = query.all()
        
    return render_template('admin/criteria.html', students=students)

@app.route('/ask_bot', methods=['POST'])
def ask_bot():
    """Endpoint for the PlacementBot to process queries."""
    # Ensure the request is JSON
    data = request.get_json()
    if not data or 'message' not in data:
        return {"response": "I didn't receive a message."}, 400
        
    user_message = data.get('message')
    # Call the logic from utils/bot_logic.py
    response = placement_bot.get_response(user_message)
    return {"response": response}

@app.route('/student/resume')
def resume_wizard():
    if session.get('role') != 'student':
        return redirect(url_for('login'))
    
    # Get the logged-in student's profile
    student = StudentProfile.query.filter_by(user_id=session['user_id']).first()
    if not student:
        flash('Please complete your student profile first.', 'warning')
        return redirect(url_for('student_dashboard'))
    return render_template('student/resume.html', student=student)

@app.route('/student/generate-pdf')
def generate_resume_pdf():
    if session.get('role') != 'student':
        return redirect(url_for('login'))

    # Fetch the logged-in student's data
    student = StudentProfile.query.filter_by(user_id=session['user_id']).first()
    if not student:
        flash('Please complete your student profile first.', 'warning')
        return redirect(url_for('student_dashboard'))
    
    user = User.query.get(session['user_id'])

    # Gather all resume data from StudentProfile
    student_data = {
        'name': user.full_name,
        'email': user.email,
        'usn': student.usn,
        'branch': student.branch,
        'cgpa': student.cgpa,
        'phone': getattr(student, 'phone', ''),
        'linkedin_url': getattr(student, 'linkedin_url', ''),
        'github_url': getattr(student, 'github_url', ''),
        'portfolio_url': getattr(student, 'portfolio_url', ''),
        'professional_summary': getattr(student, 'professional_summary', ''),
        'additional_education': getattr(student, 'additional_education', '[]'),
        'work_experience': getattr(student, 'work_experience', '[]'),
        'internships': getattr(student, 'internships', '[]'),
        'detailed_projects': getattr(student, 'detailed_projects', '[]'),
        'technical_skills': getattr(student, 'technical_skills', '[]'),
        'detailed_certifications': getattr(student, 'detailed_certifications', '[]'),
        'languages': getattr(student, 'languages', '[]'),
        'achievements': getattr(student, 'achievements', '[]'),
    }

    # Generate the PDF
    from flask import send_file
    file_path = generate_resume(student_data) 
    
    # Send as downloadable file
    return send_file(file_path, as_attachment=True, download_name=f"{student.usn}_resume.pdf")


@app.route('/student/resume/download')
def download_resume():
    """Download resume as PDF - same as /student/generate-pdf"""
    return generate_resume_pdf()


# --- Password reset confirmation route ---
@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    email = confirm_reset_token(token)
    if not email:
        flash('The password reset link is invalid or has expired.', 'danger')
        return redirect(url_for('forgot_password'))

    user = User.query.filter_by(email=email).first()
    if not user:
        flash('Invalid user.', 'danger')
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        pw = request.form.get('password')
        pw2 = request.form.get('confirm_password')
        if not pw or pw != pw2:
            flash('Passwords do not match or are empty.', 'warning')
            return render_template('reset_password.html', token=token)

        try:
            user.password = generate_password_hash(pw)
            db.session.commit()
            log_password_reset(user.id, user.email, 'completed', token=token)
            flash('✅ Your password has been updated successfully! Please log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            app.logger.exception('Failed to update password')
            log_password_reset(user.id, user.email, 'failed', reason=str(e))
            flash('Could not update password. Contact admin.', 'danger')

    return render_template('reset_password.html', token=token)


def migrate_database():
    """Add missing columns to User table if they don't exist (for schema migration)"""
    from sqlalchemy import inspect, text
    
    try:
        # Get inspector to check table structure
        inspector = inspect(db.engine)
        user_columns = [col['name'] for col in inspector.get_columns('user')]
        
        # Check if security_question column exists
        if 'security_question' not in user_columns:
            print("⚠️  Adding missing column: security_question")
            db.session.execute(text('ALTER TABLE user ADD COLUMN security_question VARCHAR(200)'))
            db.session.commit()
            print("✓ Added security_question column")
        
        # Check if security_answer column exists
        if 'security_answer' not in user_columns:
            print("⚠️  Adding missing column: security_answer")
            db.session.execute(text('ALTER TABLE user ADD COLUMN security_answer VARCHAR(200)'))
            db.session.commit()
            print("✓ Added security_answer column")
            
    except Exception as e:
        print(f"Note: Database migration skipped (likely first run): {str(e)}")
        # If tables don't exist yet, that's fine - create_all will handle it
        pass


# This should always be the LAST thing in your app.py

if __name__ == '__main__':
    with app.app_context():
        db.create_all() # Create all tables first
        migrate_database()  # Then migrate any missing columns
    app.run(debug=True)