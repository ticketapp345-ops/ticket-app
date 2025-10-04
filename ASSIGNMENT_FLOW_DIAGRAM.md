# 🔄 Complete Assignment Flow - Technical Diagram

## Current Flow (WITH BUGS)

```
┌─────────────────────────────────────────────────────────────────┐
│                    FRONTEND (React/Next.js)                      │
└─────────────────────────────────────────────────────────────────┘

1. User Opens Ticket Detail Page
   ↓
   📁 page.tsx: useEffect() → fetchTicket()
   ↓
   GET /tickets/{id}
   ↓
   ticket = { id: "...", assigneeId: null, ... }
   form = { assigneeId: null, ... }
   
2. User Clicks on AssigneePicker
   ↓
   📁 AssigneePicker.tsx
   ↓
   GET /users?role=ENGINEER&limit=20
   ↓
   Shows list of engineers
   
3. User Selects "Sneha Gupta"
   ↓
   onChange("68dd4567237cf126980fd475") is called
   ↓
   setForm({ ...form, assigneeId: "68dd4567237cf126980fd475" })
   ↓
   ✅ LOCAL STATE UPDATED
   form.assigneeId = "68dd4567237cf126980fd475"
   
4. User Clicks "Save" Button
   ↓
   handleSave() is called
   ↓
   📁 page.tsx (Line 203-213):
   
   body = diff(
     {
       title: "Fix bug",
       assigneeId: null,  ← FROM TICKET (original)
       ...
     },
     {
       title: "Fix bug",
       assigneeId: "68dd4567237cf126980fd475",  ← FROM FORM (current)
       ...
     }
   )
   
   ↓
   
   🐛 BUG IN diff() FUNCTION:
   
   diff() function (Line 188-196):
   for (const k of Object.keys(current)) {
     if ((original[k] ?? '') !== (current[k] ?? '')) {
       out[k] = current[k]
     }
   }
   
   When k = "assigneeId":
   - original["assigneeId"] = null
   - current["assigneeId"] = "68dd4567237cf126980fd475"
   - (null ?? '') = ""
   - ("68dd4567237cf126980fd475" ?? '') = "68dd4567237cf126980fd475"
   - "" !== "68dd4567237cf126980fd475" ✅ TRUE
   - out["assigneeId"] = "68dd4567237cf126980fd475" ✅
   
   ↓
   
   body = { assigneeId: "68dd4567237cf126980fd475" }
   ↓
   
   ticketsApi.update(ticketId, body)
   ↓
   
   PATCH /tickets/{id}
   Headers: { Authorization: "Bearer {TOKEN}" }
   Body: { "assigneeId": "68dd4567237cf126980fd475" }

┌─────────────────────────────────────────────────────────────────┐
│                      BACKEND (FastAPI)                           │
└─────────────────────────────────────────────────────────────────┘

5. Request Arrives at Backend
   ↓
   📁 tickets.py: @router.patch("/{ticket_id}")
   ↓
   async def update_ticket(ticket_id, patch_data, ...)
   ↓
   
   🐛 BUG #1: Engineer RBAC Check (Line 236-241)
   
   if is_read_only_user(current_user):  ← Returns True for ENGINEER
     raise HTTPException(403, "Engineers are read-only")
   
   ❌ REQUEST REJECTED HERE!
   ↓
   🛑 STOP - 403 FORBIDDEN RESPONSE
   ↓
   Frontend receives error
   ↓
   Assignment NOT saved to database ❌

┌─────────────────────────────────────────────────────────────────┐
│                 IF ENGINEER BLOCK REMOVED...                     │
└─────────────────────────────────────────────────────────────────┘

   Continuing from backend...
   ↓
   parse ticket_id → ticket_oid
   ↓
   ticket = db.tickets.find_one({"_id": ticket_oid})
   ↓
   update_doc = {"updatedAt": utcnow()}
   changed_keys = []
   ↓
   
   🐛 BUG #2: hasattr() Check (Line 293)
   
   if hasattr(patch_data, 'assigneeId'):  ← Always True!
     ↓
     if patch_data.assigneeId is not None:  ← Check value
       ↓
       assignee_oid = ObjectId("68dd4567237cf126980fd475")
       ↓
       assignee = db.users.find_one({"_id": assignee_oid})
       ↓
       ✅ User found
       ↓
       🐛 BUG #3: RBAC Check (Line 317-322)
       
       if current_user.role == "ENGINEER":
         raise HTTPException(403, "Engineers are read-only")
       
       ❌ REQUEST REJECTED AGAIN!
       ↓
       🛑 STOP - 403 FORBIDDEN
       ↓
       Assignment NOT saved ❌

┌─────────────────────────────────────────────────────────────────┐
│              IF ALL BUGS FIXED (SHOULD FLOW)...                  │
└─────────────────────────────────────────────────────────────────┘

   Continuing from RBAC check...
   ↓
   RBAC check passes for:
   - ADMIN: ✅ Can assign anyone
   - MANAGER: ✅ Can assign within department
   - ENGINEER: ✅ Can self-assign if unassigned
   ↓
   update_doc["assigneeId"] = assignee_oid
   changed_keys.append("assigneeId")
   ↓
   audit_entry = {
     "by": str(current_user.id),
     "at": utcnow(),
     "action": "UPDATE_FIELDS",
     "meta": {"changedKeys": ["assigneeId"]}
   }
   ↓
   result = db.tickets.update_one(
     {"_id": ticket_oid},
     {
       "$set": {
         "assigneeId": ObjectId("68dd4567237cf126980fd475"),
         "updatedAt": datetime.utcnow()
       },
       "$push": {"audit": audit_entry}
     }
   )
   ↓
   ✅ DATABASE UPDATED!
   ↓
   MongoDB Document:
   {
     "_id": ObjectId("..."),
     "assigneeId": ObjectId("68dd4567237cf126980fd475"),  ← SAVED!
     "updatedAt": "2025-10-02T10:30:00Z",
     ...
   }
   ↓
   updated_ticket = db.tickets.find_one({"_id": ticket_oid})
   ↓
   Enrich with assignee details:
   assignee = db.users.find_one({"_id": updated_ticket["assigneeId"]})
   updated_ticket["assignee"] = {
     "id": "68dd4567237cf126980fd475",
     "name": "Sneha Gupta",
     "email": "sneha.gupta@demo.local"
   }
   ↓
   return TicketOut(**updated_ticket)
   ↓
   Response 200 OK:
   {
     "id": "...",
     "assigneeId": "68dd4567237cf126980fd475",
     "assignee": {
       "id": "68dd4567237cf126980fd475",
       "name": "Sneha Gupta",
       "email": "sneha.gupta@demo.local"
     },
     ...
   }

┌─────────────────────────────────────────────────────────────────┐
│                    FRONTEND RECEIVES RESPONSE                    │
└─────────────────────────────────────────────────────────────────┘

6. Frontend Receives Success Response
   ↓
   const updated = await ticketsApi.update(ticketId, body)
   ↓
   setTicket(updated)  ← Update ticket state
   ↓
   setForm({
     ...form,
     assigneeId: updated.assigneeId  ← Sync form with server
   })
   ↓
   showToast('Ticket saved successfully!', 'success')
   ↓
   UI shows: "Assigned to Sneha Gupta"
   
7. User Reloads Page (F5)
   ↓
   fetchTicket() called again
   ↓
   GET /tickets/{id}
   ↓
   Backend reads from MongoDB:
   {
     "_id": ObjectId("..."),
     "assigneeId": ObjectId("68dd4567237cf126980fd475"),  ← PERSISTED!
     ...
   }
   ↓
   Enriched response:
   {
     "id": "...",
     "assigneeId": "68dd4567237cf126980fd475",
     "assignee": {
       "name": "Sneha Gupta",
       "email": "sneha.gupta@demo.local"
     }
   }
   ↓
   ✅ ASSIGNMENT PERSISTS AFTER RELOAD!
```

