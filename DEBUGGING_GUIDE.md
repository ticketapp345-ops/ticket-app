# Assignment Flow Debugging Guide

This document describes all the debugging statements added to track the assignment flow from frontend to backend.

## 🎯 Purpose

These debugging statements will help us track exactly what's happening when you assign an employee to a ticket, from the moment you click save in the UI all the way through to the database update.

## 📍 Files Modified with Debug Logging

### 1. Backend API - `api/routes/tickets.py`

**Location**: `update_ticket()` function (Line ~236+)

**What it logs**:

#### Entry Point
```python
🔍 ASSIGNMENT DEBUG: PATCH /tickets/{ticket_id}
👤 Current User: email | Role | ID
📦 Incoming patch_data: (full object)
📋 Raw patch_data dict: (dictionary format)
🔑 Fields explicitly set: (only fields that were sent)
```

#### RBAC Check
```python
✅ RBAC PASSED: User is ADMIN
   OR
❌ RBAC BLOCKED: User role '{role}' is not ADMIN
```

#### Assignment Field Processing
```python
🔍 ASSIGNMENT FIELD CHECK:
   update_fields keys: [list of fields]
   'assigneeId' in update_fields: True/False
   
   IF assigneeId present:
   ✅ assigneeId field IS present in request
   📝 assigneeId value: {value}
   📝 assigneeId type: {type}
   🎯 Processing assignment to user: {userId}
   ✅ Converted to ObjectId: {objectId}
   ✅ Assignee found: {name} ({email})
   ✅ Added assigneeId to update_doc: {objectId}
   ✅ Added 'assigneeId' to changed_keys
   
   IF assigneeId is None:
   🔄 Unassigning ticket (assigneeId = None)
   ✅ Added assigneeId=None to update_doc
   
   IF assigneeId not in request:
   ⚠️  assigneeId field NOT present in request - skipping assignment logic
```

#### Database Update
```python
💾 DATABASE UPDATE:
   Changed keys: [list]
   Update document: {full update doc}
   Audit entry: {audit object}

🔄 Executing MongoDB update...
   ✅ MongoDB result:
      - matched_count: 1
      - modified_count: 1
      - acknowledged: True

🔍 Fetching updated ticket from database...
   ✅ Retrieved ticket assigneeId: {value}
   ✅ Retrieved ticket updatedAt: {timestamp}

📤 RESPONSE:
   Response assigneeId: {value}
```

### 2. Frontend Page - `web/src/app/tickets/[id]/page.tsx`

**Location**: `diff()` function and `handleSave()` function

**What it logs**:

#### Diff Calculation
```javascript
🔍 FRONTEND DIFF CALCULATION:
   Original data: {object}
   Current data: {object}
   
   For each field:
   Field: {fieldName}
      original: {value} (type: {type})
      current: {value} (type: {type})
      ✅ CHANGED - adding to diff
         OR
      ⏭️  SKIPPED - both null/undefined
         OR
      ⏭️  SKIPPED - values are equal
   
   Final diff object: {object}
   Diff keys: [list]
```

#### Save Process
```javascript
🚀 FRONTEND SAVE INITIATED
   Current ticket state: {ticket object}
   Current form state: {form object}
   Prepared originalData: {object}
   Prepared currentData: {object}
   Calculated diff body: {object}
   Number of changed fields: {number}
   
   IF no changes:
   ⚠️  No changes detected, skipping API call
   
   IF changes exist:
   📡 SENDING API REQUEST:
      Endpoint: PATCH /tickets/{id}
      Body: {JSON body}
   
   ON SUCCESS:
   ✅ API RESPONSE SUCCESS: {response}
   ✅ Ticket state updated
   ✅ Form state re-synced with server response: {form state}
   Specifically assigneeId: {value}
   🔄 Refreshing SLA and transitions...
   ✅ SLA and transitions refreshed
   ✅ SAVE COMPLETE
   
   ON ERROR:
   ❌ API ERROR: {error}
   Error response: {error body}
```

### 3. API Client - `web/src/lib/api.ts`

**Location**: `apiPatch()` function and `apiRequest()` function

**What it logs**:

#### PATCH Request
```javascript
🌐 API CLIENT - apiPatch:
   Path: {path}
   Body: {body object}
   JSON body: {stringified body}
   Response: {response}
```

#### HTTP Request Details
```javascript
📡 API REQUEST:
   URL: {full URL}
   Method: {HTTP method}
   Headers: {headers object}
   Body: {request body}
   Response status: {status code} {status text}
```

## 🔍 How to Use These Logs

### Testing an Assignment

1. **Start the backend server** with visible console output
2. **Open the frontend** in your browser with DevTools console open (F12)
3. **Navigate to a ticket** that you want to assign
4. **Open the assignee picker** and select an engineer
5. **Click Save**

### What to Look For

#### In Browser Console (Frontend):
1. Check if the diff calculation correctly identifies `assigneeId` as changed
2. Verify the API request is being sent with the correct body
3. Confirm the response contains the assigned user ID
4. Check if the form state is updated correctly

#### In Backend Console (API Server):
1. Verify the PATCH request is received
2. Check if RBAC passes (user is ADMIN)
3. Confirm `assigneeId` field is detected in the request
4. Verify the user lookup succeeds
5. Check MongoDB update result (matched_count and modified_count should both be 1)
6. Verify the response contains the correct assigneeId

### Common Issues to Debug

| Symptom | Where to Look | What to Check |
|---------|---------------|---------------|
| Assignment disappears on reload | Frontend logs | Is assigneeId in the diff body? |
| 403 Forbidden error | Backend RBAC logs | Is the user actually an ADMIN? |
| Assignment doesn't save | Backend MongoDB logs | Are matched_count and modified_count both 1? |
| Wrong user assigned | Backend assignment logs | Is the assignee lookup finding the right user? |
| No API call made | Frontend diff logs | Is the diff calculation detecting the change? |

## 🧹 Removing Debug Logs

Once you've identified and fixed the issue, you can search for these emoji markers to remove debug statements:

- Backend: Search for `print(f"🔍` or `print(f"✅` or `print(f"❌`
- Frontend: Search for `console.log('🔍` or `console.log('✅` or `console.log('❌`

Or keep them if they're helpful for future debugging! Just be aware they will generate a lot of console output.

## 📝 Next Steps

After adding these debugging statements:

1. **Restart your API server** to load the new backend code
2. **Refresh your frontend** to load the new client code  
3. **Perform a test assignment** and watch both consoles
4. **Share the logs** if you need help diagnosing an issue

The logs will show you exactly where in the flow something goes wrong, making it much easier to fix!

