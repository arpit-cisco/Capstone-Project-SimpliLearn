import { createContext, useContext, useMemo, useRef, useState, type ReactNode } from 'react'
import { createDeviceApi, type DeviceApi, type Profile } from './api'

interface Session {
  token: string
  profile: Profile
}

interface AuthState {
  profile: Profile | null
  api: DeviceApi | null
  signIn: (username: string, password: string) => Promise<void>
  signOut: () => void
}

const AuthContext = createContext<AuthState | null>(null)
const publicApi = createDeviceApi()

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null)
  const login = useRef<AbortController | null>(null)
  const api = useMemo(() => {
    if (!session) return null
    return createDeviceApi({
      token: session.token,
      onUnauthorized: () => setSession(current => current === session ? null : current),
    })
  }, [session])

  async function signIn(username: string, password: string) {
    login.current?.abort()
    const controller = new AbortController()
    login.current = controller
    try {
      const token = (await publicApi.logIn(username, password, controller.signal)).access_token
      const profile = await createDeviceApi({ token }).getProfile(controller.signal)
      if (!controller.signal.aborted) setSession({ token, profile })
    } finally {
      if (login.current === controller) login.current = null
    }
  }

  function signOut() {
    login.current?.abort()
    setSession(null)
  }

  return (
    <AuthContext.Provider value={{ profile: session?.profile ?? null, api, signIn, signOut }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const state = useContext(AuthContext)
  if (!state) throw new Error('AuthProvider is required.')
  return state
}