---

## Bug Timeline

```
TIME    EVENT                                     STATE
═════   ═══════════════════════════════════════   ════════════════════
00:00   User selects engineer in UI               form.assigneeId = "USER_ID"
        
00:01   User clicks Save                          Preparing PATCH request
        
00:02   diff() compares values                    🐛 BUG: May fail on null comparison
        
00:03   PATCH request sent                        Body: {"assigneeId": "USER_ID"}
        
00:04   Backend receives request                  Parsing JWT token
        
00:05   🛑 RBAC CHECK FAILS                       ❌ "Engineers are read-only"
        
00:06   403 FORBIDDEN returned                    Error response
        
00:07   Frontend shows error toast                ⚠️ "Save failed"
        
00:08   User reloads page                         GET /tickets/{id}
        
00:09   Database returns old data                 assigneeId: null
        
00:10   UI shows "Unassigned"                     ❌ Assignment lost
```

---

## Fixed Flow Timeline

```
TIME    EVENT                                     STATE
═════   ═══════════════════════════════════════   ════════════════════
00:00   User selects engineer in UI               form.assigneeId = "USER_ID"
        
00:01   User clicks Save                          Preparing PATCH request
        
00:02   diff() compares values (FIXED)            ✅ Detects change correctly
        
00:03   PATCH request sent                        Body: {"assigneeId": "USER_ID"}
        
00:04   Backend receives request                  Parsing JWT token
        
00:05   ✅ RBAC CHECK PASSES                      Engineer self-assigning
        
00:06   Validate user exists                      ✅ User found in DB
        
00:07   Check self-assignment rules               ✅ Ticket unassigned
        
00:08   MongoDB update executed                   $set: {assigneeId: ObjectId(...)}
        
00:09   Database updated                          ✅ PERSISTED!
        
00:10   200 OK with enriched data                 assignee: {name: "Sneha"}
        
00:11   Frontend updates UI                       ✅ Shows assigned user
        
00:12   User reloads page                         GET /tickets/{id}
        
00:13   Database returns updated data             assigneeId: ObjectId(...)
        
00:14   UI shows "Sneha Gupta"                    ✅ Assignment persists!
```

