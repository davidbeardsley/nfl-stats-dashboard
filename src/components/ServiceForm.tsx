import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import type { Service } from '@/lib/types'

interface ServiceFormProps {
  initial?: Service
  onSubmit: (data: { name: string; duration_minutes: number; price: number; active: boolean }) => void
  onCancel: () => void
  loading?: boolean
}

export function ServiceForm({ initial, onSubmit, onCancel, loading }: ServiceFormProps) {
  const [name, setName] = useState(initial?.name ?? '')
  const [duration, setDuration] = useState(initial?.duration_minutes ?? 30)
  const [price, setPrice] = useState(initial?.price ?? 0)
  const [active, setActive] = useState(initial?.active ?? true)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit({ name, duration_minutes: duration, price, active })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="name">Service Name *</Label>
        <Input id="name" value={name} onChange={(e) => setName(e.target.value)} required />
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-2">
          <Label htmlFor="duration">Duration (minutes) *</Label>
          <Input id="duration" type="number" min={5} value={duration} onChange={(e) => setDuration(Number(e.target.value))} required />
        </div>
        <div className="space-y-2">
          <Label htmlFor="price">Price *</Label>
          <Input id="price" type="number" min={0} step={0.01} value={price} onChange={(e) => setPrice(Number(e.target.value))} required />
        </div>
      </div>
      <div className="flex items-center gap-2">
        <input type="checkbox" id="active" checked={active} onChange={(e) => setActive(e.target.checked)} className="rounded" />
        <Label htmlFor="active">Active</Label>
      </div>
      <div className="flex gap-2 justify-end">
        <Button type="button" variant="outline" onClick={onCancel}>Cancel</Button>
        <Button type="submit" disabled={loading}>{initial ? 'Update' : 'Add'} Service</Button>
      </div>
    </form>
  )
}
