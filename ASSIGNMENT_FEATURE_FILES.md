# Complete File List - Ticket Assignment Feature

This document lists ALL files involved in the ticket assignment functionality.

---

## 📁 Backend (API) Files

### Core Assignment Logic

#### **1. `api/routes/tickets.py`** ⭐ (PRIMARY)
- **Purpose**: Main ticket routing and assignment endpoints
- **Key Functions**:
  - `create_ticket()` - Creates tickets with optional assignee
  - `update_ticket()` - PATCH endpoint for assigning/unassigning tickets
  - `list_tickets()` - Lists tickets with assignee enrichment
  - `get_ticket()` - Gets single ticket with assignee details
- **Lines**: 921 total
- **Assignment Logic**: Lines 100-116 (create), 290-335 (update/assign)

#### **2. `api/routes/users.py`**
- **Purpose**: User search and listing for assignment picker
- **Key Functions**:
  - `get_users()` - Search users by role (e.g., ENGINEER) for assignment
  - Supports filtering by role, department, search query
  - Pagination with cursor-based navigation
- **Lines**: 168 total

#### **3. `api/routes/auth.py`**
- **Purpose**: Authentication endpoints
- **Key Functions**:
  - `login()` - Returns JWT tokens for authentication
  - `refresh_token()` - Refreshes expired access tokens
  - `get_current_user_info()` - Gets current user details
- **Lines**: 103 total

### Data Models

#### **4. `api/models/ticket.py`** ⭐
- **Purpose**: Ticket data models and schemas
- **Key Classes**:
  - `TicketIn` - Input model with assigneeId field
  - `TicketDB` - Database model with assigneeId (Optional[PyObjectId])
  - `TicketOut` - Output model with enriched assignee object
  - `AssigneeOut` - Assignee details (id, name, email)
  - `TicketPatch` - Update model for PATCH operations
- **Lines**: 103 total

#### **5. `api/models/user.py`**
- **Purpose**: User data models
- **Key Classes**:
  - `UserDB` - Database user model with role, departmentId
  - `UserOut` - Output user model for API responses
  - `UserInCreate` - User creation model
- **Relevant Fields**: role, departmentId, tenantId

### Core Infrastructure

#### **6. `api/deps.py`**
- **Purpose**: Dependency injection for authentication
- **Key Functions**:
  - `get_current_user()` - Extracts and validates JWT token
  - `require_role()` - RBAC decorator for role-based access
- **Lines**: ~50 total

#### **7. `api/core/security.py`**
- **Purpose**: Security utilities
- **Key Functions**:
  - `create_access_token()` - Generates JWT tokens
  - `verify_password()` - Password verification
  - `hash_password()` - Password hashing

#### **8. `api/core/errors.py`**
- **Purpose**: Custom error definitions
- **Error Codes**: INVALID_REFERENCE, FORBIDDEN, INVALID_OBJECTID
- **Lines**: 38 total

#### **9. `api/db/mongo.py`**
- **Purpose**: MongoDB connection and database access
- **Key Functions**:
  - `get_db()` - Database dependency
  - `init_indexes()` - Creates database indexes

#### **10. `api/utils/oid.py`**
- **Purpose**: ObjectId conversion utilities
- **Key Functions**:
  - `to_object_id()` - Converts string to MongoDB ObjectId

#### **11. `api/utils/serialize.py`**
- **Purpose**: Data serialization helpers
- **Key Functions**: ObjectId to string conversion

### Testing Files

#### **12. `api/tests/test_assignment.py`** ⭐
- **Purpose**: Comprehensive assignment feature tests
- **Test Cases**:
  - Admin can assign anyone
  - Admin can reassign
  - Manager can assign within department
  - Manager cannot assign cross-department
  - Engineer can self-assign unassigned tickets
  - Engineer cannot reassign
  - Engineer cannot assign others
  - Invalid ObjectId handling
  - Unknown user handling
  - Unassign functionality
- **Lines**: 344 total

#### **13. `api/tests/test_assign_rbac.py`**
- **Purpose**: RBAC-specific assignment tests
- **Test Cases**: Mock-based RBAC rule testing
- **Lines**: 185 total

#### **14. `api/tests/test_create_ticket_rbac.py`**
- **Purpose**: Tests ticket creation with assignment
- **Lines**: ~150 total

#### **15. `api/tests/test_rbac_engineer_readonly.py`**
- **Purpose**: Tests engineer read-only restrictions
- **Lines**: ~100 total

#### **16. `api/tests/test_users_search.py`**
- **Purpose**: Tests user search functionality for assignment
- **Lines**: ~80 total

