import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useCustomer, useUpdateCustomer, useDeleteCustomer } from '@/hooks/useCustomers'
import { useCustomerAppointments } from '@/hooks/useAppointments'
import { Button } from '@/components/ui/button'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '@/components/ui/dialog'
import { CustomerForm } from '@/components/CustomerForm'
import { format } from 'date-fns'

export function CustomerDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { data: customer, isLoading, error } = useCustomer(id)
  const { data: appointments } = useCustomerAppointments(id)
  const updateCustomer = useUpdateCustomer()
  const deleteCustomer = useDeleteCustomer()
  const [editing, setEditing] = useState(false)
  const [showDelete, setShowDelete] = useState(false)

  if (isLoading) return <p className="text-muted-foreground">Loading...</p>
  if (error || !customer) return <p className="text-destructive">Customer not found</p>

  const handleUpdate = async (data: { first_name: string; last_name: string; phone: string; email: string; notes: string }) => {
    await updateCustomer.mutateAsync({ id: customer.id, ...data })
    setEditing(false)
  }

  const handleDelete = async () => {
    await deleteCustomer.mutateAsync(customer.id)
    navigate('/customers')
  }

  if (editing) {
    return (
      <div className="space-y-6">
        <h1 className="text-3xl font-bold">Edit Customer</h1>
        <Card>
          <CardContent className="pt-6">
            <CustomerForm
              initial={customer}
              onSubmit={handleUpdate}
              onCancel={() => setEditing(false)}
              loading={updateCustomer.isPending}
            />
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <h1 className="text-3xl font-bold">{customer.first_name} {customer.last_name}</h1>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => setEditing(true)}>Edit</Button>
          <Button variant="destructive" onClick={() => setShowDelete(true)}>Delete</Button>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Contact Info</CardTitle>
        </CardHeader>
        <CardContent>
          <dl className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
            <div>
              <dt className="text-muted-foreground">Phone</dt>
              <dd>{customer.phone || '-'}</dd>
            </div>
            <div>
              <dt className="text-muted-foreground">Email</dt>
              <dd>{customer.email || '-'}</dd>
            </div>
            <div className="sm:col-span-2">
              <dt className="text-muted-foreground">Notes</dt>
              <dd>{customer.notes || '-'}</dd>
            </div>
          </dl>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Appointment History</CardTitle>
        </CardHeader>
        <CardContent>
          {!appointments?.length ? (
            <p className="text-muted-foreground">No appointments yet</p>
          ) : (
            <div className="space-y-3">
              {appointments.map((apt) => (
                <div key={apt.id} className="flex items-center justify-between p-3 border rounded-md">
                  <div>
                    <p className="font-medium">{apt.service?.name ?? 'No service'}</p>
                    <p className="text-sm text-muted-foreground">
                      {format(new Date(apt.starts_at), 'MMM d, yyyy h:mm a')}
                    </p>
                  </div>
                  <Badge variant={apt.status === 'completed' ? 'secondary' : apt.status === 'cancelled' || apt.status === 'no-show' ? 'destructive' : 'default'}>
                    {apt.status}
                  </Badge>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <Dialog open={showDelete} onOpenChange={setShowDelete}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Customer</DialogTitle>
          </DialogHeader>
          <p>Are you sure you want to delete {customer.first_name} {customer.last_name}? This action cannot be undone.</p>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowDelete(false)}>Cancel</Button>
            <Button variant="destructive" onClick={handleDelete} disabled={deleteCustomer.isPending}>Delete</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
