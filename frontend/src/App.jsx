import { useState, useEffect } from 'react'
import Welcome from './components/Welcome'
import Onboarding from './components/Onboarding'
import MainApp from './components/MainApp'
import { setTokens, clearTokens, isAuthenticated, getCurrentUser } from './services/api'
import './App.css'

function mapUser(user) {
  return {
    id: user.id,
    name: user.fullname || user.email || 'Пользователь',
    email: user.email,
    photo: user.logo_url || null,
    age: user.age || null,
    city: user.city || null,
    gender: user.gender || null,
    interests: user.interests || [],
  }
}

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
          setUserProfile(mapUser(user))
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
    if (isAuthenticated()) {
      getCurrentUser().then(user => {
        if (user && user.fullname) {
          setUserProfile(mapUser(user))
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

  const handleLogout = () => {
    clearTokens()
    setUserProfile(null)
    setScreen('welcome')
  }

  if (screen === 'welcome') {
    return <Welcome onLogin={handleLogin} />
  }

  if (screen === 'onboarding') {
    return <Onboarding onComplete={handleOnboardingComplete} />
  }

  return (
    <MainApp
      userProfile={userProfile}
      onLogout={handleLogout}
      onProfileUpdate={setUserProfile}
    />
  )
}

export default App
