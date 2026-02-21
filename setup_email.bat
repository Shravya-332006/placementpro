@echo off
REM ============================================
REM PlacementPro Email Configuration Setup
REM ============================================
REM This batch file sets up email environment variables for testing
REM 
REM IMPORTANT: Before running this, get your Gmail App Password:
REM 1. Go to https://myaccount.google.com/
REM 2. Click Security > 2-Step Verification (enable if not done)
REM 3. Find "App passwords"
REM 4. Select Mail > Windows Computer
REM 5. Copy the 16-character password (remove spaces)
REM ============================================

echo.
echo ==========================================
echo PlacementPro - Email Configuration Setup
echo ==========================================
echo.

REM Get Gmail credentials from user
setlocal enabledelayedexpansion

echo Enter your Gmail configuration:
echo.

set /p GMAIL_EMAIL="Your Gmail email (e.g., your-email@gmail.com): "
set /p GMAIL_PASSWORD="Your 16-character Gmail App Password (no spaces): "

REM Set environment variables
setx MAIL_SERVER "smtp.gmail.com"
setx MAIL_PORT "587"
setx MAIL_USERNAME "%GMAIL_EMAIL%"
setx MAIL_PASSWORD "%GMAIL_PASSWORD%"
setx MAIL_USE_TLS "True"
setx MAIL_DEFAULT_SENDER "noreply@placementpro.edu"

echo.
echo ✓ Email configuration saved!
echo.
echo Environment Variables Set:
echo   MAIL_SERVER: smtp.gmail.com
echo   MAIL_USERNAME: %GMAIL_EMAIL%
echo   MAIL_PASSWORD: [SET]
echo   MAIL_USE_TLS: True
echo.
echo IMPORTANT: Close and reopen your terminal for changes to take effect!
echo.
echo Then run: python app.py
echo.
pause
