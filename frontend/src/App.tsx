import { Boxes, CircleAlert, CircleCheck, LogOut, Pencil, Plus, Radio, Router, Search, Server, UserRound, Waypoints } from 'lucide-react'
import { useCallback, useState } from 'react'
import type { Device, DeviceApi, DeviceFilters, DeviceSummary, Profile } from './api'
import { AuthProvider, useAuth } from './AuthContext'
import Brand from './Brand'
import Analytics from './Analytics'
import DeviceForm from './DeviceForm'
import LoginPage from './LoginPage'
import StatusForm from './StatusForm'
import { useResource } from './useResource'

const typeIcons = { router: Router, switch: Waypoints, server: Server }

function DeviceTable({ devices, onEdit }: { devices: Device[]; onEdit?: (device: Device) => void }) {
  return (
    <div className="table-scroll" tabIndex={0} aria-label="Device inventory table">
      <table>
        <thead>
          <tr><th>Device name</th><th>Type</th><th>IP address</th><th>Status</th><th>Device ID</th>{onEdit && <th>Actions</th>}</tr>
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
                {onEdit && <td><button type="button" className="row-action" aria-label={'Change status for ' + device.name}
                  onClick={() => onEdit(device)}><Pencil size={13} /> Edit</button></td>}
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

function Summary({ summary }: { summary: DeviceSummary | null }) {
  const stats = [
    { label: 'Total devices', count: summary?.total_devices, detail: 'Registered in inventory', Icon: Boxes, color: 'cyan' },
    { label: 'Online devices', count: summary?.online_count, detail: 'Marked online', Icon: CircleCheck, color: 'green' },
    { label: 'Offline devices', count: summary?.offline_count, detail: 'Marked offline', Icon: CircleAlert, color: 'rose' },
  ]
  return (
    <section className="summary" aria-label="Device status summary">
      {stats.map(({ label, count, detail, Icon, color }) => (
        <article className={`stat surface ${color}`} key={label}>
          <span className="stat-icon"><Icon size={21} /></span>
          <div><h2>{label}</h2><strong>{count ?? '—'}</strong><p>{detail}</p></div>
        </article>
      ))}
    </section>
  )
}

const emptyFilters: DeviceFilters = { search: '', status: '', device_type: '' }

function Dashboard({ api, profile, signOut }: {
  api: DeviceApi
  profile: Profile
  signOut: () => void
}) {
  const isAdmin = profile.role === 'admin'
  const [editing, setEditing] = useState<Device | null>(null)
  const [filters, setFilters] = useState<DeviceFilters>(emptyFilters)
  const [adding, setAdding] = useState(false)
  const [notice, setNotice] = useState('')
  const [refresh, setRefresh] = useState(0)
  const loadDevices = useCallback((signal: AbortSignal) => api.getDevices(filters, signal), [api, filters])
  const inventory = useResource(loadDevices, refresh)
  const summary = useResource(api.getSummary, refresh)
  const analytics = useResource(api.getAnalytics, refresh)
  const devices = inventory.value ?? []
  const filtered = Boolean(filters.search.trim() || filters.status || filters.device_type)

  function onSaved(device: Device) {
    setAdding(false)
    setNotice(`Registered ${device.name}.`)
    setFilters(emptyFilters)
    setRefresh(value => value + 1)
  }

  function onStatusSaved(device: Device) {
    setEditing(null)
    setNotice(`${device.name} is now ${device.status}.`)
    setRefresh(value => value + 1)
  }

  return (
    <>
      <header className="topbar">
        <div className="shell topbar-inner">
          <Brand />
          <nav aria-label="Dashboard"><a href="#overview">Overview</a><a href="#analytics">Analytics</a><a href="#inventory">Inventory</a></nav>
          <div className="account">
            <span className="account-name"><UserRound size={15} /> {profile.username}</span>
            <span className={`role ${profile.role}`} aria-label={'Role: ' + profile.role}>{profile.role}</span>
            <button className="button secondary" type="button" onClick={signOut}><LogOut size={14} /> Sign out</button>
          </div>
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
        <Summary summary={summary.value} />
        {summary.error && <p className="notice error" role="alert">Device counts are unavailable. {summary.error}</p>}
        <Analytics data={analytics.value} loading={analytics.loading} error={analytics.error}
          retry={() => setRefresh(value => value + 1)} />
        <section className="surface inventory" id="inventory" aria-labelledby="inventory-title">
          <div className="panel-heading">
            <div><h2 id="inventory-title">Device inventory</h2><p>Registered routers, switches and servers</p></div>
            <div className="inventory-actions">
              {!inventory.loading && !inventory.error &&
                <span className="count">{devices.length} {devices.length === 1 ? 'device' : 'devices'}</span>}
              {isAdmin && <button type="button" className="button" onClick={() => { setNotice(''); setAdding(true) }}><Plus size={16} /> Add device</button>}
            </div>
          </div>
          {notice && <p className="notice" role="status">{notice}</p>}
          <div className="filters">
            <label>Search<span className="search-field"><Search size={16} />
              <input type="search" placeholder="Search by name or IP address" value={filters.search}
                onChange={event => setFilters(current => ({ ...current, search: event.target.value }))} />
            </span></label>
            <div className="filter-control"><label htmlFor="status-filter">Status</label><select id="status-filter" value={filters.status}
              onChange={event => setFilters(current => ({ ...current, status: event.target.value as DeviceFilters['status'] }))}>
              <option value="">All statuses</option><option value="online">Online</option><option value="offline">Offline</option>
            </select></div>
            <div className="filter-control"><label htmlFor="type-filter">Device type</label><select id="type-filter" value={filters.device_type}
              onChange={event => setFilters(current => ({ ...current, device_type: event.target.value as DeviceFilters['device_type'] }))}>
              <option value="">All types</option><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option>
            </select></div>
            <button type="button" className="button secondary" onClick={() => setFilters(emptyFilters)} disabled={!filtered}>Clear filters</button>
          </div>
          {inventory.loading && <p className="state" role="status">Loading inventory…</p>}
          {inventory.error && <div className="state" role="alert">{inventory.error} <button type="button" className="button secondary" onClick={() => setRefresh(value => value + 1)}>Retry</button></div>}
          {!inventory.loading && !inventory.error && (devices.length ? <DeviceTable devices={devices} onEdit={isAdmin ? setEditing : undefined} /> :
            <p className="state">{filtered ? 'No devices match your filters.' : 'No devices have been registered yet.'}</p>)}
        </section>
        {isAdmin && adding && <DeviceForm registerDevice={api.registerDevice} onClose={() => setAdding(false)} onSaved={onSaved} />}
        {isAdmin && editing && <StatusForm device={editing} updateStatus={api.updateStatus}
          onClose={() => setEditing(null)} onSaved={onStatusSaved} />}
      </main>
    </>
  )
}


function AuthenticatedApp() {
  const { api, profile, signOut } = useAuth()
  return api && profile ? <Dashboard api={api} profile={profile} signOut={signOut} /> : <LoginPage />
}

export default function App() {
  return <AuthProvider><AuthenticatedApp /></AuthProvider>
}
