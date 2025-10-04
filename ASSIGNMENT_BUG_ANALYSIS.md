# 🐛 Assignment Not Saving - Technical Root Cause Analysis

## Problem Statement
When assigning a user to a ticket in the frontend, the assignment appears to work but **disappears on page reload**. The assigneeId is not being persisted to the MongoDB database.

---

## 🔍 Complete Technical Flow Analysis

### **Step 1: User Changes Assignment in UI**
📁 `web/src/app/tickets/[id]/page.tsx` (Line 517)

```typescript
<AssigneePicker
  value={form.assigneeId || null}
  onChange={(id) => setForm({ ...form, assigneeId: id })}  // ✅ Updates local state
  ...
/>
```

**State**: `form.assigneeId` is updated in React state ✅

---

### **Step 2: User Clicks "Save" Button**
📁 `web/src/app/tickets/[id]/page.tsx` (Line 198-218)

```typescript
const handleSave = async () => {
  const body = diff({
    title: ticket.title ?? '',
    description: ticket.description ?? '',
    priority: ticket.priority ?? 'MED',
    dueDate: ticket.dueDate || '',
    assigneeId: ticket.assigneeId,        // 🔴 PROBLEM HERE!
    departmentId: ticket.departmentId ?? '',
    slaHours: ticket.slaHours ?? 0
  }, {
    ...form                                // form.assigneeId has new value
  })
}
```

**The `diff()` function** (Line 188-196):
```typescript
const diff = (original: any, current: any) => {
  const out: any = {}
  for (const k of Object.keys(current)) {
    if ((original[k] ?? '') !== (current[k] ?? '')) {  // 🔴 COMPARISON BUG
      out[k] = current[k]
    }
  }
  return out
}
```

---

## 🚨 **ROOT CAUSE #1: The `diff()` Function Logic Bug**

### The Problem:
The comparison `(original[k] ?? '') !== (current[k] ?? '')` has a critical flaw:

**When assigneeId is `null` (unassigned):**
- `original[k]` = `null`
- `current[k]` = `"68dd4567237cf126980fd475"` (new engineer ID)
- `(null ?? '')` = `""` (empty string)
- `("68dd4567237cf126980fd475" ?? '')` = `"68dd4567237cf126980fd475"`
- Comparison: `"" !== "68dd4567237cf126980fd475"` ✅ **PASSES** - assigneeId is included

**When assigneeId changes from one user to another:**
- `original[k]` = `"68dbe76e533d3126a20623ba"` (old engineer ID)
- `current[k]` = `"68dd4567237cf126980fd475"` (new engineer ID)
- Comparison: `"68dbe76e533d3126a20623ba" !== "68dd4567237cf126980fd475"` ✅ **PASSES** - assigneeId is included

**BUT when assigneeId is already set and UI shows same value:**
- `original[k]` = `null` or `undefined` (from ticket state)
- `current[k]` = `null` (from form state)
- `(null ?? '')` = `""`
- `(null ?? '')` = `""`
- Comparison: `"" !== ""` ❌ **FAILS** - assigneeId is NOT included in body!

**OR if ticket has no assigneeId:**
- `original[k]` = `undefined`
- `current[k]` = `null`
- `(undefined ?? '')` = `""`
- `(null ?? '')` = `""`
- Comparison: `"" !== ""` ❌ **FAILS**

---

## 🚨 **ROOT CAUSE #2: Backend RBAC Blocking Engineers**

📁 `api/routes/tickets.py` (Line 236-241)

```python
@router.patch("/{ticket_id}")
async def update_ticket(...):
    # RBAC: Engineers are read-only
    if is_read_only_user(current_user):  # 🔴 BLOCKS ALL ENGINEERS
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Engineers are read-only"}
        )
```

**This blocks engineers from:**
- Self-assigning tickets ❌
- Any ticket updates ❌

