import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { supabase } from '@/lib/supabase'
import type { Appointment } from '@/lib/types'

export function useAppointments(dateFilter?: string) {
  return useQuery({
    queryKey: ['appointments', dateFilter],
    queryFn: async () => {
      let query = supabase
        .from('appointments')
        .select('*, customer:customers(first_name, last_name), service:services(name, price)')
        .order('starts_at', { ascending: true })

      if (dateFilter) {
        const start = new Date(dateFilter)
        start.setHours(0, 0, 0, 0)
        const end = new Date(dateFilter)
        end.setHours(23, 59, 59, 999)
        query = query.gte('starts_at', start.toISOString()).lte('starts_at', end.toISOString())
      }

      const { data, error } = await query
      if (error) throw error
      return data as Appointment[]
    },
  })
}

export function useCustomerAppointments(customerId: string | undefined) {
  return useQuery({
    queryKey: ['appointments', 'customer', customerId],
    queryFn: async () => {
      if (!customerId) return []
      const { data, error } = await supabase
        .from('appointments')
        .select('*, service:services(name, price)')
        .eq('customer_id', customerId)
        .order('starts_at', { ascending: false })
      if (error) throw error
      return data as Appointment[]
    },
    enabled: !!customerId,
  })
}

export function useTodayAppointments() {
  const today = new Date().toISOString().split('T')[0]
  return useAppointments(today)
}

export function useCreateAppointment() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (appointment: Omit<Appointment, 'id' | 'created_at' | 'customer' | 'service'>) => {
      const { data, error } = await supabase.from('appointments').insert(appointment).select().single()
      if (error) throw error
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['appointments'] })
    },
  })
}

export function useUpdateAppointment() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async ({ id, ...updates }: Partial<Appointment> & { id: string }) => {
      const { data, error } = await supabase.from('appointments').update(updates).eq('id', id).select().single()
      if (error) throw error
      return data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['appointments'] })
    },
  })
}
