import { useState } from 'react'
import { useServices, useCreateService, useUpdateService, useDeleteService } from '@/hooks/useServices'
import { useAuth } from '@/hooks/useAuth'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '@/components/ui/dialog'
import { ServiceForm } from '@/components/ServiceForm'
import type { Service } from '@/lib/types'

export function Services() {
  const { user } = useAuth()
  const { data: services, isLoading, error } = useServices()
  const createService = useCreateService()
  const updateService = useUpdateService()
  const deleteService = useDeleteService()
  const [showForm, setShowForm] = useState(false)
  const [editingService, setEditingService] = useState<Service | null>(null)
  const [deletingService, setDeletingService] = useState<Service | null>(null)

  const handleCreate = async (data: { name: string; duration_minutes: number; price: number; active: boolean }) => {
    if (!user) return
    await createService.mutateAsync({ ...data, owner_id: user.id })
    setShowForm(false)
  }

  const handleUpdate = async (data: { name: string; duration_minutes: number; price: number; active: boolean }) => {
    if (!editingService) return
    await updateService.mutateAsync({ id: editingService.id, ...data })
    setEditingService(null)
  }

  const handleToggleActive = async (service: Service) => {
    await updateService.mutateAsync({ id: service.id, active: !service.active })
  }

  const handleDelete = async () => {
    if (!deletingService) return
    await deleteService.mutateAsync(deletingService.id)
    setDeletingService(null)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <h1 className="text-3xl font-bold">Services</h1>
        <Button onClick={() => setShowForm(true)}>Add Service</Button>
      </div>

      {isLoading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : error ? (
        <p className="text-destructive">Failed to load services</p>
      ) : !services?.length ? (
        <p className="text-muted-foreground">No services yet</p>
      ) : (
        <div className="border rounded-md overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-muted">
              <tr>
                <th className="text-left p-3 font-medium">Name</th>
                <th className="text-left p-3 font-medium">Duration</th>
                <th className="text-left p-3 font-medium">Price</th>
                <th className="text-left p-3 font-medium">Status</th>
                <th className="text-left p-3 font-medium">Actions</th>
              </tr>
            </thead>
            <tbody>
              {services.map((s) => (
                <tr key={s.id} className="border-t">
                  <td className="p-3">{s.name}</td>
                  <td className="p-3">{s.duration_minutes} min</td>
                  <td className="p-3">${Number(s.price).toFixed(2)}</td>
                  <td className="p-3">
                    <Badge
                      variant={s.active ? 'default' : 'secondary'}
                      className="cursor-pointer"
                      onClick={() => handleToggleActive(s)}
                    >
                      {s.active ? 'Active' : 'Inactive'}
                    </Badge>
                  </td>
                  <td className="p-3">
                    <div className="flex gap-1">
                      <Button variant="ghost" size="sm" onClick={() => setEditingService(s)}>Edit</Button>
                      <Button variant="ghost" size="sm" className="text-destructive" onClick={() => setDeletingService(s)}>Delete</Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Dialog open={showForm} onOpenChange={setShowForm}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Add Service</DialogTitle>
          </DialogHeader>
          <ServiceForm
            onSubmit={handleCreate}
            onCancel={() => setShowForm(false)}
            loading={createService.isPending}
          />
        </DialogContent>
      </Dialog>

      <Dialog open={!!editingService} onOpenChange={(open) => !open && setEditingService(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Edit Service</DialogTitle>
          </DialogHeader>
          {editingService && (
            <ServiceForm
              initial={editingService}
              onSubmit={handleUpdate}
              onCancel={() => setEditingService(null)}
              loading={updateService.isPending}
            />
          )}
        </DialogContent>
      </Dialog>

      <Dialog open={!!deletingService} onOpenChange={(open) => !open && setDeletingService(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Service</DialogTitle>
          </DialogHeader>
          <p>Are you sure you want to delete &quot;{deletingService?.name}&quot;?</p>
          <DialogFooter>
            <Button variant="outline" onClick={() => setDeletingService(null)}>Cancel</Button>
            <Button variant="destructive" onClick={handleDelete} disabled={deleteService.isPending}>Delete</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
