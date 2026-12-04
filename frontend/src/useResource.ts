import { useEffect, useState } from 'react'

interface Resource<T> {
  value: T | null
  loading: boolean
  error: string
}

export function useResource<T>(load: (signal: AbortSignal) => Promise<T>, refresh: number) {
  const [resource, setResource] = useState<Resource<T>>({ value: null, loading: true, error: '' })
  useEffect(() => {
    const controller = new AbortController()
    setResource(previous => ({ ...previous, loading: true, error: '' }))
    load(controller.signal).then(value => {
      if (!controller.signal.aborted) setResource({ value, loading: false, error: '' })
    }).catch(error => {
      if (!controller.signal.aborted) {
        setResource({ value: null, loading: false, error: error instanceof Error ? error.message : 'Request failed.' })
      }
    })
    return () => controller.abort()
  }, [load, refresh])
  return resource
}
