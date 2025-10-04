# Simple Admin Assignment Test
$BaseUrl = "http://localhost:8000"

Write-Host "`n=== TESTING ADMIN ASSIGNMENT ===`n" -ForegroundColor Cyan

# 1. Login
Write-Host "[1] Login as admin..." -ForegroundColor Yellow
$body = @{username='admin@demo.local'; password='Admin@123'}
$login = Invoke-RestMethod -Method POST -Uri "$BaseUrl/auth/login" -Body $body -ContentType 'application/x-www-form-urlencoded'
$token = $login.access
Write-Host "OK - Token received`n" -ForegroundColor Green

# 2. Get tickets
Write-Host "[2] Get tickets..." -ForegroundColor Yellow
$headers = @{Authorization="Bearer $token"}
$tickets = Invoke-RestMethod -Method GET -Uri "$BaseUrl/tickets?limit=5" -Headers $headers
$ticket = $tickets.items[0]
Write-Host "OK - Found ticket: $($ticket.id)`n" -ForegroundColor Green

# 3. Get engineer
Write-Host "[3] Get engineer..." -ForegroundColor Yellow
$users = Invoke-RestMethod -Method GET -Uri "$BaseUrl/users?role=ENGINEER&limit=5" -Headers $headers
$engineer = $users.items[0]
Write-Host "OK - Found engineer: $($engineer.name)`n" -ForegroundColor Green

# 4. Assign ticket
Write-Host "[4] Assign ticket to engineer..." -ForegroundColor Yellow
$assignBody = @{assigneeId = $engineer.id} | ConvertTo-Json

try {
    $result = Invoke-RestMethod -Method PATCH -Uri "$BaseUrl/tickets/$($ticket.id)" -Headers $headers -Body $assignBody -ContentType 'application/json'
    Write-Host "SUCCESS - Assigned to: $($result.assignee.name)" -ForegroundColor Green
    Write-Host "Assignee ID: $($result.assigneeId)" -ForegroundColor Gray
} catch {
    Write-Host "FAILED - Status Code: $($_.Exception.Response.StatusCode.value__)" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n===========================`n" -ForegroundColor Cyan

