import { X } from 'lucide-react'
import { type FormEvent, useEffect, useRef, useState } from 'react'
import type { Device, DeviceApi, DeviceStatus, DeviceType } from './api'

function validIPv4(value: string) {
  const parts = value.split('.')
  return parts.length === 4 && parts.every(part => /^(0|[1-9]\d{0,2})$/.test(part) && Number(part) <= 255)
}

export default function DeviceForm({ registerDevice, onClose, onSaved }: {
  registerDevice: DeviceApi['registerDevice']
  onClose: () => void
  onSaved: (device: Device) => void
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  const active = useRef<AbortController | null>(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const element = dialog.current!
    element.showModal()
    return () => {
      active.current?.abort()
      element.close()
    }
  }, [])

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (active.current) return
    const form = new FormData(event.currentTarget)
    const device: Device = {
      device_id: String(form.get('device_id')).trim(),
      name: String(form.get('name')).trim(),
      device_type: form.get('device_type') as DeviceType,
      ip_address: String(form.get('ip_address')).trim(),
      status: form.get('status') as DeviceStatus,
    }
    if (!/^[A-Za-z0-9_-]{1,64}$/.test(device.device_id)) {
      setError('Use letters, numbers, hyphens or underscores for the device ID.')
      return
    }
    if (!device.name || !validIPv4(device.ip_address)) {
      setError('Enter a device name and a valid IPv4 address.')
      return
    }

    const controller = new AbortController()
    active.current = controller
    setSaving(true)
    setError('')
    try {
      const saved = await registerDevice(device, controller.signal)
      if (!controller.signal.aborted) onSaved(saved)
    } catch (failure) {
      if (!controller.signal.aborted) setError(failure instanceof Error ? failure.message : 'Unable to register the device.')
    } finally {
      active.current = null
      if (!controller.signal.aborted) setSaving(false)
    }
  }

  return (
    <dialog ref={dialog} className="dialog" aria-labelledby="add-title"
      onCancel={event => { event.preventDefault(); if (!saving) onClose() }}>
      <div className="dialog-head">
        <div><h2 id="add-title">Add device</h2><p>Register a router, switch or server in the inventory.</p></div>
        <button type="button" className="icon-button" aria-label="Close form" onClick={onClose} disabled={saving}><X size={20} /></button>
      </div>
      <form onSubmit={submit}>
        <div className="form-fields">
          <label>Device ID<input name="device_id" placeholder="RTR-106" maxLength={64} required autoFocus /></label>
          <label>Device name<input name="name" placeholder="Chennai-Edge-Router" maxLength={120} required /></label>
          <label>Device type<select name="device_type"><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select></label>
          <label>IP address<input name="ip_address" placeholder="192.168.80.10" inputMode="decimal" required /></label>
          <label>Initial status<select name="status"><option value="online">Online</option><option value="offline">Offline</option></select></label>
        </div>
        {error && <p className="notice error" role="alert">{error}</p>}
        <div className="dialog-actions">
          <button type="button" className="button secondary" onClick={onClose} disabled={saving}>Cancel</button>
          <button className="button" disabled={saving}>{saving ? 'Registering…' : 'Register device'}</button>
        </div>
      </form>
    </dialog>
  )
}
