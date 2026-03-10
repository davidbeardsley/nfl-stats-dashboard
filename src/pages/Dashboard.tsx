import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { useTodayAppointments } from '@/hooks/useAppointments'
import { useCustomers } from '@/hooks/useCustomers'
import { format } from 'date-fns'

export function Dashboard() {
  const { data: todayAppointments, isLoading: loadingAppts, error: apptsError } = useTodayAppointments()
  const { data: customers, isLoading: loadingCustomers, error: customersError } = useCustomers()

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
      <h1 className="text-3xl font-bold">Dashboard</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Today&apos;s Appointments</CardTitle>
          </CardHeader>
          <CardContent>
            {loadingAppts ? (
              <p className="text-muted-foreground">Loading...</p>
            ) : apptsError ? (
              <p className="text-destructive">Failed to load appointments</p>
            ) : (
              <p className="text-3xl font-bold">{todayAppointments?.length ?? 0}</p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Total Customers</CardTitle>
          </CardHeader>
          <CardContent>
            {loadingCustomers ? (
              <p className="text-muted-foreground">Loading...</p>
            ) : customersError ? (
              <p className="text-destructive">Failed to load customers</p>
            ) : (
              <p className="text-3xl font-bold">{customers?.length ?? 0}</p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Scheduled Today</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">
              {todayAppointments?.filter((a) => a.status === 'scheduled').length ?? 0}
            </p>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Upcoming Appointments</CardTitle>
        </CardHeader>
        <CardContent>
          {loadingAppts ? (
            <p className="text-muted-foreground">Loading...</p>
          ) : apptsError ? (
            <p className="text-destructive">Failed to load appointments</p>
          ) : !todayAppointments?.length ? (
            <p className="text-muted-foreground">No appointments today</p>
          ) : (
            <div className="space-y-3">
              {todayAppointments.map((apt) => (
                <div key={apt.id} className="flex items-center justify-between p-3 border rounded-md">
                  <div>
                    <p className="font-medium">
                      {apt.customer?.first_name} {apt.customer?.last_name}
                    </p>
                    <p className="text-sm text-muted-foreground">
                      {format(new Date(apt.starts_at), 'h:mm a')} - {apt.service?.name ?? 'No service'}
                    </p>
                  </div>
                  <Badge variant={statusColor(apt.status)}>{apt.status}</Badge>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
