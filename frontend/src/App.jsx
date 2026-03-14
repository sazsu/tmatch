import { useState, useEffect } from 'react'
import Welcome from './components/Welcome'
import Onboarding from './components/Onboarding'
import MainApp from './components/MainApp'
import { setTokens, isAuthenticated, getCurrentUser } from './services/api'
import './App.css'

function App() {
  const [screen, setScreen] = useState('welcome')
  const [userProfile, setUserProfile] = useState(null)

  // On mount: check URL hash for OAuth tokens, then check existing auth
  useEffect(() => {
    const hash = window.location.hash.slice(1)
    if (hash) {
      const params = new URLSearchParams(hash)
      const accessToken = params.get('access_token')
      const refreshToken = params.get('refresh_token')
      if (accessToken) {
        setTokens(accessToken, refreshToken)
        window.history.replaceState(null, '', window.location.pathname)
      }
    }

    if (isAuthenticated()) {
      getCurrentUser().then(user => {
        if (user) {
          // Map backend user model to frontend profile shape
          const profile = {
            id: user.id,
            name: user.fullname || user.email || 'Пользователь',
            email: user.email,
            photo: user.logo_url || null,
            interests: user.interests || [],
          }
          setUserProfile(profile)
          // If user has a name set, skip onboarding
          if (user.fullname) {
            setScreen('main')
          } else {
            setScreen('onboarding')
          }
        }
      })
    }
  }, [])

  const handleLogin = () => {
    // Called after OAuth redirect has already handled auth
    // or when user completes onboarding from welcome
    if (isAuthenticated()) {
      getCurrentUser().then(user => {
        if (user && user.fullname) {
          setUserProfile({
            id: user.id,
            name: user.fullname,
            email: user.email,
            photo: user.logo_url || null,
            interests: user.interests || [],
          })
          setScreen('main')
        } else {
          setScreen('onboarding')
        }
      })
    } else {
      setScreen('onboarding')
    }
  }

  const handleOnboardingComplete = (profile) => {
    setUserProfile(profile)
    setScreen('main')
  }

  if (screen === 'welcome') {
    return <Welcome onLogin={handleLogin} />
  }

  if (screen === 'onboarding') {
    return <Onboarding onComplete={handleOnboardingComplete} />
  }

  return <MainApp userProfile={userProfile} />
}

export default App