### Demo Data & Scripts

#### **17. `api/create_demo_users.py`**
- **Purpose**: Creates demo users for testing
- **Users Created**: admin@demo.local, manager@demo.local, eng@demo.local
- **Password**: Admin@123
- **Lines**: 104 total

#### **18. `api/scripts/seed_demo.py`**
- **Purpose**: Seeds demo data with assignments
- **Creates**: Projects, tickets with assigned engineers
- **Lines**: 247 total

#### **19. `api/scripts/seed_employees.py`**
- **Purpose**: Seeds employee users
- **Lines**: ~120 total

#### **20. `api/scripts/seed.py`**
- **Purpose**: Initial database seeding
- **Creates**: Tenants, departments, base data

### Configuration

#### **21. `api/main.py`**
- **Purpose**: FastAPI application entry point
- **Registers**: All routers including tickets, users, auth

#### **22. `api/core/config.py`**
- **Purpose**: Application configuration
- **Settings**: JWT secrets, database URLs, CORS settings

#### **23. `api/requirements.txt`**
- **Purpose**: Python dependencies
- **Key Packages**: fastapi, motor (MongoDB), pyjwt, bcrypt

#### **24. `api/pyproject.toml`**
- **Purpose**: Project metadata and dependencies

---

## 📁 Frontend (Web) Files

### Core Assignment Components

#### **25. `web/src/components/users/AssigneePicker.tsx`** ⭐ (PRIMARY)
- **Purpose**: Assignment picker component with search
- **Features**:
  - Debounced user search (300ms)
  - Role filtering (default: ENGINEER)
  - Keyboard navigation
  - Clear/unassign option
  - User avatars and role badges
- **Lines**: 286 total

#### **26. `web/src/app/tickets/[id]/page.tsx`** ⭐
- **Purpose**: Ticket detail page with assignment UI
- **Features**:
  - `canAssign()` - RBAC check for assignment permission
  - `canSelfAssign()` - Check for engineer self-assignment
  - `assignToMe()` - Self-assignment handler
  - Assignment form field with AssigneePicker
  - "Assign to me" button for engineers
- **Lines**: 722 total

#### **27. `web/src/components/tickets/NewTicketModal.tsx`**
- **Purpose**: Create ticket modal with optional assignment
- **Features**:
  - AssigneePicker integration
  - Initial assignment during ticket creation
- **Lines**: ~266 total

#### **28. `web/src/components/tickets/ProjectTicketsTable.tsx`**
- **Purpose**: Displays tickets list with assignee info
- **Features**:
  - Shows assignee name/email in table
  - Assignee filtering
- **Lines**: ~290 total

#### **29. `web/src/app/my-work/page.tsx`**
- **Purpose**: "My Work" view filtered by current user
- **Features**: Shows tickets assigned to logged-in user
- **Lines**: ~79 total

#### **30. `web/src/app/projects/[id]/board/page.tsx`**
- **Purpose**: Kanban board with assignment display
- **Features**: Shows assignee on ticket cards
- **Lines**: ~600+ total

### API Integration

#### **31. `web/src/lib/api.ts`** ⭐
- **Purpose**: API client library
- **Key Exports**:
  - `authApi.login()` - Login endpoint
  - `ticketsApi.update()` - Update ticket (includes assignment)
  - `ticketsApi.get()` - Get ticket details
  - `ticketsApi.list()` - List tickets
- **Lines**: 209 total

#### **32. `web/src/lib/users.ts`** ⭐
- **Purpose**: User-specific API functions
- **Key Functions**:
  - `searchUsers()` - Search users for assignment
  - `getUser()` - Get user by ID
  - `getUsersByRole()` - Filter users by role
  - `searchUsersByName()` - Search by name
- **Lines**: 71 total

#### **33. `web/src/lib/auth.ts`**
- **Purpose**: Authentication utilities
- **Key Functions**:
  - `getAccessToken()` - Get stored JWT token
  - `setTokens()` - Store authentication tokens
  - `clearTokens()` - Clear authentication

### Type Definitions

#### **34. `web/src/types/index.ts`**
- **Purpose**: TypeScript type definitions
- **Key Types**:
  - `Ticket` - Ticket type with assigneeId and assignee
  - `User` - User type with role, departmentId
  - `Assignee` - Assignee details (id, name, email)

### UI Components

#### **35. `web/src/components/ui/button.tsx`**
- **Purpose**: Reusable button component
- **Used By**: "Assign to me" button, save buttons

#### **36. `web/src/components/ui/inputs.tsx`**
- **Purpose**: Reusable input components
- **Used By**: AssigneePicker search input

