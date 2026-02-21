# PlacementPro Email Configuration Setup
# ==========================================
# 
# IMPORTANT: Before running this, get your Gmail App Password:
# 1. Go to https://myaccount.google.com/
# 2. Click Security > 2-Step Verification (enable if not done)
# 3. Find "App passwords"
# 4. Select Mail > Windows Computer  
# 5. Copy the 16-character password (remove spaces)
#
# ==========================================

Write-Host ""
Write-Host "=========================================="
Write-Host "PlacementPro - Email Configuration Setup" -ForegroundColor Cyan
Write-Host "=========================================="
Write-Host ""

# Get Gmail credentials from user
$gmailEmail = Read-Host "Enter your Gmail email (e.g., your-email@gmail.com)"
$gmailPassword = Read-Host "Enter your 16-character Gmail App Password (no spaces)"

Write-Host ""
Write-Host "Setting environment variables..." -ForegroundColor Yellow

# Set environment variables
[Environment]::SetEnvironmentVariable("MAIL_SERVER", "smtp.gmail.com", "User")
[Environment]::SetEnvironmentVariable("MAIL_PORT", "587", "User")
[Environment]::SetEnvironmentVariable("MAIL_USERNAME", $gmailEmail, "User")
[Environment]::SetEnvironmentVariable("MAIL_PASSWORD", $gmailPassword, "User")
[Environment]::SetEnvironmentVariable("MAIL_USE_TLS", "True", "User")
[Environment]::SetEnvironmentVariable("MAIL_DEFAULT_SENDER", "noreply@placementpro.edu", "User")

Write-Host ""
Write-Host "✓ Email configuration saved!" -ForegroundColor Green
Write-Host ""
Write-Host "Environment Variables Set:" -ForegroundColor Cyan
Write-Host "  MAIL_SERVER: smtp.gmail.com"
Write-Host "  MAIL_USERNAME: $gmailEmail"
Write-Host "  MAIL_PASSWORD: [SET]"
Write-Host "  MAIL_USE_TLS: True"
Write-Host ""
Write-Host "IMPORTANT: Close and reopen your PowerShell terminal for changes to take effect!" -ForegroundColor Yellow
Write-Host ""
Write-Host "Then run: python app.py" -ForegroundColor Green
Write-Host ""

Write-Host "Press any key to close..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
