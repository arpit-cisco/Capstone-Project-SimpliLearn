import { Activity, Boxes, CircleAlert, CircleCheck, Radio, Router, Server, Waypoints } from 'lucide-react'
import { useEffect, useState } from 'react'
import { getDevices, type Device } from './api'

const typeIcons = { router: Router, switch: Waypoints, server: Server }

function DeviceTable({ devices }: { devices: Device[] }) {
  return (
    <div className="table-scroll" tabIndex={0} aria-label="Device inventory table">
      <table>
        <thead>
          <tr><th>Device name</th><th>Type</th><th>IP address</th><th>Status</th><th>Device ID</th></tr>
        </thead>
        <tbody>
          {devices.map(device => {
            const Icon = typeIcons[device.device_type]
            return (
              <tr key={device.device_id}>
                <th scope="row"><span className="device-name"><span className="device-icon"><Icon size={16} /></span>{device.name}</span></th>
                <td className="capitalize">{device.device_type}</td>
                <td className="mono">{device.ip_address}</td>
                <td><span className={`status ${device.status}`}><span className="dot" />{device.status}</span></td>
                <td className="mono device-id">{device.device_id}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

function Summary({ devices, ready }: { devices: Device[]; ready: boolean }) {
  const online = devices.filter(device => device.status === 'online').length
  const stats = [
    { label: 'Total devices', count: devices.length, detail: 'Registered in inventory', Icon: Boxes, color: 'cyan' },
    { label: 'Online devices', count: online, detail: 'Marked online', Icon: CircleCheck, color: 'green' },
    { label: 'Offline devices', count: devices.length - online, detail: 'Marked offline', Icon: CircleAlert, color: 'rose' },
  ]
  return (
    <section className="summary" aria-label="Device status summary">
      {stats.map(({ label, count, detail, Icon, color }) => (
        <article className={`stat surface ${color}`} key={label}>
          <span className="stat-icon"><Icon size={21} /></span>
          <div><h2>{label}</h2><strong>{ready ? count : '—'}</strong><p>{detail}</p></div>
        </article>
      ))}
    </section>
  )
}

export function Brand() {
  return <a className="brand" href="#overview"><span className="brand-mark"><Activity size={23} /></span>NetPulse</a>
}

export default function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    setLoading(true)
    setError('')
    getDevices(controller.signal).then(setDevices).catch(() => {
      if (!controller.signal.aborted) setError('The inventory is unavailable. Check that the NetPulse API is running.')
    }).finally(() => {
      if (!controller.signal.aborted) setLoading(false)
    })
    return () => controller.abort()
  }, [attempt])

  return (
    <>
      <header className="topbar">
        <div className="shell topbar-inner">
          <Brand />
          <nav aria-label="Dashboard"><a href="#overview">Overview</a><a href="#inventory">Inventory</a></nav>
        </div>
      </header>
      <main className="shell workspace" id="overview">
        <section className="hero" aria-labelledby="overview-title">
          <div className="radar" aria-hidden="true" />
          <div className="hero-copy">
            <p className="eyebrow"><Radio size={15} /> Network operations</p>
            <h1 id="overview-title">Network overview</h1>
            <p>Track device status and manage your network inventory.</p>
          </div>
        </section>
        <Summary devices={devices} ready={!loading && !error} />
        <section className="surface inventory" id="inventory" aria-labelledby="inventory-title">
          <div className="panel-heading">
            <div><h2 id="inventory-title">Device inventory</h2><p>Registered routers, switches and servers</p></div>
            {!loading && !error && <span className="count">{devices.length} devices</span>}
          </div>
          {loading && <p className="state" role="status">Loading inventory…</p>}
          {error && <div className="state" role="alert">{error} <button type="button" className="button secondary" onClick={() => setAttempt(value => value + 1)}>Retry</button></div>}
          {!loading && !error && (devices.length ? <DeviceTable devices={devices} /> :
            <p className="state">No devices have been registered yet.</p>)}
        </section>
      </main>
    </>
  )
}
