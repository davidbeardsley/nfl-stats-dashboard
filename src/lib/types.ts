export interface Profile {
  id: string
  salon_name: string
  owner_name: string
  created_at: string
}

export interface Service {
  id: string
  owner_id: string
  name: string
  duration_minutes: number
  price: number
  active: boolean
  created_at: string
}

export interface Customer {
  id: string
  owner_id: string
  first_name: string
  last_name: string
  phone: string | null
  email: string | null
  notes: string | null
  created_at: string
}

export interface Appointment {
  id: string
  owner_id: string
  customer_id: string
  service_id: string | null
  starts_at: string
  ends_at: string
  status: 'scheduled' | 'completed' | 'cancelled' | 'no-show'
  notes: string | null
  created_at: string
  customer?: Pick<Customer, 'first_name' | 'last_name'>
  service?: Pick<Service, 'name' | 'price'> | null
}
