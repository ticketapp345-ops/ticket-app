# Direct API Test - No fancy output
$Base = "http://localhost:8000"

# 1. Login Admin
$r1 = Invoke-RestMethod -Method POST -Uri "$Base/auth/login" -Body "username=admin@demo.local&password=Admin@123" -ContentType "application/x-www-form-urlencoded"
$adminToken = $r1.access
Write-Host "Admin Token: $($adminToken.Substring(0,50))..."

# 2. Who am I?
$headers = @{Authorization="Bearer $adminToken"}
$me = Invoke-RestMethod -Method GET -Uri "$Base/auth/me" -Headers $headers
Write-Host "User: $($me.name) | Role: $($me.role) | ID: $($me.id)"

# 3. Get users
$users = Invoke-RestMethod -Method GET -Uri "$Base/users?role=ENGINEER&limit=5" -Headers $headers
$engId = $users.items[0].id
Write-Host "Engineer: $($users.items[0].name) | ID: $engId"

# 4. Get tickets
$tickets = Invoke-RestMethod -Method GET -Uri "$Base/tickets/" -Headers $headers
Write-Host "Tickets found: $($tickets.Count)"
if ($tickets.Count -gt 0) {
    $ticketId = $tickets[0].id
    Write-Host "Using ticket: $ticketId"
    
    # 5. Try to assign
    $body = "{`"assigneeId`": `"$engId`"}"
    Write-Host "Assignment body: $body"
    
    try {
        $result = Invoke-RestMethod -Method PATCH -Uri "$Base/tickets/$ticketId" -Headers $headers -Body $body -ContentType "application/json"
        Write-Host "SUCCESS! Assigned to: $($result.assignee.name)" -ForegroundColor Green
    } catch {
        Write-Host "FAILED: $($_.Exception.Message)" -ForegroundColor Red
        if ($_.ErrorDetails) {
            Write-Host "Details: $($_.ErrorDetails.Message)" -ForegroundColor Red
        }
    }
}

