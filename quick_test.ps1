# Quick Admin Assignment Test
$BaseUrl = "http://localhost:8000"

Write-Host "`n=== QUICK ADMIN TEST ===`n" -ForegroundColor Cyan

# 1. Login as admin
Write-Host "1. Login as admin..." -ForegroundColor Yellow
$body = @{username='admin@demo.local'; password='Admin@123'}
$login = Invoke-RestMethod -Method POST -Uri "$BaseUrl/auth/login" -Body $body -ContentType 'application/x-www-form-urlencoded'
$token = $login.access
Write-Host "   Token received: $($token.Substring(0,30))..." -ForegroundColor Gray

# 2. Check who I am
Write-Host "`n2. Check current user..." -ForegroundColor Yellow
$headers = @{Authorization="Bearer $token"}
$me = Invoke-RestMethod -Method GET -Uri "$BaseUrl/auth/me" -Headers $headers
Write-Host "   User: $($me.name)" -ForegroundColor Gray
Write-Host "   Role: $($me.role)" -ForegroundColor Gray
Write-Host "   ID: $($me.id)" -ForegroundColor Gray

# 3. Get a ticket
Write-Host "`n3. Get tickets list..." -ForegroundColor Yellow
try {
    $tickets = Invoke-RestMethod -Method GET -Uri "$BaseUrl/tickets?limit=5" -Headers $headers
    $ticket = $tickets.items[0]
    Write-Host "   Found ticket: $($ticket.id)" -ForegroundColor Gray
    Write-Host "   Title: $($ticket.title)" -ForegroundColor Gray
    Write-Host "   Current assignee: $(if($ticket.assigneeId){$ticket.assignee.name}else{'Unassigned'})" -ForegroundColor Gray
} catch {
    Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# 4. Get an engineer
Write-Host "`n4. Get engineers list..." -ForegroundColor Yellow
try {
    $users = Invoke-RestMethod -Method GET -Uri "$BaseUrl/users?role=ENGINEER&limit=5" -Headers $headers
    $engineer = $users.items[0]
    Write-Host "   Found engineer: $($engineer.name)" -ForegroundColor Gray
    Write-Host "   ID: $($engineer.id)" -ForegroundColor Gray
} catch {
    Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# 5. Try to assign
Write-Host "`n5. Assign ticket to engineer..." -ForegroundColor Yellow
$assignBody = @{assigneeId = $engineer.id} | ConvertTo-Json
Write-Host "   Body: $assignBody" -ForegroundColor Gray

try {
    $result = Invoke-RestMethod -Method PATCH -Uri "$BaseUrl/tickets/$($ticket.id)" -Headers $headers -Body $assignBody -ContentType 'application/json'
    Write-Host "   âœ… SUCCESS!" -ForegroundColor Green
    Write-Host "   Assigned to: $($result.assignee.name)" -ForegroundColor Gray
    Write-Host "   Email: $($result.assignee.email)" -ForegroundColor Gray
} catch {
    $statusCode = $_.Exception.Response.StatusCode.value__
    $errorMsg = $_.Exception.Message
    Write-Host "   âŒ FAILED!" -ForegroundColor Red
    Write-Host "   Status: $statusCode" -ForegroundColor Red
    Write-Host "   Error: $errorMsg" -ForegroundColor Red
    
    # Try to get more details
    try {
        $errorDetails = $_.ErrorDetails.Message | ConvertFrom-Json
        Write-Host "   Details: $($errorDetails | ConvertTo-Json)" -ForegroundColor Red
    } catch {}
}

Write-Host "`n========================`n" -ForegroundColor Cyan

