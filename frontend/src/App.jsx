import { useState } from 'react'
import Welcome from './components/Welcome'
import Onboarding from './components/Onboarding'
import MainApp from './components/MainApp'
import './App.css'

function App() {
  const [screen, setScreen] = useState('welcome')
  const [userProfile, setUserProfile] = useState(null)

  const handleLogin = () => {
    setScreen('onboarding')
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
