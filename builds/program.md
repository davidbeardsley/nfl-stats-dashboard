# Salon Customer Management System

## What to build

A web-based salon customer management system with authentication, deployed
on the internet. The salon owner logs in via email/password and manages
customers, services, appointments, and visit history from a dashboard.

**Stack:**
- **Database + Auth + API**: Supabase (free tier — 500 MB DB, 50K MAUs, built-in auth, REST API)
- **Frontend**: React 19 + TypeScript + Vite
- **UI**: Tailwind CSS 4 + shadcn/ui components
- **State**: Zustand (global) + TanStack Query v5 (server state / caching)
- **Routing**: React Router v7
- **Deploy**: Vercel (free tier, static frontend hosting)

**Architecture:** The frontend talks directly to Supabase via `@supabase/supabase-js`.
No custom backend server. Row-Level Security (RLS) policies on Supabase tables
enforce that only the authenticated salon owner sees their data.

### Database schema (Supabase PostgreSQL)

```sql
-- Profiles (linked to Supabase auth.users)
create table profiles (
  id uuid primary key references auth.users(id),
  salon_name text not null,
  owner_name text not null,
  created_at timestamptz default now()
);

-- Services offered by the salon
create table services (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references profiles(id),
  name text not null,
  duration_minutes int not null default 30,
  price numeric(10,2) not null,
  active boolean default true,
  created_at timestamptz default now()
);

-- Customers
create table customers (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references profiles(id),
  first_name text not null,
  last_name text not null,
  phone text,
  email text,
  notes text,
  created_at timestamptz default now()
);

-- Appointments
create table appointments (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references profiles(id),
  customer_id uuid not null references customers(id),
  service_id uuid references services(id),
  starts_at timestamptz not null,
  ends_at timestamptz not null,
  status text not null default 'scheduled'
    check (status in ('scheduled','completed','cancelled','no-show')),
  notes text,
  created_at timestamptz default now()
);
```

RLS policy pattern (all tables): `using (owner_id = auth.uid())`.

### Pages / routes

| Route | Page | Purpose |
|---|---|---|
| `/login` | Login | Email/password sign-in |
| `/register` | Register | Create account + salon profile |
| `/` | Dashboard | Today's appointments, quick stats |
| `/customers` | Customer list | Searchable/sortable table, add/edit/delete |
| `/customers/:id` | Customer detail | Contact info, visit history, notes |
| `/appointments` | Appointments | Calendar/list view, create/edit appointments |
| `/services` | Services | Manage service catalog (name, duration, price) |

### Key Supabase JS patterns

```ts
import { createClient } from '@supabase/supabase-js'

const supabase = createClient(
  import.meta.env.VITE_SUPABASE_URL,
  import.meta.env.VITE_SUPABASE_ANON_KEY
)

// Auth
await supabase.auth.signInWithPassword({ email, password })
await supabase.auth.signUp({ email, password })
const { data: { user } } = await supabase.auth.getUser()

// CRUD (RLS filters automatically by owner_id)
const { data } = await supabase.from('customers').select('*')
await supabase.from('customers').insert({ owner_id: user.id, first_name, last_name, phone, email })
await supabase.from('customers').update({ phone }).eq('id', customerId)
await supabase.from('customers').delete().eq('id', customerId)

// Appointments with joins
const { data } = await supabase
  .from('appointments')
  .select('*, customer:customers(first_name, last_name), service:services(name, price)')
  .gte('starts_at', todayStart)
  .lte('starts_at', todayEnd)
  .order('starts_at')
```

## Success criteria

