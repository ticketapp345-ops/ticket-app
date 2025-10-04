# Ticket App - Mono-repo

A modern ticket management system built with FastAPI and Next.js 14.

## Project Structure

```
root/
├── api/        # FastAPI (Python 3.11), MongoDB (Motor), JWT auth
├── web/        # Next.js 14 (App Router), Tailwind CSS
├── docs/       # Documentation
└── README.md
```

## Monday – Done When
P
- [ ] API boots, `/healthz` ok
- [ ] Seed created tenant/admin/departments
- [ ] Admin login returns `{access, refresh}`
- [ ] Web login works and redirects
- [ ] Protected pages redirect when logged out

## Wednesday – Done When

### SLA & Timer Management
- [ ] Start/Pause/Resume/Close endpoints work
- [ ] Auto pause/resume on status changes
- [ ] /sla returns total/used/remaining
- [ ] Ticket page shows live SLA chip
- [ ] My Work sorts by SLA remaining

## Thursday – Done When

### UI Integration & User Experience
- [ ] Ticket page shows fields + SLA chip
- [ ] Start/Pause/Resume/Close work from UI
- [ ] Status dropdown only allows legal transitions
- [ ] My Work sorts by SLA remaining (negatives at top)
- [ ] Projects detail shows SLA glance

## Week 1 – Monday Goals

### Backend (API)
- [x] Set up FastAPI project structure
- [x] Configure MongoDB connection with Motor
- [x] Implement JWT authentication
- [x] Create basic user models with Pydantic v2
- [x] Set up strict linting and formatting (black, isort, flake8)

### Frontend (Web)
- [x] Initialize Next.js 14 with App Router
- [x] Configure Tailwind CSS
- [x] Set up TypeScript with strict configuration
- [x] Implement ESLint and Prettier
- [x] Create basic layout and routing structure

### Development Setup
- [x] Configure environment variables
- [x] Set up development scripts
- [x] Create runbook documentation

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB Atlas account

### Database Seeding

**IMPORTANT: Seed the database before starting the application**

```bash
cd api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy environment variables
cp env.example .env
# Edit .env with your MongoDB URI and JWT secrets

# Seed the database with initial data
python -m scripts.seed

# Verify database indexes are created
python scripts/check_indexes.py
```

**Default Admin Credentials:**
- **Email:** `admin@demo.local`
- **Password:** `Admin@123`
- **Role:** `ADMIN`

**What gets seeded:**
- ✅ Default tenant
- ✅ Departments: Planning, Structure, Elevation
- ✅ Admin user with full access

**Demo Features:**
- ✅ **Residential Template**: Add `?useTemplate=resident` to POST /projects to auto-create 7 phase tickets
- ✅ **Auto-generated phases**: Requirements, Concept Plan, First Draft, Structural Design, Elevation & 3D, Compliance Pack, Final QA

### Start Commands

**Backend (API)**
```bash
# From project root (ticket_app directory)
uvicorn api.main:app --reload --port 8000
```

**Frontend (Web)**
```bash
cd web
npm install
npm run dev
```

## Documentation

See [docs/RUNBOOK.md](./docs/RUNBOOK.md) for detailed setup instructions and environment variables.

## Staging Deploy (Optional)

For production deployment, see [docs/DEPLOY.md](./docs/DEPLOY.md) for complete instructions.

### Required Environment Variables

**API Backend:**
- `MONGODB_URI` - MongoDB connection string
- `JWT_SECRET` - JWT signing secret (32+ characters)
- `JWT_REFRESH_SECRET` - Refresh token secret (32+ characters)
- `DB_NAME` - Database name (default: `ticket_app`)

**Web Frontend:**
- `NEXT_PUBLIC_API_BASE_URL` - API base URL (e.g., `https://api.yourdomain.com`)

### Quick Deploy Options

- **Frontend**: Deploy to [Vercel](https://vercel.com) with auto-deploy from `main` branch
- **Backend**: Deploy to [Render](https://render.com) or [Fly.io](https://fly.io) with health checks on `/healthz`

See [docs/DEPLOY.md](./docs/DEPLOY.md) for detailed deployment instructions.

## Tech Stack

- **Backend**: FastAPI, Python 3.11, MongoDB (Motor), JWT
- **Frontend**: Next.js 14, TypeScript, Tailwind CSS
- **Database**: MongoDB Atlas
- **Authentication**: JWT tokens
- **Code Quality**: Black, isort, flake8, ESLint, Prettier
