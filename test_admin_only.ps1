# Test Admin-Only Assignment
# Verifies that only admins can assign tickets

$BaseUrl = "http://localhost:8000"

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  ADMIN-ONLY ASSIGNMENT TEST" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Test 1: Admin can assign
Write-Host "[TEST 1] Admin Can Assign Tickets" -ForegroundColor Yellow
$adminBody = @{username='admin@demo.local'; password='Admin@123'}
try {
    $adminLogin = Invoke-RestMethod -Method POST -Uri "$BaseUrl/auth/login" -Body $adminBody -ContentType 'application/x-www-form-urlencoded'
    $adminToken = $adminLogin.access
    $adminHeaders = @{Authorization="Bearer $adminToken"}
    Write-Host "✅ Admin logged in" -ForegroundColor Green
    
    # Get tickets
    $tickets = Invoke-RestMethod -Method GET -Uri "$BaseUrl/tickets?limit=10" -Headers $adminHeaders
    if ($tickets.items.Count -gt 0) {
        $testTicketId = $tickets.items[0].id
        
        # Get an engineer
        $users = Invoke-RestMethod -Method GET -Uri "$BaseUrl/users?role=ENGINEER&limit=5" -Headers $adminHeaders
        $engineerId = $users.items[0].id
        
        # Try to assign
        $assignBody = @{assigneeId = $engineerId} | ConvertTo-Json
        $result = Invoke-RestMethod -Method PATCH -Uri "$BaseUrl/tickets/$testTicketId" -Headers $adminHeaders -Body $assignBody -ContentType 'application/json'
        
        if ($result.assigneeId -eq $engineerId) {
            Write-Host "✅✅ PASS: Admin successfully assigned ticket!" -ForegroundColor Green
            Write-Host "   Assigned to: $($result.assignee.name)" -ForegroundColor Gray
        } else {
            Write-Host "❌ FAIL: Assignment didn't work" -ForegroundColor Red
        }
    } else {
        Write-Host "⚠️  No tickets found to test with" -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ FAIL: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 2: Manager cannot assign
Write-Host "`n[TEST 2] Manager Cannot Assign Tickets" -ForegroundColor Yellow
$managerBody = @{username='manager@demo.local'; password='Admin@123'}
try {
    $managerLogin = Invoke-RestMethod -Method POST -Uri "$BaseUrl/auth/login" -Body $managerBody -ContentType 'application/x-www-form-urlencoded'
    $managerToken = $managerLogin.access
    $managerHeaders = @{Authorization="Bearer $managerToken"}
    Write-Host "✅ Manager logged in" -ForegroundColor Green
    
    # Get tickets
    $tickets = Invoke-RestMethod -Method GET -Uri "$BaseUrl/tickets?limit=10" -Headers $managerHeaders
    if ($tickets.items.Count -gt 0) {
        $testTicketId = $tickets.items[0].id
        
        # Get an engineer
        $users = Invoke-RestMethod -Method GET -Uri "$BaseUrl/users?role=ENGINEER&limit=5" -Headers $managerHeaders
        $engineerId = $users.items[0].id
        
        # Try to assign (should fail)
        $assignBody = @{assigneeId = $engineerId} | ConvertTo-Json
        $result = Invoke-RestMethod -Method PATCH -Uri "$BaseUrl/tickets/$testTicketId" -Headers $managerHeaders -Body $assignBody -ContentType 'application/json'
        
        Write-Host "❌ FAIL: Manager was able to assign (should be blocked!)" -ForegroundColor Red
    }
} catch {
    $errorMsg = $_.Exception.Message
    if ($errorMsg -like "*403*" -or $errorMsg -like "*FORBIDDEN*" -or $errorMsg -like "*administrators*") {
        Write-Host "✅✅ PASS: Manager correctly blocked from assigning!" -ForegroundColor Green
        Write-Host "   Error: Only administrators can update tickets" -ForegroundColor Gray
    } else {
        Write-Host "❌ FAIL: Wrong error: $errorMsg" -ForegroundColor Red
    }
}

# Test 3: Engineer cannot assign
Write-Host "`n[TEST 3] Engineer Cannot Assign (Even Self-Assign)" -ForegroundColor Yellow
$engBody = @{username='eng@demo.local'; password='Admin@123'}
try {
    $engLogin = Invoke-RestMethod -Method POST -Uri "$BaseUrl/auth/login" -Body $engBody -ContentType 'application/x-www-form-urlencoded'
    $engToken = $engLogin.access
    $engHeaders = @{Authorization="Bearer $engToken"}
    Write-Host "✅ Engineer logged in" -ForegroundColor Green
    
    # Get engineer's own ID
    $engUser = Invoke-RestMethod -Method GET -Uri "$BaseUrl/auth/me" -Headers $engHeaders
    $engId = $engUser.id
    
    # Get tickets
    $tickets = Invoke-RestMethod -Method GET -Uri "$BaseUrl/tickets?limit=10" -Headers $engHeaders
    if ($tickets.items.Count -gt 0) {
        $testTicketId = $tickets.items[0].id
        
        # Try to self-assign (should fail)
        $assignBody = @{assigneeId = $engId} | ConvertTo-Json
        $result = Invoke-RestMethod -Method PATCH -Uri "$BaseUrl/tickets/$testTicketId" -Headers $engHeaders -Body $assignBody -ContentType 'application/json'
        
        Write-Host "❌ FAIL: Engineer was able to assign (should be blocked!)" -ForegroundColor Red
    }
} catch {
    $errorMsg = $_.Exception.Message
    if ($errorMsg -like "*403*" -or $errorMsg -like "*FORBIDDEN*" -or $errorMsg -like "*administrators*") {
        Write-Host "✅✅ PASS: Engineer correctly blocked from assigning!" -ForegroundColor Green
        Write-Host "   Error: Only administrators can update tickets" -ForegroundColor Gray
    } else {
        Write-Host "❌ FAIL: Wrong error: $errorMsg" -ForegroundColor Red
    }
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  TEST SUMMARY" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Expected Results:" -ForegroundColor White
Write-Host "  ✅ Admin CAN assign tickets" -ForegroundColor Green
Write-Host "  ✅ Manager CANNOT assign tickets" -ForegroundColor Green
Write-Host "  ✅ Engineer CANNOT assign tickets" -ForegroundColor Green
Write-Host ""
Write-Host "This ensures:" -ForegroundColor Yellow
Write-Host "  • Only admins control assignments" -ForegroundColor White
Write-Host "  • No confusion about who can assign" -ForegroundColor White
Write-Host "  • Centralized assignment management" -ForegroundColor White
Write-Host "  • Clean and simple workflow" -ForegroundColor White
Write-Host ""

