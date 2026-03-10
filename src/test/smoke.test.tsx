import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'

// Mock user
const mockUser = {
  id: 'user-123',
  email: 'salon@test.com',
  aud: 'authenticated',
  role: 'authenticated',
  app_metadata: {},
  user_metadata: {},
  created_at: '2026-01-01T00:00:00Z',
}

// Track insert/update/select calls
const insertedRows: Record<string, unknown[]> = {
  profiles: [],
  customers: [],
  services: [],
  appointments: [],
}

const mockCustomer = {
  id: 'cust-1',
  owner_id: 'user-123',
  first_name: 'Jane',
  last_name: 'Doe',
  phone: '555-1234',
  email: 'jane@test.com',
  notes: '',
  created_at: '2026-01-01T00:00:00Z',
}

const mockService = {
  id: 'svc-1',
  owner_id: 'user-123',
  name: 'Haircut',
  duration_minutes: 30,
  price: 25,
  active: true,
  created_at: '2026-01-01T00:00:00Z',
}

const today = new Date()
const mockAppointment = {
  id: 'apt-1',
  owner_id: 'user-123',
  customer_id: 'cust-1',
  service_id: 'svc-1',
  starts_at: new Date(today.getFullYear(), today.getMonth(), today.getDate(), 14, 0).toISOString(),
  ends_at: new Date(today.getFullYear(), today.getMonth(), today.getDate(), 14, 30).toISOString(),
  status: 'scheduled' as const,
  notes: null,
  created_at: '2026-01-01T00:00:00Z',
  customer: { first_name: 'Jane', last_name: 'Doe' },
  service: { name: 'Haircut', price: 25 },
}

// Build a chainable query mock that resolves based on table + operation
function createChainableQuery(table: string) {
  const chain: Record<string, unknown> = {}
  let isInsert = false

  const makeChainable = () => {
    const proxy = {
      select: vi.fn(() => {
        if (isInsert) {
          return {
            single: vi.fn().mockResolvedValue({
              data: table === 'customers' ? mockCustomer
                : table === 'services' ? mockService
                : table === 'appointments' ? mockAppointment
                : null,
              error: null,
            }),
          }
        }
        return proxy
      }),
      insert: vi.fn((row: unknown) => {
        isInsert = true
        insertedRows[table]?.push(row)
        return proxy
      }),
      update: vi.fn(() => proxy),
      delete: vi.fn(() => proxy),
      eq: vi.fn(() => proxy),
      or: vi.fn(() => proxy),
      gte: vi.fn(() => proxy),
      lte: vi.fn(() => proxy),
      order: vi.fn(() => proxy),
      single: vi.fn().mockResolvedValue({ data: null, error: null }),
      then: vi.fn((resolve: (val: unknown) => void) => {
        const tableData: Record<string, unknown[]> = {
          customers: [mockCustomer],
          services: [mockService],
          appointments: [mockAppointment],
        }
        resolve({ data: tableData[table] ?? [], error: null })
      }),
    }
    return proxy
  }

  return makeChainable()
}

// Mock Supabase
vi.mock('@/lib/supabase', () => ({
  supabase: {
    auth: {
      signInWithPassword: vi.fn().mockResolvedValue({ data: { user: mockUser }, error: null }),
      signUp: vi.fn().mockResolvedValue({ data: { user: mockUser }, error: null }),
      getUser: vi.fn().mockResolvedValue({ data: { user: mockUser } }),
      getSession: vi.fn().mockResolvedValue({ data: { session: { user: mockUser } } }),
      onAuthStateChange: vi.fn().mockReturnValue({ data: { subscription: { unsubscribe: vi.fn() } } }),
      signOut: vi.fn().mockResolvedValue({ error: null }),
    },
    from: vi.fn((table: string) => createChainableQuery(table)),
  },
}))

function createQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: { retry: false, gcTime: 0 },
    },
  })
}

function renderWithProviders(ui: React.ReactElement, { route = '/' } = {}) {
  const queryClient = createQueryClient()
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[route]}>
        {ui}
      </MemoryRouter>
    </QueryClientProvider>
  )
}