But according to your RBAC rules in `docs/RUNBOOK.md`:
> **ENGINEER**: Can self-assign only if ticket is currently unassigned

**The backend doesn't implement self-assignment logic!** It just blocks all engineers.

---

## 🚨 **ROOT CAUSE #3: Assignment Logic Uses `hasattr()` Check**

📁 `api/routes/tickets.py` (Line 293-334)

```python
if hasattr(patch_data, 'assigneeId'):  # 🔴 WRONG CHECK
    if patch_data.assigneeId is not None:
        # Assignment logic...
```

**The Problem:**
The `hasattr()` check returns `True` even if `assigneeId` is not in the request body because Pydantic models define `assigneeId` as a field with `None` default.

**This means:**
- Even when frontend doesn't send `assigneeId`, backend sees it as present
- The check should use `patch_data.model_fields_set` (Pydantic v2) or check if field was explicitly set

---

## 🚨 **ROOT CAUSE #4: Model Field Detection Issue**

📁 `api/models/ticket.py` (Line 91-94)

```python
class TicketPatch(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[Literal["LOW", "MED", "HIGH", "CRITICAL"]] = None
    dueDate: Optional[str] = Field(default=None, description="YYYY-MM-DD")
    assigneeId: Optional[str] = None  # 🔴 Has default value
    departmentId: Optional[str] = None
    slaHours: Optional[int] = Field(default=None, ge=0)
```

With Pydantic, when a field has a default value (`None`), it's always present in the model instance, even if not provided in the request.

---

## 📊 Flow Diagram

```
User selects assignee in UI
         ↓
form.assigneeId = "USER_ID" (React state) ✅
         ↓
User clicks Save button
         ↓
diff() compares ticket.assigneeId vs form.assigneeId
         ↓
    [BUG HERE] ⚠️
         ↓
If both are null/undefined → "" === "" → NO CHANGE DETECTED ❌
         ↓
body = {} (empty object)
         ↓
API call not made OR empty body sent
         ↓
Database NOT updated ❌
         ↓
Page reload → Shows old data (no assignee)
```

---

## 🔧 **FIXES REQUIRED**

### **Fix #1: Update Frontend `diff()` Function** ⭐⭐⭐ CRITICAL

📁 `web/src/app/tickets/[id]/page.tsx` (Line 188-196)

**REPLACE:**
```typescript
const diff = (original: any, current: any) => {
  const out: any = {}
  for (const k of Object.keys(current)) {
    if ((original[k] ?? '') !== (current[k] ?? '')) {
      out[k] = current[k]
    }
  }
  return out
}
```

**WITH:**
```typescript
const diff = (original: any, current: any) => {
  const out: any = {}
  for (const k of Object.keys(current)) {
    // Special handling for null/undefined values
    const originalVal = original[k]
    const currentVal = current[k]
    
    // If both are null/undefined, skip
    if ((originalVal === null || originalVal === undefined) && 
        (currentVal === null || currentVal === undefined)) {
      continue
    }
    
    // If values are different, include in changes
    if (originalVal !== currentVal) {
      out[k] = currentVal
    }
  }
  return out
}
```

---

### **Fix #2: Implement Self-Assignment for Engineers** ⭐⭐⭐ CRITICAL

📁 `api/routes/tickets.py` (Line 305-322)

**REPLACE:**
```python
# RBAC: Check if current user can assign this ticket
if current_user.role == "ADMIN":
    # Admin can assign any ticket to any user
    pass
elif current_user.role == "MANAGER":
    # Manager can only assign tickets within their department
    if str(ticket.get("departmentId")) != str(current_user.departmentId):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Managers can assign only within their department"}
        )
else:  # ENGINEER
    # Engineers are read-only - cannot assign anyone
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail={"code": "FORBIDDEN", "message": "Engineers are read-only"}
    )
```

