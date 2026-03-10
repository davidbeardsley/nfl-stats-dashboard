import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useCustomers, useCreateCustomer } from '@/hooks/useCustomers'
import { useAuth } from '@/hooks/useAuth'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { CustomerForm } from '@/components/CustomerForm'

export function Customers() {
  const { user } = useAuth()
  const [search, setSearch] = useState('')
  const [showForm, setShowForm] = useState(false)
  const { data: customers, isLoading, error } = useCustomers(search)
  const createCustomer = useCreateCustomer()

  const handleCreate = async (data: { first_name: string; last_name: string; phone: string; email: string; notes: string }) => {
    if (!user) return
    await createCustomer.mutateAsync({ ...data, owner_id: user.id })
    setShowForm(false)
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <h1 className="text-3xl font-bold">Customers</h1>
        <Button onClick={() => setShowForm(true)}>Add Customer</Button>
      </div>

      <Input
        placeholder="Search by name or phone..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="max-w-md"
      />

      {isLoading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : error ? (
        <p className="text-destructive">Failed to load customers</p>
      ) : !customers?.length ? (
        <p className="text-muted-foreground">No customers found</p>
      ) : (
        <div className="border rounded-md overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-muted">
              <tr>
                <th className="text-left p-3 font-medium">Name</th>
                <th className="text-left p-3 font-medium hidden sm:table-cell">Phone</th>
                <th className="text-left p-3 font-medium hidden md:table-cell">Email</th>
                <th className="text-left p-3 font-medium">Actions</th>
              </tr>
            </thead>
            <tbody>
              {customers.map((c) => (
                <tr key={c.id} className="border-t">
                  <td className="p-3">
                    <Link to={`/customers/${c.id}`} className="text-primary hover:underline">
                      {c.first_name} {c.last_name}
                    </Link>
                  </td>
                  <td className="p-3 hidden sm:table-cell">{c.phone || '-'}</td>
                  <td className="p-3 hidden md:table-cell">{c.email || '-'}</td>
                  <td className="p-3">
                    <Link to={`/customers/${c.id}`}>
                      <Button variant="ghost" size="sm">View</Button>
                    </Link>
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
            <DialogTitle>Add Customer</DialogTitle>
          </DialogHeader>
          <CustomerForm
            onSubmit={handleCreate}
            onCancel={() => setShowForm(false)}
            loading={createCustomer.isPending}
          />
        </DialogContent>
      </Dialog>
    </div>
  )
}