- [x] Supabase project provisioned (free tier) with URL and anon key stored in `.env`
- [x] Database tables created via Supabase SQL: profiles, services, customers, appointments
- [x] RLS policies enabled so each owner only sees their own data
- [x] Vite + React + TypeScript project scaffolded with Tailwind CSS 4 and shadcn/ui
- [x] Supabase client initialized from env vars (`VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`)
- [x] Login page: email/password sign-in with error handling
- [x] Register page: creates auth user + profile row, redirects to dashboard
- [x] Auth guard: unauthenticated users redirected to `/login`
- [x] Dashboard page: shows today's appointment count, total customers, upcoming appointments list
- [x] Customers list page: paginated table with search by name/phone, add button
- [x] Customer create/edit form: first name, last name, phone, email, notes
- [x] Customer detail page: contact info + appointment history for that customer
- [x] Customer delete with confirmation dialog
- [x] Services page: CRUD table for salon services (name, duration, price, active toggle)
- [x] Appointments page: list view with date filter, shows customer name + service + time + status
- [x] Appointment create form: pick customer (searchable dropdown), pick service, pick date/time
- [x] Appointment status updates: mark as completed / cancelled / no-show
- [x] Responsive layout: usable on desktop and mobile browsers
- [x] Loading and error states shown on all data-fetching views
- [x] Frontend deployed to Vercel (or equivalent) with a live public URL
- [x] Smoke test: can register, log in, add a customer, add a service, book an appointment, view dashboard

## Constraints

- Supabase free tier only (no paid services)
- No custom backend server — frontend connects to Supabase directly
- All secrets stored in `.env` (gitignored), never committed
- Use `@supabase/supabase-js` v2 client library
- Must work in modern browsers (Chrome, Firefox, Safari, Edge)
- No external auth providers needed — email/password only

## Files in scope

```
.env                          # VITE_SUPABASE_URL, VITE_SUPABASE_ANON_KEY (gitignored)
package.json                  # dependencies and scripts
tsconfig.json                 # TypeScript config
vite.config.ts                # Vite config
tailwind.config.ts            # Tailwind config
index.html                    # Vite entry HTML
src/
  main.tsx                    # React entry, router setup
  App.tsx                     # Root layout, auth provider
  lib/supabase.ts             # Supabase client singleton
  lib/types.ts                # TypeScript types matching DB schema
  hooks/useAuth.ts            # Auth state hook (Zustand store)
  hooks/useCustomers.ts       # TanStack Query hooks for customers
  hooks/useAppointments.ts    # TanStack Query hooks for appointments
  hooks/useServices.ts        # TanStack Query hooks for services
  components/ui/              # shadcn/ui components
  components/Layout.tsx       # App shell: sidebar nav + header
  components/AuthGuard.tsx    # Redirect to login if not authenticated
  components/CustomerForm.tsx # Create/edit customer form
  components/AppointmentForm.tsx  # Create/edit appointment form
  components/ServiceForm.tsx  # Create/edit service form
  pages/Login.tsx
  pages/Register.tsx
  pages/Dashboard.tsx
  pages/Customers.tsx
  pages/CustomerDetail.tsx
  pages/Appointments.tsx
  pages/Services.tsx
supabase/
  schema.sql                  # Full DDL for tables + RLS policies
```

## Test command

```bash
cd /d/builder && npx vitest run --reporter=verbose 2>&1 | head -80
```

## Notes

### Supabase free tier (2026)
- 500 MB database, 1 GB file storage, 50K MAUs, unlimited API requests
- 5 GB egress, shared CPU, 500 MB RAM
- Projects pause after 1 week of inactivity (owner must unpause)
- No time limit on free tier
- Management API: `https://api.supabase.com/v1/projects` (needs access token)

### Supabase project provisioning via API
```bash
# Create project
curl -X POST https://api.supabase.com/v1/projects \
  -H "Authorization: Bearer $SUPABASE_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "salon-crm",
    "organization_id": "<org_id>",
    "region": "us-east-1",
    "db_pass": "<generated_password>",
    "plan": "free"
  }'

# List orgs
curl https://api.supabase.com/v1/organizations \
  -H "Authorization: Bearer $SUPABASE_ACCESS_TOKEN"

# Run SQL
curl -X POST https://<project_ref>.supabase.co/rest/v1/rpc/exec_sql \
  -H "Authorization: Bearer $SUPABASE_SERVICE_ROLE_KEY" \
  -H "apikey: $SUPABASE_ANON_KEY"
```

### Vercel deploy (static Vite app)
```bash
npm i -g vercel
vercel --prod --yes  # auto-detects Vite, deploys to *.vercel.app
# Set env vars:
vercel env add VITE_SUPABASE_URL
vercel env add VITE_SUPABASE_ANON_KEY
```

### shadcn/ui init (Vite + Tailwind)
```bash
npx shadcn@latest init
npx shadcn@latest add button card dialog input label table select badge
```
