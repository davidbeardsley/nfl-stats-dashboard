import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Select } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { useCustomers } from '@/hooks/useCustomers'
import { useServices } from '@/hooks/useServices'
import { useAuth } from '@/hooks/useAuth'

interface AppointmentFormProps {
  onSubmit: (data: {
    owner_id: string
    customer_id: string
    service_id: string | null
    starts_at: string
    ends_at: string
    status: string
    notes: string | null
  }) => void
  onCancel: () => void
  loading?: boolean
}

export function AppointmentForm({ onSubmit, onCancel, loading }: AppointmentFormProps) {
  const { user } = useAuth()
  const { data: customers } = useCustomers()
  const { data: services } = useServices()
  const [customerSearch, setCustomerSearch] = useState('')
  const [customerId, setCustomerId] = useState('')
  const [serviceId, setServiceId] = useState('')
  const [date, setDate] = useState('')
  const [time, setTime] = useState('')
  const [notes, setNotes] = useState('')

  const filteredCustomers = customers?.filter((c) => {
    const search = customerSearch.toLowerCase()
    return (
      c.first_name.toLowerCase().includes(search) ||
      c.last_name.toLowerCase().includes(search)
    )
  })

  const selectedService = services?.find((s) => s.id === serviceId)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!user) return
    const startsAt = new Date(`${date}T${time}`)
    const duration = selectedService?.duration_minutes ?? 30
    const endsAt = new Date(startsAt.getTime() + duration * 60000)

    onSubmit({
      owner_id: user.id,
      customer_id: customerId,
      service_id: serviceId || null,
      starts_at: startsAt.toISOString(),
      ends_at: endsAt.toISOString(),
      status: 'scheduled',
      notes: notes || null,
    })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="customerSearch">Search Customer</Label>
        <Input
          id="customerSearch"
          placeholder="Type to search..."
          value={customerSearch}
          onChange={(e) => setCustomerSearch(e.target.value)}
        />
        <Select
          id="customer"
          value={customerId}
          onChange={(e) => setCustomerId(e.target.value)}
          required
        >
          <option value="">Select a customer</option>
          {filteredCustomers?.map((c) => (
            <option key={c.id} value={c.id}>
              {c.first_name} {c.last_name}
            </option>
          ))}
        </Select>
      </div>
      <div className="space-y-2">
        <Label htmlFor="service">Service</Label>
        <Select id="service" value={serviceId} onChange={(e) => setServiceId(e.target.value)}>
          <option value="">No service</option>
          {services
            ?.filter((s) => s.active)
            .map((s) => (
              <option key={s.id} value={s.id}>
                {s.name} - ${s.price} ({s.duration_minutes} min)
              </option>
            ))}
        </Select>
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-2">
          <Label htmlFor="date">Date *</Label>
          <Input id="date" type="date" value={date} onChange={(e) => setDate(e.target.value)} required />
        </div>
        <div className="space-y-2">
          <Label htmlFor="time">Time *</Label>
          <Input id="time" type="time" value={time} onChange={(e) => setTime(e.target.value)} required />
        </div>
      </div>
      <div className="space-y-2">
        <Label htmlFor="notes">Notes</Label>
        <Textarea id="notes" value={notes} onChange={(e) => setNotes(e.target.value)} />
      </div>
      <div className="flex gap-2 justify-end">
        <Button type="button" variant="outline" onClick={onCancel}>Cancel</Button>
        <Button type="submit" disabled={loading}>Book Appointment</Button>
      </div>
    </form>
  )
}