---

## Database State Changes

### Before Fix:
```
MongoDB tickets collection:

Before assignment attempt:
{
  "_id": ObjectId("..."),
  "assigneeId": null,  ← Unassigned
  "title": "Fix bug",
  "status": "OPEN"
}

After assignment attempt (FAILS):
{
  "_id": ObjectId("..."),
  "assigneeId": null,  ← STILL UNASSIGNED ❌
  "title": "Fix bug",
  "status": "OPEN"
}
```

### After Fix:
```
MongoDB tickets collection:

Before assignment:
{
  "_id": ObjectId("..."),
  "assigneeId": null,  ← Unassigned
  "title": "Fix bug",
  "status": "OPEN"
}

After assignment (SUCCESS):
{
  "_id": ObjectId("..."),
  "assigneeId": ObjectId("68dd4567237cf126980fd475"),  ← ASSIGNED! ✅
  "title": "Fix bug",
  "status": "OPEN",
  "updatedAt": ISODate("2025-10-02T10:30:00Z"),
  "audit": [
    {
      "by": "current_user_id",
      "at": ISODate("2025-10-02T10:30:00Z"),
      "action": "UPDATE_FIELDS",
      "meta": {"changedKeys": ["assigneeId"]}
    }
  ]
}
```

---

## Network Traffic Analysis

### Current (Broken) Flow:
```
1. PATCH /tickets/abc123
   Request: {"assigneeId": "68dd4567237cf126980fd475"}
   Response: 403 FORBIDDEN
   {
     "detail": {
       "code": "FORBIDDEN",
       "message": "Engineers are read-only"
     }
   }

2. GET /tickets/abc123 (after reload)
   Response: 200 OK
   {
     "id": "abc123",
     "assigneeId": null,  ← Assignment not saved
     "assignee": null
   }
```

### Fixed Flow:
```
1. PATCH /tickets/abc123
   Request: {"assigneeId": "68dd4567237cf126980fd475"}
   Response: 200 OK
   {
     "id": "abc123",
     "assigneeId": "68dd4567237cf126980fd475",  ← SUCCESS!
     "assignee": {
       "id": "68dd4567237cf126980fd475",
       "name": "Sneha Gupta",
       "email": "sneha.gupta@demo.local"
     }
   }

2. GET /tickets/abc123 (after reload)
   Response: 200 OK
   {
     "id": "abc123",
     "assigneeId": "68dd4567237cf126980fd475",  ← PERSISTED!
     "assignee": {
       "id": "68dd4567237cf126980fd475",
       "name": "Sneha Gupta",
       "email": "sneha.gupta@demo.local"
     }
   }
```

---

## Key Takeaways

1. **Primary Issue**: Backend RBAC blocks ALL engineer updates, including self-assignment
2. **Secondary Issue**: Frontend diff() function has edge cases with null comparisons
3. **Database Impact**: MongoDB never receives the update command due to RBAC rejection
4. **User Experience**: Assignment appears to work but disappears on reload (very confusing!)
5. **Fix Impact**: Once backend allows engineer self-assignment, everything will work correctly

**The assignment feature is 90% implemented correctly - it's just blocked by overly restrictive RBAC!**

