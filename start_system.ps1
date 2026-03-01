# start_system.ps1 - Complete Unified Version
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   CPECC IT TICKETING SYSTEM - FULL START  " -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

# 1. Configuration Constants
$EVO_PATH = "C:\evolution-api"
$EVO_INSTANCE = "IT-Ticket-System"
$EVO_API_KEY = "429683C4C977415CAAFCCE10F7D57E11"
$N8N_WEBHOOK_URL = "http://localhost:5678/webhook/inbound-whatsapp"

# 2. Database Check
if (-not (Test-Path "tickets.db")) {
    Write-Host "[!] Database not found. Initializing..." -ForegroundColor Yellow
    python -c "from models import init_db; init_db()"
    Write-Host "[+] Database created." -ForegroundColor Green
}

# 3. Function to start services in separate windows
function Start-Service-Window {
    param($Name, $Dir, $Command, $Color = "White")
    Write-Host "Starting $Name..." -ForegroundColor $Color
    if (-not (Test-Path $Dir)) {
        Write-Host "[-] Error: Directory $Dir not found!" -ForegroundColor Red
        return
    }
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd $Dir; Write-Host '$Name Service' -ForegroundColor $Color; $Command"
}

# 4. Start Core Services
Start-Service-Window -Name "Evolution API" -Dir $EVO_PATH -Command "npm run dev" -Color "Magenta"
Start-Service-Window -Name "n8n Server" -Dir "." -Command "npx n8n start" -Color "Yellow"
Start-Service-Window -Name "Python Backend" -Dir "." -Command "python main.py" -Color "Green"

# 5. Wait for Services to Initialize
Write-Host "`nWaiting 15 seconds for services to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 15

# 6. Configure Evolution API Webhook
Write-Host "Configuring Evolution API Webhook..." -ForegroundColor Cyan
$evolUrl = "http://localhost:8080/instance/settings/$EVO_INSTANCE"
$headers = @{"apikey"=$EVO_API_KEY}
$body = @{
    webhook = @{
        url = $N8N_WEBHOOK_URL
        events = @("messages.upsert")
        enabled = $true
    }
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri $evolUrl -Method POST -Headers $headers -ContentType "application/json" -Body $body
    Write-Host "[+] Webhook Synced Successfully." -ForegroundColor Green
} catch {
    Write-Host "[!] Webhook configuration failed. Ensure Evolution API is fully started." -ForegroundColor Red
    Write-Host "Error Detail: $($_.Exception.Message)" -ForegroundColor Gray
}

Write-Host "`n[SUCCESS] System setup complete." -ForegroundColor Green
Write-Host "Python Portal: http://localhost:8100" -ForegroundColor White