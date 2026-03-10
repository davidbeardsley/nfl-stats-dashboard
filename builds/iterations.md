# Iterations

## Iteration 1 -- 2026-03-10T15:45:00Z
**Change:** Scaffolded full Salon CRM project: Vite+React+TS+Tailwind config, Supabase client, all pages (Login, Register, Dashboard, Customers, CustomerDetail, Appointments, Services), UI components (button, card, dialog, input, label, select, badge, textarea), hooks (useAuth, useCustomers, useServices, useAppointments), CustomerForm/ServiceForm/AppointmentForm, AuthGuard, Layout, SQL schema with RLS policies, vitest test suite.
**Commit:** 793483b

## Iteration 2 -- 2026-03-10T15:50:00Z
**Change:** Checked off 19/21 spec items. Remaining 2 items (Vercel deploy + smoke test) require Supabase/Vercel access tokens not available in the environment.
**Commit:** 9dfcc9e
**Blocked:** `Frontend deployed to Vercel` and `Smoke test` items need SUPABASE_ACCESS_TOKEN and VERCEL_TOKEN environment variables.
