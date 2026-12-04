export type DeviceType = 'router' | 'switch' | 'server'
export type DeviceStatus = 'online' | 'offline'

export interface Device {
  device_id: string
  name: string
  device_type: DeviceType
  ip_address: string
  status: DeviceStatus
}

export interface DeviceSummary {
  total_devices: number
  online_count: number
  offline_count: number
  device_types: DeviceType[]
}

export interface DeviceFilters {
  search: string
  status: DeviceStatus | ''
  device_type: DeviceType | ''
}

export class ApiError extends Error {
  constructor(public readonly status: number, message: string) {
    super(message)
  }
}

export async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  let response: Response
  try {
    response = await fetch('/api' + path, { ...options, redirect: 'error', credentials: 'omit' })
  } catch (error) {
    if (options.signal?.aborted) throw error
    throw new ApiError(0, 'Unable to reach NetPulse. Check your connection and try again.')
  }
  if (!response.ok) {
    const data: { detail?: unknown } = await response.json().catch(() => ({}))
    const errors: Record<number, string> = {
      403: 'Your account does not have permission for this action.',
      422: 'Check the entered values and try again.',
    }
    const detail = response.status === 409 && typeof data.detail === 'string' ? data.detail : undefined
    throw new ApiError(response.status, detail ?? errors[response.status] ?? 'NetPulse could not complete the request.')
  }
  return response.json()
}

export function getDevices(filters: DeviceFilters, signal?: AbortSignal) {
  const params = new URLSearchParams()
  if (filters.search.trim()) params.set('search', filters.search.trim())
  if (filters.status) params.set('status', filters.status)
  if (filters.device_type) params.set('device_type', filters.device_type)
  const query = params.size ? '?' + params.toString() : ''
  return request<Device[]>('/devices' + query, { signal })
}

export function getSummary(signal?: AbortSignal) {
  return request<DeviceSummary>('/devices/summary', { signal })
}

export function registerDevice(device: Device, signal?: AbortSignal) {
  return request<Device>('/devices', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(device),
    signal,
  })
}

interface TypeCounts {
  device_type: DeviceType
  online: number
  offline: number
}

interface AlertCount {
  device_id: string
  device_name: string
  alert_count: number
}

interface LatestAlert {
  id: number
  device_id: string
  device_name: string
  message: string
  timestamp: string
}

export interface DeviceAnalytics {
  total_devices: number
  online_count: number
  offline_count: number
  by_type: TypeCounts[]
  total_alerts: number
  alert_counts: AlertCount[]
  repeated_alert_devices: AlertCount[]
  latest_alerts: LatestAlert[]
}

export function getAnalytics(signal?: AbortSignal) {
  return request<DeviceAnalytics>('/analytics/devices', { signal })
}