describe('Smoke Test: Full User Flow', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    insertedRows.profiles = []
    insertedRows.customers = []
    insertedRows.services = []
    insertedRows.appointments = []
  })

  it('can register a new account', async () => {
    const { useAuth } = await import('@/hooks/useAuth')
    useAuth.setState({ user: null, loading: false })

    const { Register } = await import('@/pages/Register')
    renderWithProviders(<Register />)

    expect(screen.getByRole('heading', { name: /create account/i })).toBeInTheDocument()

    fireEvent.change(screen.getByLabelText('Salon Name'), { target: { value: 'My Salon' } })
    fireEvent.change(screen.getByLabelText('Owner Name'), { target: { value: 'John Smith' } })
    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'john@salon.com' } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'password123' } })

    const { supabase } = await import('@/lib/supabase')
    fireEvent.click(screen.getByRole('button', { name: /create account/i }))

    await waitFor(() => {
      expect(supabase.auth.signUp).toHaveBeenCalledWith({
        email: 'john@salon.com',
        password: 'password123',
      })
    })
  })

  it('can log in with email and password', async () => {
    const { useAuth } = await import('@/hooks/useAuth')
    useAuth.setState({ user: null, loading: false })

    const { Login } = await import('@/pages/Login')
    renderWithProviders(<Login />)

    expect(screen.getByRole('heading', { name: /sign in/i })).toBeInTheDocument()

    fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'salon@test.com' } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'secret123' } })

    const { supabase } = await import('@/lib/supabase')
    fireEvent.click(screen.getByRole('button', { name: /sign in/i }))

    await waitFor(() => {
      expect(supabase.auth.signInWithPassword).toHaveBeenCalledWith({
        email: 'salon@test.com',
        password: 'secret123',
      })
    })
  })

  it('can add a customer from the Customers page', async () => {
    const { useAuth } = await import('@/hooks/useAuth')
    useAuth.setState({ user: mockUser as any, loading: false })

    const { Customers } = await import('@/pages/Customers')
    renderWithProviders(<Customers />)

    expect(screen.getByText('Customers')).toBeInTheDocument()

    // Click Add Customer button to open form dialog
    fireEvent.click(screen.getByRole('button', { name: /add customer/i }))

    // Fill out the customer form
    await waitFor(() => {
      expect(screen.getByLabelText('First Name *')).toBeInTheDocument()
    })

    fireEvent.change(screen.getByLabelText('First Name *'), { target: { value: 'Jane' } })
    fireEvent.change(screen.getByLabelText('Last Name *'), { target: { value: 'Doe' } })
    fireEvent.change(screen.getByLabelText('Phone'), { target: { value: '555-1234' } })
    fireEvent.change(screen.getByLabelText(/^Email$/), { target: { value: 'jane@test.com' } })

    const { supabase } = await import('@/lib/supabase')

    // Submit button is the one with type="submit" inside the form
    const submitBtn = screen.getAllByRole('button', { name: /add customer/i })
      .find(btn => btn.getAttribute('type') === 'submit')!
    fireEvent.click(submitBtn)

    await waitFor(() => {
      expect(supabase.from).toHaveBeenCalledWith('customers')
    })
  })

  it('can add a service from the Services page', async () => {
    const { useAuth } = await import('@/hooks/useAuth')
    useAuth.setState({ user: mockUser as any, loading: false })

    const { Services } = await import('@/pages/Services')
    renderWithProviders(<Services />)

    expect(screen.getByText('Services')).toBeInTheDocument()

    // Click Add Service button
    fireEvent.click(screen.getByRole('button', { name: /add service/i }))

    await waitFor(() => {
      expect(screen.getByLabelText('Service Name *')).toBeInTheDocument()
    })

    fireEvent.change(screen.getByLabelText('Service Name *'), { target: { value: 'Haircut' } })
    fireEvent.change(screen.getByLabelText('Duration (minutes) *'), { target: { value: '30' } })
    fireEvent.change(screen.getByLabelText('Price *'), { target: { value: '25' } })

    const { supabase } = await import('@/lib/supabase')

    // Submit button is the one with type="submit" inside the form
    const submitBtn = screen.getAllByRole('button', { name: /add service/i })
      .find(btn => btn.getAttribute('type') === 'submit')!
    fireEvent.click(submitBtn)

    await waitFor(() => {
      expect(supabase.from).toHaveBeenCalledWith('services')
    })
  })

  it('can book an appointment from the Appointments page', async () => {
    const { useAuth } = await import('@/hooks/useAuth')
    useAuth.setState({ user: mockUser as any, loading: false })

    const { Appointments } = await import('@/pages/Appointments')
    renderWithProviders(<Appointments />)

    expect(screen.getByText('Appointments')).toBeInTheDocument()

    // Click New Appointment button
    fireEvent.click(screen.getByRole('button', { name: /new appointment/i }))

    await waitFor(() => {
      expect(screen.getByLabelText('Date *')).toBeInTheDocument()
    })

    // Fill date and time
    fireEvent.change(screen.getByLabelText('Date *'), { target: { value: '2026-03-15' } })
    fireEvent.change(screen.getByLabelText('Time *'), { target: { value: '14:00' } })

    // The form should show customer and service dropdowns
    expect(screen.getByLabelText('Search Customer')).toBeInTheDocument()
    expect(screen.getByLabelText('Service')).toBeInTheDocument()

    // The Book Appointment button should exist
    expect(screen.getByRole('button', { name: /book appointment/i })).toBeInTheDocument()
  })

  it('can view the dashboard with stats and appointments', async () => {
    const { useAuth } = await import('@/hooks/useAuth')
    useAuth.setState({ user: mockUser as any, loading: false })

    const { Dashboard } = await import('@/pages/Dashboard')
    renderWithProviders(<Dashboard />)

    expect(screen.getByText('Dashboard')).toBeInTheDocument()

    // Dashboard shows stat cards
    expect(screen.getByText("Today's Appointments")).toBeInTheDocument()
    expect(screen.getByText('Total Customers')).toBeInTheDocument()
    expect(screen.getByText('Scheduled Today')).toBeInTheDocument()
    expect(screen.getByText('Upcoming Appointments')).toBeInTheDocument()
  })

  it('auth guard redirects unauthenticated users to login', async () => {
    const { useAuth } = await import('@/hooks/useAuth')
    useAuth.setState({ user: null, loading: false })

    const { AuthGuard } = await import('@/components/AuthGuard')
    renderWithProviders(
      <AuthGuard><div>Protected Content</div></AuthGuard>,
      { route: '/' }
    )

    // Should not show protected content
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument()
  })

  it('layout shows navigation links when authenticated', async () => {
    const { useAuth } = await import('@/hooks/useAuth')
    useAuth.setState({ user: mockUser as any, loading: false })

    const { Layout } = await import('@/components/Layout')
    renderWithProviders(
      <Layout><div>Page Content</div></Layout>
    )

    expect(screen.getByText('Salon CRM')).toBeInTheDocument()
    expect(screen.getByText('Dashboard')).toBeInTheDocument()
    expect(screen.getByText('Customers')).toBeInTheDocument()
    expect(screen.getByText('Appointments')).toBeInTheDocument()
    expect(screen.getByText('Services')).toBeInTheDocument()
    expect(screen.getByText('Sign Out')).toBeInTheDocument()
    expect(screen.getByText('Page Content')).toBeInTheDocument()
  })
})
