import { useState } from 'react'
import { useAppointments, useCreateAppointment, useUpdateAppointment } from '@/hooks/useAppointments'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { Select } from '@/components/ui/select'
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { AppointmentForm } from '@/components/AppointmentForm'
import { format } from 'date-fns'

export function Appointments() {
  const [dateFilter, setDateFilter] = useState(new Date().toISOString().split('T')[0])
  const [showForm, setShowForm] = useState(false)
  const { data: appointments, isLoading, error } = useAppointments(dateFilter)
  const createAppointment = useCreateAppointment()
  const updateAppointment = useUpdateAppointment()

  const handleCreate = async (data: Parameters<typeof createAppointment.mutateAsync>[0]) => {
    await createAppointment.mutateAsync(data)
    setShowForm(false)
  }

  const handleStatusChange = async (id: string, status: string) => {
    await updateAppointment.mutateAsync({ id, status: status as 'scheduled' | 'completed' | 'cancelled' | 'no-show' })
  }

  const statusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'secondary'
      case 'cancelled': return 'destructive'
      case 'no-show': return 'destructive'
      default: return 'default'
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <h1 className="text-3xl font-bold">Appointments</h1>
        <Button onClick={() => setShowForm(true)}>New Appointment</Button>
      </div>

      <Input
        type="date"
        value={dateFilter}
        onChange={(e) => setDateFilter(e.target.value)}
        className="max-w-xs"
      />

      {isLoading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : error ? (
        <p className="text-destructive">Failed to load appointments</p>
      ) : !appointments?.length ? (
        <p className="text-muted-foreground">No appointments for this date</p>
      ) : (
        <div className="space-y-3">
          {appointments.map((apt) => (
            <div key={apt.id} className="flex flex-col sm:flex-row items-start sm:items-center justify-between p-4 border rounded-md gap-3">
              <div className="flex-1">
                <p className="font-medium">
                  {apt.customer?.first_name} {apt.customer?.last_name}
                </p>
                <p className="text-sm text-muted-foreground">
                  {format(new Date(apt.starts_at), 'h:mm a')} - {format(new Date(apt.ends_at), 'h:mm a')}
                </p>
                <p className="text-sm text-muted-foreground">
                  {apt.service?.name ?? 'No service'}{apt.service?.price ? ` - $${apt.service.price}` : ''}
                </p>
                {apt.notes && <p className="text-sm mt-1">{apt.notes}</p>}
              </div>
              <div className="flex items-center gap-2">
                <Badge variant={statusColor(apt.status)}>{apt.status}</Badge>
                <Select
                  value={apt.status}
                  onChange={(e) => handleStatusChange(apt.id, e.target.value)}
                  className="w-auto h-8 text-xs"
                >
                  <option value="scheduled">Scheduled</option>
                  <option value="completed">Completed</option>
                  <option value="cancelled">Cancelled</option>
                  <option value="no-show">No-show</option>
                </Select>
              </div>
            </div>
          ))}
        </div>
      )}

      <Dialog open={showForm} onOpenChange={setShowForm}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>New Appointment</DialogTitle>
          </DialogHeader>
          <AppointmentForm
            onSubmit={handleCreate}
            onCancel={() => setShowForm(false)}
            loading={createAppointment.isPending}
          />
        </DialogContent>
      </Dialog>
    </div>
  )
}
