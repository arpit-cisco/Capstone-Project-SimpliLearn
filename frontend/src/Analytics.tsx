import { Bell, ChartNoAxesColumn, History } from 'lucide-react'
import type { DeviceAnalytics } from './api'

const utc = new Intl.DateTimeFormat('en-GB', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'UTC' })

export default function Analytics({ data, loading, error, retry }: {
  data: DeviceAnalytics | null
  loading: boolean
  error: string
  retry: () => void
}) {
  const feedback = error ? (
    <p className="state" role="alert">
      {error} <button type="button" className="button secondary" onClick={retry}>Retry</button>
    </p>
  ) : <p className="state" role="status">Loading analytics…</p>

  return (
    <div id="analytics" className="analytics-grid">
      <section className="surface" aria-labelledby="distribution-title">
        <div className="panel-heading analytics-heading">
          <div><h2 id="distribution-title">Device analytics</h2><p>Status by device type</p></div>
          <span className="analytics-icon"><ChartNoAxesColumn size={20} /></span>
        </div>
        {(!data || error) ? feedback : (
          <div className="distribution" aria-busy={loading}>
            <div className="legend"><span><i className="dot green-text" /> Online</span><span><i className="dot rose-text" /> Offline</span></div>
            {data.by_type.map(item => {
              const total = item.online + item.offline
              return (
                <div className="distribution-row" key={item.device_type}>
                  <div className="distribution-label"><strong className="capitalize">{item.device_type}</strong><span>{total} total</span></div>
                  <div className="stack" aria-hidden="true">
                    <span className="stack-online" style={{ width: total ? item.online / total * 100 + '%' : 0 }} />
                    <span className="stack-offline" style={{ width: total ? item.offline / total * 100 + '%' : 0 }} />
                  </div>
                  <div className="stack-counts"><span>{item.online} online</span><span>{item.offline} offline</span></div>
                </div>
              )
            })}
            {data.total_devices === 0 && <p className="analytics-empty">Register a device to populate this chart.</p>}
          </div>
        )}
      </section>
      <section className="surface" aria-labelledby="alerts-title">
        <div className="panel-heading analytics-heading">
          <div><h2 id="alerts-title">Alert analytics</h2><p>Repeated events and the latest alert per device</p></div>
          <span className="analytics-icon alerts-icon"><Bell size={20} /></span>
        </div>
        {(!data || error) ? feedback : (
          <div className="alert-content" aria-busy={loading}>
            <div className="alert-totals">
              <div><p>Total alerts</p><strong>{data.total_alerts}</strong></div>
              <div><p>Devices with repeats</p><strong>{data.repeated_alert_devices.length}</strong></div>
            </div>
            <h3>Repeated-alert devices</h3>
            {data.repeated_alert_devices.length ? (
              <div className="repeated-table">
                <table aria-label="Repeated-alert devices">
                  <thead><tr><th>Device</th><th>Alerts</th></tr></thead>
                  <tbody>{data.repeated_alert_devices.map(item =>
                    <tr key={item.device_id}><th scope="row">{item.device_name}</th><td>{item.alert_count}</td></tr>
                  )}</tbody>
                </table>
              </div>
            ) : <p className="analytics-empty">No device has triggered more than one alert.</p>}
            <h3>Latest alerts <span>UTC</span></h3>
            {data.latest_alerts.length ? (
              <ul className="alert-list">
                {data.latest_alerts.map(alert => (
                  <li key={alert.id}>
                    <History size={15} />
                    <div><strong>{alert.device_name}</strong><p>{alert.message}</p></div>
                    <time dateTime={alert.timestamp}>{utc.format(new Date(alert.timestamp))}</time>
                  </li>
                ))}
              </ul>
            ) : <p className="analytics-empty">No alerts have been recorded.</p>}
          </div>
        )}
      </section>
    </div>
  )
}
