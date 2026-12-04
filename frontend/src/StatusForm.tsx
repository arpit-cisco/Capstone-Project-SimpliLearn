import { X } from 'lucide-react'
import { type FormEvent, useEffect, useRef, useState } from 'react'
import type { Device, DeviceApi, DeviceStatus } from './api'

export default function StatusForm({ device, updateStatus, onClose, onSaved }: {
  device: Device
  updateStatus: DeviceApi['updateStatus']
  onClose: () => void
  onSaved: (device: Device) => void
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  const active = useRef<AbortController | null>(null)
  const [status, setStatus] = useState(device.status)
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

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (active.current || status === device.status) return
    const controller = new AbortController()
    active.current = controller
    setSaving(true)
    setError('')
    try {
      const saved = await updateStatus(device.device_id, status, controller.signal)
      if (!controller.signal.aborted) onSaved(saved)
    } catch (failure) {
      if (!controller.signal.aborted) setError(failure instanceof Error ? failure.message : 'Unable to update status.')
    } finally {
      active.current = null
      if (!controller.signal.aborted) setSaving(false)
    }
  }

  return (
    <dialog ref={dialog} className="dialog" aria-labelledby="status-title"
      onCancel={event => { event.preventDefault(); if (!saving) onClose() }}>
      <div className="dialog-head">
        <div><h2 id="status-title">Change status</h2><p>{device.name}</p></div>
        <button className="icon-button" type="button" aria-label="Close form" disabled={saving}
          onClick={onClose}><X size={20} /></button>
      </div>
      <form onSubmit={save}>
        <div className="form-fields">
          <div className="filter-control">
            <label htmlFor="new-status">New status</label>
            <select id="new-status" value={status} onChange={event => setStatus(event.target.value as DeviceStatus)}>
              <option value="online">Online</option><option value="offline">Offline</option>
            </select>
          </div>
        </div>
        {error && <p className="notice error" role="alert">{error}</p>}
        <div className="dialog-actions">
          <button className="button secondary" type="button" disabled={saving} onClick={onClose}>Cancel</button>
          <button className="button" disabled={saving || status === device.status}>{saving ? 'Saving…' : 'Save status'}</button>
        </div>
      </form>
    </dialog>
  )
}
