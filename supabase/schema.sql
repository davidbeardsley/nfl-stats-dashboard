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

-- RLS Policies
alter table profiles enable row level security;
alter table services enable row level security;
alter table customers enable row level security;
alter table appointments enable row level security;

create policy "Users can view own profile"
  on profiles for select using (id = auth.uid());

create policy "Users can update own profile"
  on profiles for update using (id = auth.uid());

create policy "Users can insert own profile"
  on profiles for insert with check (id = auth.uid());

create policy "Owners see own services"
  on services for select using (owner_id = auth.uid());

create policy "Owners insert own services"
  on services for insert with check (owner_id = auth.uid());

create policy "Owners update own services"
  on services for update using (owner_id = auth.uid());

create policy "Owners delete own services"
  on services for delete using (owner_id = auth.uid());

create policy "Owners see own customers"
  on customers for select using (owner_id = auth.uid());

create policy "Owners insert own customers"
  on customers for insert with check (owner_id = auth.uid());

create policy "Owners update own customers"
  on customers for update using (owner_id = auth.uid());

create policy "Owners delete own customers"
  on customers for delete using (owner_id = auth.uid());

create policy "Owners see own appointments"
  on appointments for select using (owner_id = auth.uid());

create policy "Owners insert own appointments"
  on appointments for insert with check (owner_id = auth.uid());

create policy "Owners update own appointments"
  on appointments for update using (owner_id = auth.uid());

create policy "Owners delete own appointments"
  on appointments for delete using (owner_id = auth.uid());