### Configuration

#### **37. `web/package.json`**
- **Purpose**: Node dependencies
- **Key Packages**: react, next, typescript

#### **38. `web/tsconfig.json`**
- **Purpose**: TypeScript configuration

#### **39. `web/next.config.js`**
- **Purpose**: Next.js configuration

---

## 📁 Documentation Files

#### **40. `docs/RUNBOOK.md`** ⭐
- **Purpose**: Complete operational documentation
- **Sections**:
  - Assignment & RBAC rules (lines 780-808)
  - API endpoints documentation
  - Login credentials
  - Test scenarios
- **Lines**: 1233 total

#### **41. `api/POSTMAN_TEST_TOKENS.md`** ⭐ (NEWLY CREATED)
- **Purpose**: Postman testing guide
- **Contents**:
  - Valid JWT tokens
  - Available engineers with IDs
  - Complete Postman collection JSON
  - Test scenarios
  - RBAC rules summary

#### **42. `ASSIGNMENT_FEATURE_FILES.md`** (THIS FILE)
- **Purpose**: Complete file list for assignment feature

---

## 📁 Test & Utility Scripts

#### **43. `api/test_api_simple.ps1`** (NEWLY CREATED)
- **Purpose**: PowerShell script to test all assignment endpoints
- **Tests**:
  - Login for all 3 roles
  - Get user info
  - Search engineers
  - List tickets
  - Assign/unassign tickets
  - Self-assignment
  - RBAC violations
- **Lines**: ~150 total

#### **44. `api/test_assignment_api.ps1`** (NEWLY CREATED)
- **Purpose**: Comprehensive assignment test script
- **Lines**: ~250 total

#### **45. `scripts/e2e_assignment_flow.ps1`**
- **Purpose**: End-to-end assignment flow test
- **Lines**: 43 total

---

## 📊 File Statistics Summary

### Backend Files
- **Core Logic**: 11 files
- **Models**: 2 files
- **Tests**: 6 files
- **Scripts**: 4 files
- **Config**: 4 files
- **Total Backend**: ~27 files

### Frontend Files
- **Components**: 6 files
- **Pages**: 4 files
- **Libraries**: 3 files
- **Types**: 1 file
- **UI**: 2 files
- **Config**: 3 files
- **Total Frontend**: ~19 files

### Documentation & Scripts
- **Documentation**: 3 files
- **Test Scripts**: 3 files
- **Total Docs/Scripts**: ~6 files

### **GRAND TOTAL: ~52 Files**

---

## 🎯 Critical Files (Top 10)

Must understand these for assignment feature:

1. ⭐⭐⭐ `api/routes/tickets.py` - Main assignment logic
2. ⭐⭐⭐ `web/src/components/users/AssigneePicker.tsx` - Assignment UI
3. ⭐⭐⭐ `api/models/ticket.py` - Data models
4. ⭐⭐ `web/src/app/tickets/[id]/page.tsx` - Assignment interface
5. ⭐⭐ `api/routes/users.py` - User search
6. ⭐⭐ `web/src/lib/users.ts` - User API client
7. ⭐⭐ `api/tests/test_assignment.py` - Assignment tests
8. ⭐ `api/deps.py` - Authentication & RBAC
9. ⭐ `web/src/lib/api.ts` - API integration
10. ⭐ `docs/RUNBOOK.md` - Documentation

---

## 🔧 By Functionality

### Authentication & Authorization
- `api/routes/auth.py`
- `api/deps.py`
- `api/core/security.py`
- `web/src/lib/auth.ts`

### Assignment Logic
- `api/routes/tickets.py` (lines 100-116, 290-335)
- `api/models/ticket.py`
- `api/deps.py` (RBAC checks)

### User Search
- `api/routes/users.py`
- `web/src/lib/users.ts`
- `web/src/components/users/AssigneePicker.tsx`

### UI Components
- `web/src/components/users/AssigneePicker.tsx`
- `web/src/app/tickets/[id]/page.tsx`
- `web/src/components/tickets/NewTicketModal.tsx`

### Testing
- `api/tests/test_assignment.py`
- `api/tests/test_assign_rbac.py`
- `api/test_api_simple.ps1`

---

## 📝 Notes

- **Primary Language**: TypeScript (Frontend), Python (Backend)
- **Framework**: Next.js (Frontend), FastAPI (Backend)
- **Database**: MongoDB
- **Authentication**: JWT tokens
- **Total Lines of Code**: ~10,000+ lines across all files

---

**Last Updated**: Generated from code analysis on 2025-10-02

