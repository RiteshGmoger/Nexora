import { Popover } from '@base-ui/react/popover'
import { Bell, Check, ChevronRight } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router'
import { humanDate, send, useAction, useData, type Reminder } from '@/api'
import { Feedback, Wait } from './shared'
import { Button } from './ui/button'

export function ReminderInbox() {
  const [open, setOpen] = useState(false)
  const reminders = useData<Reminder[]>('/notifications')
  const action = useAction()
  const unread = reminders.data?.filter(item => !item.read).length ?? 0

  return <Popover.Root open={open} onOpenChange={value => {
    setOpen(value)
    if (value) reminders.reload()
  }}>
    <Popover.Trigger aria-label={unread ? `Notifications, ${unread} unread` : 'Notifications'} render={<Button variant="ghost" size="icon" />}>
      <Bell size={17} />
      {unread > 0 && <span className="notification-dot" />}
    </Popover.Trigger>
    <Popover.Portal>
      <Popover.Positioner align="end" sideOffset={10} className="notification-positioner">
        <Popover.Popup className="notification-panel">
          <header><Popover.Title>Application reminders</Popover.Title>{unread > 0 && <span>{unread} unread</span>}</header>
          <Feedback error={action.error} />
          <Wait loading={reminders.loading} error={reminders.error} retry={reminders.reload}>
            {reminders.data && (reminders.data.length ? <ul className="notification-list">
              {reminders.data.map(item => <li key={item.id} data-unread={!item.read || undefined}>
                <Link to={`/workspace/applications?job=${item.opportunity_id}`} onClick={() => setOpen(false)}>
                  <strong>{item.title}</strong>
                  <small>{item.company} · {item.reasons.join(', ')} · {humanDate(item.due_on)}</small>
                </Link>
                {item.read ? <ChevronRight size={15} aria-hidden="true" /> :
                  <Button size="icon" variant="ghost" title="Mark as read" aria-label={`Mark reminder for ${item.title} as read`}
                    disabled={action.busy} onClick={() => void action.run(async () => {
                      try {
                        await send(`/notifications/${item.id}/read`, 'PUT', { key: item.key })
                      } finally {
                        reminders.reload()
                      }
                    })}><Check size={15} /></Button>}
              </li>)}
            </ul> : <p className="muted">No application reminders are due.</p>)}
          </Wait>
        </Popover.Popup>
      </Popover.Positioner>
    </Popover.Portal>
  </Popover.Root>
}
