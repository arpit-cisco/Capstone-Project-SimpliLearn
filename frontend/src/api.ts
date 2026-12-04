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

interface RequestAuth {
  token: string
  onUnauthorized?: () => void
}

async function request<T>(path: string, options: RequestInit, auth?: RequestAuth): Promise<T> {
  const headers = new Headers(options.headers)
  if (auth) headers.set('Authorization', 'Bearer ' + auth.token)
  let response: Response
  try {
    response = await fetch('/api' + path, { ...options, headers, redirect: 'error', credentials: 'omit' })
  } catch (error) {
    if (options.signal?.aborted) throw error
    throw new ApiError(0, 'Unable to reach NetPulse. Check your connection and try again.')
  }
  if (!response.ok) {
    if (response.status === 401 && !options.signal?.aborted) auth?.onUnauthorized?.()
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

export interface Profile {
  username: string
  role: 'admin' | 'viewer'
  is_active: boolean
  created_at: string
}

interface Token {
  access_token: string
  token_type: 'bearer'
}

export function createDeviceApi(auth?: RequestAuth) {
  function call<T>(path: string, options: RequestInit = {}) {
    return request<T>(path, options, auth)
  }

  function send<T>(path: string, method: 'POST' | 'PATCH', payload: unknown, signal?: AbortSignal) {
    return call<T>(path, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal,
    })
  }

  return {
    logIn: (username: string, password: string, signal?: AbortSignal) =>
      send<Token>('/auth/login', 'POST', { username, password }, signal),
    getProfile: (signal?: AbortSignal) => call<Profile>('/auth/me', { signal }),
    getDevices(filters: DeviceFilters, signal?: AbortSignal) {
      const params = new URLSearchParams()
      if (filters.search.trim()) params.set('search', filters.search.trim())
      if (filters.status) params.set('status', filters.status)
      if (filters.device_type) params.set('device_type', filters.device_type)
      const query = params.size ? '?' + params.toString() : ''
      return call<Device[]>('/devices' + query, { signal })
    },
    getSummary: (signal?: AbortSignal) => call<DeviceSummary>('/devices/summary', { signal }),
    getAnalytics: (signal?: AbortSignal) => call<DeviceAnalytics>('/analytics/devices', { signal }),
    registerDevice: (device: Device, signal?: AbortSignal) => send<Device>('/devices', 'POST', device, signal),
    updateStatus: (deviceId: string, status: DeviceStatus, signal?: AbortSignal) =>
      send<Device>('/devices/' + encodeURIComponent(deviceId) + '/status', 'PATCH', { status }, signal),
  }
}

export type DeviceApi = ReturnType<typeof createDeviceApi>
