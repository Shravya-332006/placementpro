# 📧 PlacementPro Email Configuration Guide

## Quick Start (2 Minutes)

### **Step 1: Get Gmail App Password**

Since Gmail blocked "less secure apps," you need an App Password:

1. **Go to Google Account**: https://myaccount.google.com/
2. **Enable 2-Step Verification** (if not already done):
   - Click **Security** on the left
   - Find **2-Step Verification** and enable it
3. **Generate App Password**:
   - Go back to Security
   - Find **App passwords** (appears only if 2FA is enabled)
   - Select: **Mail** app and **Windows Computer**
   - Google generates a 16-character password
   - **Copy it** (example: `abcd efgh ijkl mnop`)

**Important**: Save this password safely!

---

### **Step 2: Set Environment Variables**

#### **Option A: Using PowerShell Script (Easiest)**

Run this script in PowerShell:

```powershell
# Navigate to PlacementPro directory
cd "e:\PlacementPro\PlacementPro"

# Run the setup script
.\setup_email.ps1
```

This will prompt you for:
- Your Gmail email
- Your App Password

Then automatically set all environment variables!

#### **Option B: Manual PowerShell Setup**

If you prefer to set them manually:

```powershell
# Replace with your actual credentials
$email = "your-email@gmail.com"
$password = "abcdefghijklmnop"

# Set environment variables
[Environment]::SetEnvironmentVariable("MAIL_SERVER", "smtp.gmail.com", "User")
[Environment]::SetEnvironmentVariable("MAIL_PORT", "587", "User")
[Environment]::SetEnvironmentVariable("MAIL_USERNAME", $email, "User")
[Environment]::SetEnvironmentVariable("MAIL_PASSWORD", $password, "User")
[Environment]::SetEnvironmentVariable("MAIL_USE_TLS", "True", "User")
[Environment]::SetEnvironmentVariable("MAIL_DEFAULT_SENDER", "noreply@placementpro.edu", "User")

# Verify they're set
echo "MAIL_SERVER: $env:MAIL_SERVER"
echo "MAIL_USERNAME: $env:MAIL_USERNAME"
```

#### **Option C: Batch File (CMD)**

Run this command in Command Prompt:

```cmd
cd e:\PlacementPro\PlacementPro
setup_email.bat
```

---

### **Step 3: Restart Terminal & Start Flask**

**IMPORTANT**: Environment variables only take effect in NEW terminal windows!

```powershell
# Close current PowerShell/CMD window completely
# Open a NEW PowerShell or CMD window
# Then navigate to PlacementPro and start Flask

cd "e:\PlacementPro\PlacementPro"
python app.py
```

---

## ✅ Verify Setup

After setting environment variables and restarting terminal:

```powershell
# Check if variables are set
echo $env:MAIL_SERVER
echo $env:MAIL_USERNAME
echo $env:MAIL_PASSWORD
```

Should show:
```
smtp.gmail.com
your-email@gmail.com
abcdefghijklmnop
```

---

## 🧪 Test Email Functionality

Once Flask is running and email is configured:

1. Go to: http://localhost:5000/forgot-password
2. Enter an email that exists in the database
3. Complete the security question (if set)
4. Click "Verify & Send Reset Link"
5. **Check your inbox** - You should receive the reset email!

---

## 🚨 Troubleshooting

### **Error: "Mail server not configured"**
- Verify environment variables are set in a NEW terminal window
- Run: `echo $env:MAIL_USERNAME` to check
- If empty, environment variables weren't properly saved

### **Error: "Authentication failed"**
- Check Gmail App Password is correct (16 characters)
- Make sure it's the **App Password**, not your Gmail password
- Verify 2-Step Verification is enabled

### **Email not arriving**
- Check spam/junk folder
- Check that MAIL_USERNAME is correct
- Try sending from a different browser/incognito mode

### **"Application-specific password required"**
- This means 2-Step Verification is not enabled
- Go to: https://myaccount.google.com/ → Security → Enable 2-Step Verification
- Then generate App Password again

---

## 📝 Configuration Values Reference

| Setting | Value | Example |
|---------|-------|---------|
| MAIL_SERVER | SMTP server | `smtp.gmail.com` |
| MAIL_PORT | SMTP port | `587` |
| MAIL_USERNAME | Email address | `your-email@gmail.com` |
| MAIL_PASSWORD | App password | `abcd efgh ijkl mnop` |
| MAIL_USE_TLS | TLS enabled | `True` |
| MAIL_DEFAULT_SENDER | Sender address | `noreply@placementpro.edu` |

---

## 🔐 Security Note

**IMPORTANT**: 
- ❌ Never share your App Password
- ❌ Never hardcode credentials in source code
- ✅ Use environment variables (what we're doing)
- ✅ For production, use environment secrets in deployment platform

---

## 💡 Alternative Email Providers

### **Outlook/Hotmail**
```
MAIL_SERVER=smtp-mail.outlook.com
MAIL_PORT=587
MAIL_USERNAME=your-email@outlook.com
MAIL_PASSWORD=your-app-password
```

### **Yahoo Mail**
```
MAIL_SERVER=smtp.mail.yahoo.com
MAIL_PORT=587
MAIL_USERNAME=your-email@yahoo.com
MAIL_PASSWORD=your-app-password
```

### **Custom SMTP Server**
```
MAIL_SERVER=your-mail-server.com
MAIL_PORT=587
MAIL_USERNAME=your-username
MAIL_PASSWORD=your-password
```

---

## ✨ What Works After Email Setup

✅ **Password Reset Emails** - Users receive reset links
✅ **Email Templates** - Beautiful HTML formatted emails
✅ **Admin Logging** - All reset attempts logged with IP
✅ **Security Questions** - Verified before sending reset email

---

## 📞 Quick Help

If email is not configured:
- The app will still work
- Users can create accounts and login normally
- Forgot password will show a INFO message (won't crash)
- But reset emails won't actually be sent

To fix this, just follow steps above to configure email! 📧

---

**Last Updated**: February 20, 2026
**PlacementPro Version**: 2.0+
