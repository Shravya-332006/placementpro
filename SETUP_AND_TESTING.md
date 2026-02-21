# 🚀 Quick Setup & Testing Guide

## Installation & Setup

### 1. **Database Migration**
Since we added new fields to the `User` model, the database will automatically create them when Flask starts:

```bash
# The app already has db.create_all() in the main block
# Just start the app and it will create the schema
python app.py
```

> **Note:** If you have existing users without security questions, they can update their profile or use the "Forgot Password" flow without the security question (backend handles both cases).

### 2. **Environment Configuration**
Update your environment variables for email functionality:

```bash
# Windows Command Prompt
set MAIL_SERVER=smtp.gmail.com
set MAIL_PORT=587
set MAIL_USERNAME=your-email@gmail.com
set MAIL_PASSWORD=your-app-password
set MAIL_USE_TLS=True
set MAIL_DEFAULT_SENDER=noreply@placementpro.edu

# Or in .env file
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_USE_TLS=True
```

### 3. **Test Email Configuration** (Gmail Example)
1. Enable 2-Factor Authentication on your Gmail account
2. Generate an App Password: https://myaccount.google.com/apppasswords
3. Use the 16-character password in `MAIL_PASSWORD`

---

## ✅ Testing Checklist

### Test 1: **User Registration with Security Question**
```
Steps:
1. Go to /register
2. Fill in:
   - Full Name: John Doe
   - Email: john@example.com
   - Password: Test@12345
   - Role: Student
   - Security Question: "What is your mother's maiden name?"
   - Answer: smith
3. Click "Create Account"

Expected:
✓ Account created
✓ Redirected to login page
✓ Success message shown
✓ Security answer stored (in hashed form)
```

### Test 2: **Forgot Password - Successful Flow**
```
Steps:
1. Go to /login
2. Click "Forgot Password?"
3. Enter email: john@example.com
4. Answer security question: smith (case-insensitive)
5. Click "Verify & Send Reset Link"

Expected:
✓ Email sent with reset link
✓ Success message shown
✓ Reset link arrived in email within 2 minutes
✓ Admin log shows "requested" action
✓ IP address captured in logs
```

### Test 3: **Password Reset with Validation**
```
Steps:
1. Click reset link from email (within 1 hour)
2. Password page loads with requirements checklist
3. Enter password: NewPass@123
4. Watch real-time strength indicator
5. Watch requirements update as you type
6. Confirm password: NewPass@123
7. Submit button enables (all requirements met)
8. Click "Reset Password"

Expected:
✓ Real-time strength indicator shows 4/4 bars
✓ All requirements marked with ✓
✓ Submit button enabled when ready
✓ Password updated
✓ Logged as "completed" in admin panel
✓ Redirected to login with success message
✓ Can login with new password
```

### Test 4: **Wrong Security Answer**
```
Steps:
1. Go to /forgot-password
2. Enter email: john@example.com
3. Enter wrong answer: jones (incorrect)
4. Click "Verify & Send Reset Link"

Expected:
✓ Error message shown: "Invalid security answer"
✓ Admin log shows "failed" action
✓ Email NOT sent
✓ User sees neutral message on next attempt
```

### Test 5: **Email Not Found**
```
Steps:
1. Go to /forgot-password
2. Enter non-existent email: fake@example.com
3. Any answer
4. Click "Verify & Send Reset Link"

Expected:
✓ Same neutral message (prevents account enumeration)
✓ Admin log shows "failed" action with reason "Email not found"
✓ No email sent
```

### Test 6: **Token Expiry**
```
Steps:
1. Request password reset normally
2. Get the reset link from email
3. Modify the token in URL (change a character)
4. Try to access the page

Expected:
✓ Error: "The password reset link is invalid or has expired"
✓ Redirected to forgot-password page
✓ Admin log shows "failed" action
```

### Test 7: **Admin Password Reset Logs**
```
Steps:
1. Login as admin
2. Go to Admin Dashboard
3. Click "🔐 Security Logs" button
4. View password reset logs page

Expected:
✓ Statistics card shows totals:
  - Total Attempts
  - Completed
  - Pending
  - Failed
  - Today's count
✓ Detailed logs table with:
  - Date/Time of each attempt
  - Email addresses
  - Action (Requested/Completed/Failed)
  - Status indicators
  - IP addresses
  - Optional failure details expandable
✓ Pagination works (20 logs per page)
```

### Test 8: **Password Strength Requirements**
```
Go to /forgot-password → /reset-password → Try each:

Requirement Tests:
1. Type "abc" 
   → Shows "Weak" (1/4 bars)
   → Submit button DISABLED
   → Missing: length, uppercase, number, special

2. Type "Abc123"
   → Shows "Good" (3/4 bars)
   → Submit button DISABLED
   → Missing: special character

3. Type "Abc123!"
   → Shows "Very Strong" (5/5 bars)
   → Submit button ENABLED
   → All requirements met ✓
   → Can submit

4. Type "Abc123!" in first field
   → Type "Different" in confirm field
   → Shows "✗ Passwords do not match"
   → Submit button DISABLED

5. Type same password in both
   → Shows "✓ Passwords match"
   → Submit button ENABLED
```