**WITH:**
```python
# RBAC: Check if current user can assign this ticket
if current_user.role == "ADMIN":
    # Admin can assign any ticket to any user
    pass
elif current_user.role == "MANAGER":
    # Manager can only assign tickets within their department
    if str(ticket.get("departmentId")) != str(current_user.departmentId):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Managers can assign only within their department"}
        )
elif current_user.role == "ENGINEER":
    # Engineers can only self-assign unassigned tickets
    if str(assignee_oid) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Engineers can only self-assign"}
        )
    if ticket.get("assigneeId") is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Engineers can only assign to unassigned tickets"}
        )
```

---

### **Fix #3: Allow Engineers to Update Assignments Only** ⭐⭐ IMPORTANT

📁 `api/routes/tickets.py` (Line 236-241)

**REPLACE:**
```python
# RBAC: Engineers are read-only
if is_read_only_user(current_user):
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail={"code": "FORBIDDEN", "message": "Engineers are read-only"}
    )
```

**WITH:**
```python
# RBAC: Engineers can only update assigneeId (self-assign)
if is_read_only_user(current_user):
    # Check if trying to update fields other than assigneeId
    update_fields = patch_data.model_dump(exclude_unset=True)
    if len(update_fields) > 1 or (len(update_fields) == 1 and 'assigneeId' not in update_fields):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Engineers can only self-assign tickets"}
        )
```

---

### **Fix #4: Use Pydantic's Field Set Check** ⭐ RECOMMENDED

📁 `api/routes/tickets.py` (Line 293)

**REPLACE:**
```python
if hasattr(patch_data, 'assigneeId'):
```

**WITH:**
```python
if 'assigneeId' in patch_data.model_dump(exclude_unset=True):
```

This ensures we only process assigneeId if it was explicitly provided in the request.

---

## 🧪 Testing the Fix

After applying fixes, test these scenarios:

### Test 1: Admin assigns unassigned ticket
```bash
PATCH /tickets/{id}
Authorization: Bearer {ADMIN_TOKEN}
Body: {"assigneeId": "ENGINEER_ID"}
Expected: ✅ 200 OK, ticket assigned
```

### Test 2: Engineer self-assigns unassigned ticket
```bash
PATCH /tickets/{id}
Authorization: Bearer {ENGINEER_TOKEN}
Body: {"assigneeId": "ENGINEER_OWN_ID"}
Expected: ✅ 200 OK, ticket self-assigned
```

### Test 3: Engineer tries to assign to someone else
```bash
PATCH /tickets/{id}
Authorization: Bearer {ENGINEER_TOKEN}
Body: {"assigneeId": "DIFFERENT_ENGINEER_ID"}
Expected: ❌ 403 FORBIDDEN
```

### Test 4: Engineer tries to reassign already assigned ticket
```bash
PATCH /tickets/{id}  # Already assigned to Engineer A
Authorization: Bearer {ENGINEER_B_TOKEN}
Body: {"assigneeId": "ENGINEER_B_ID"}
Expected: ❌ 403 FORBIDDEN
```

### Test 5: Reload page after assignment
```bash
1. Assign ticket
2. Reload page (F5)
3. Check if assignee is still there
Expected: ✅ Assignee persists
```

---

## 📝 Summary

**Primary Issue**: Frontend `diff()` function treats `null` and `undefined` as empty strings, causing false equality when comparing assigneeId values.

**Secondary Issue**: Backend RBAC blocks all engineers from updates, preventing self-assignment.

**Tertiary Issue**: Backend uses `hasattr()` instead of checking if field was explicitly set in request.

**Fix Priority:**
1. 🔴 **CRITICAL**: Fix frontend `diff()` function (Fix #1)
2. 🔴 **CRITICAL**: Implement engineer self-assignment (Fix #2)
3. 🟡 **IMPORTANT**: Allow engineers to update assigneeId only (Fix #3)
4. 🟢 **RECOMMENDED**: Use proper Pydantic field detection (Fix #4)

---

**Once these fixes are applied, assignments will persist correctly in the database!** 🎉

