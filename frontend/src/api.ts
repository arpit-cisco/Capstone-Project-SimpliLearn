export type DeviceType = 'router' | 'switch' | 'server'
export type DeviceStatus = 'online' | 'offline'

export interface Device {
  device_id: string
  name: string
  device_type: DeviceType
  ip_address: string
  status: DeviceStatus
}

export async function getDevices(signal?: AbortSignal): Promise<Device[]> {
  const response = await fetch('/api/devices', { signal })
  if (!response.ok) throw new Error('Unable to load the device inventory.')
  return response.json()
}