### Test 9: **Mobile Responsiveness**
```
Steps:
1. Open /register on mobile
2. Open /forgot-password on mobile
3. Open /reset-password/<token> on mobile
4. Admin logs page on mobile

Expected:
✓ All forms stack properly
✓ Buttons are clickable (not too small)
✓ Tables scroll horizontally if needed
✓ Security badges responsive
✓ All text readable
```

### Test 10: **Email Template Quality**
```
Steps:
1. Request password reset (for users with email setup)
2. Open received email in different clients:
   - Gmail
   - Outlook
   - Apple Mail
   - Mobile email app

Expected:
✓ Gradient header displays correctly
✓ Reset button is clickable
✓ Link copy-paste fallback visible
✓ Security warnings displayed
✓ PlacementPro branding visible
✓ Footer information clear
✓ No broken images or styles
✓ Responsive on mobile
```

---

## 🔍 Debug Tips

### **Check Database**
```python
# Open Python console in your project
from app import app, db
from models import User, PasswordResetLog

with app.app_context():
    # Check users with security questions
    users = User.query.all()
    for user in users:
        print(f"{user.email}: {user.security_question}")
    
    # Check all reset logs
    logs = PasswordResetLog.query.all()
    for log in logs:
        print(f"{log.created_at} - {log.email} - {log.action}")
```

### **Test Email Configuration**
```python
# In app.py shell
from app import app, send_email, generate_password_reset_email

with app.app_context():
    try:
        html_email = generate_password_reset_email(
            "Test User",
            "http://localhost:5000/reset-password/test-token",
            expiry_hours=1
        )
        send_email(
            "your-email@example.com",
            "Test Subject",
            "Plain text body",
            html_email
        )
        print("Email sent successfully!")
    except Exception as e:
        print(f"Error: {e}")
```

### **View Admin Logs**
```
1. Login as admin (admin role)
2. Navigate to /admin/password-reset-logs
3. Check browser console for JS errors
4. Verify pagination loads correctly
5. Click expandable details to see failure reasons
```

---

## 🎯 Files Modified/Created

### **Core Files**
- ✏️ `models.py` - Added User.security_question, User.security_answer, PasswordResetLog
- ✏️ `app.py` - Added routes, email functions, logging, security helpers
- ✏️ `config.py` - Already has mail configuration (no changes needed)

### **Templates Updated**
- ✏️ `templates/register.html` - Added security question section
- ✏️ `templates/forgot_password.html` - Enhanced UI with security verification
- ✏️ `templates/reset_password.html` - Added strength validator, requirements checklist
- ✏️ `templates/admin/dashboard.html` - Added security logs button
- ✨ `templates/admin/password_reset_logs.html` - NEW admin dashboard

### **Styling**
- ✏️ `static/css/style.css` - Added new classes for password strength, animations, tables

### **Documentation**
- ✨ `PASSWORD_RESET_SYSTEM.md` - Complete system documentation

---

## 🐛 Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Email not sending | SMTP not configured | Set environment variables and test with test script |
| "Invalid security answer" for correct answer | Case sensitivity | Note: answers are case-insensitive, check hashing |
| Token immediately expired | Clock skew or wrong secret | Ensure SECRET_KEY is consistent, check system time |
| Reset link shows 404 | Route not registered | Verify `/reset-password/<token>` route exists in app.py |
| Admin logs blank | No logs created | Perform several resets, check browser F12 logs |
| Password strength not updating | JS not loading | Check CSS/JS file paths, clear browser cache |
| Security question not showing | Email blur event | Tab out of email field to trigger security section |

---

## 📊 Success Metrics

After setup, verify:

- [ ] ✅ Registering with security question works
- [ ] ✅ Forgot password accepts email + security answer
- [ ] ✅ Email with reset link arrives
- [ ] ✅ Reset password page shows strength indicator
- [ ] ✅ Submit button enables when requirements met
- [ ] ✅ Password updates successfully
- [ ] ✅ Admin can view reset logs
- [ ] ✅ Logs show correct IP addresses
- [ ] ✅ Mobile pages are responsive
- [ ] ✅ Wrong answers show error message
- [ ] ✅ Email templates are HTML formatted

---

## 🎓 Learning Resources

- **Security**: See PASSWORD_RESET_SYSTEM.md for security architecture
- **Code**: Check app.py for implementation details
- **Templates**: Review HTML for UI/UX patterns
- **Styling**: Check style.css for glassmorphism examples

---

**Ready to test? Start with Test 1, then move through the checklist!** 🚀

Last Updated: February 20, 2026
