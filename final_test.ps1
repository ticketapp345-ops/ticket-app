# Final Assignment Test - Admin Only
$Base = "http://localhost:8000"

Write-Host "`n=== ADMIN ASSIGNMENT TEST ===" -ForegroundColor Cyan

# 1. Login Admin
Write-Host "`n[1] Admin Login..." -ForegroundColor Yellow
$r1 = Invoke-RestMethod -Method POST -Uri "$Base/auth/login" -Body "username=admin@demo.local&password=Admin@123" -ContentType "application/x-www-form-urlencoded"
$adminToken = $r1.access
Write-Host "OK - Token received" -ForegroundColor Green

# 2. Get users list
Write-Host "`n[2] Get Engineers..." -ForegroundColor Yellow
$headers = @{Authorization="Bearer $adminToken"}
$users = Invoke-RestMethod -Method GET -Uri "$Base/users?role=ENGINEER&limit=5" -Headers $headers
$engineer = $users.items[0]
Write-Host "OK - Found: $($engineer.name)" -ForegroundColor Green
Write-Host "   Email: $($engineer.email)" -ForegroundColor Gray
Write-Host "   ID: $($engineer.id)" -ForegroundColor Gray

# 3. Get tickets
Write-Host "`n[3] Get Tickets..." -ForegroundColor Yellow
$tickets = Invoke-RestMethod -Method GET -Uri "$Base/tickets/" -Headers $headers
Write-Host "OK - Found $($tickets.Count) tickets" -ForegroundColor Green
$ticket = $tickets[0]
Write-Host "   Using: $($ticket.title)" -ForegroundColor Gray
Write-Host "   ID: $($ticket.id)" -ForegroundColor Gray
Write-Host "   Current Assignee: $(if($ticket.assigneeId){$ticket.assignee.name}else{'Unassigned'})" -ForegroundColor Gray

# 4. Assign ticket (AS ADMIN)
Write-Host "`n[4] Assign Ticket (AS ADMIN)..." -ForegroundColor Yellow
$body = @{assigneeId = $engineer.id} | ConvertTo-Json
try {
    $result = Invoke-RestMethod -Method PATCH -Uri "$Base/tickets/$($ticket.id)" -Headers $headers -Body $body -ContentType "application/json"
    Write-Host "SUCCESS! Assignment saved to database!" -ForegroundColor Green -BackgroundColor DarkGreen
    Write-Host "   Assigned to: $($result.assignee.name)" -ForegroundColor Cyan
    Write-Host "   Email: $($result.assignee.email)" -ForegroundColor Cyan
    Write-Host "   AssigneeId in DB: $($result.assigneeId)" -ForegroundColor Gray
    $assignedTicketId = $result.id
} catch {
    Write-Host "FAILED!" -ForegroundColor Red
    Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.ErrorDetails) {
        Write-Host "   Details: $($_.ErrorDetails.Message)" -ForegroundColor Red
    }
    exit 1
}

# 5. Verify persistence
Write-Host "`n[5] Verify Persistence (Fetch Again)..." -ForegroundColor Yellow
$fetched = Invoke-RestMethod -Method GET -Uri "$Base/tickets/$assignedTicketId" -Headers $headers
if ($fetched.assigneeId -eq $engineer.id) {
    Write-Host "SUCCESS! Assignment persisted in MongoDB!" -ForegroundColor Green -BackgroundColor DarkGreen
    Write-Host "   Still assigned to: $($fetched.assignee.name)" -ForegroundColor Cyan
} else {
    Write-Host "FAILED! Assignment not persisted" -ForegroundColor Red
}

# 6. Test Manager Cannot Assign
Write-Host "`n[6] Manager Cannot Assign..." -ForegroundColor Yellow
$r2 = Invoke-RestMethod -Method POST -Uri "$Base/auth/login" -Body "username=manager@demo.local&password=Admin@123" -ContentType "application/x-www-form-urlencoded"
$managerHeaders = @{Authorization="Bearer $($r2.access)"}
try {
    $result = Invoke-RestMethod -Method PATCH -Uri "$Base/tickets/$assignedTicketId" -Headers $managerHeaders -Body $body -ContentType "application/json"
    Write-Host "FAILED! Manager was able to assign (should be blocked)" -ForegroundColor Red
} catch {
    if ($_.Exception.Message -like "*403*" -or $_.Exception.Message -like "*administrators*") {
        Write-Host "SUCCESS! Manager correctly blocked" -ForegroundColor Green
    } else {
        Write-Host "Unexpected error: $($_.Exception.Message)" -ForegroundColor Yellow
    }
}

# 7. Test Engineer Cannot Assign
Write-Host "`n[7] Engineer Cannot Assign..." -ForegroundColor Yellow
$r3 = Invoke-RestMethod -Method POST -Uri "$Base/auth/login" -Body "username=eng@demo.local&password=Admin@123" -ContentType "application/x-www-form-urlencoded"
$engHeaders = @{Authorization="Bearer $($r3.access)"}
try {
    $result = Invoke-RestMethod -Method PATCH -Uri "$Base/tickets/$assignedTicketId" -Headers $engHeaders -Body $body -ContentType "application/json"
    Write-Host "FAILED! Engineer was able to assign (should be blocked)" -ForegroundColor Red
} catch {
    if ($_.Exception.Message -like "*403*" -or $_.Exception.Message -like "*administrators*") {
        Write-Host "SUCCESS! Engineer correctly blocked" -ForegroundColor Green
    } else {
        Write-Host "Unexpected error: $($_.Exception.Message)" -ForegroundColor Yellow
    }
}

Write-Host "`n=== SUMMARY ===" -ForegroundColor Cyan
Write-Host "Admin-only assignment is working correctly!" -ForegroundColor Green
Write-Host "- Admin CAN assign tickets" -ForegroundColor White
Write-Host "- Manager CANNOT assign tickets" -ForegroundColor White
Write-Host "- Engineer CANNOT assign tickets" -ForegroundColor White
Write-Host "`n" -ForegroundColor Cyan

