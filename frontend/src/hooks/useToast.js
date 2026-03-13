import { useEffect } from 'react'
import { useApp } from '../store/AppContext.jsx'

export function useToast() {
  const { state, actions } = useApp()

  useEffect(() => {
    if (!state.toast) return
    const t = setTimeout(actions.hideToast, 3200)
    return () => clearTimeout(t)
  }, [state.toast?.id])

  return state.toast
}
