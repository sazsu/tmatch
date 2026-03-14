import { useState } from 'react'
import logo from '../assets/logo.png'
import { loginWithYandex, loginWithGoogle, loginWithGithub } from '../services/api'
import './Welcome.css'

export default function Welcome({ onLogin }) {
  const [showAuth, setShowAuth] = useState(false)

  return (
    <div className="welcome">
      <div className="welcome-content">
        <div className="welcome-logo">
          <img src={logo} alt="Tmatch" className="welcome-logo-img" />
        </div>
        <h1 className="welcome-title">T-Match</h1>
        <p className="welcome-subtitle">Знакомства на основе реального образа жизни</p>

        {!showAuth ? (
          <button className="btn-yellow" onClick={() => setShowAuth(true)}>
            Начать
          </button>
        ) : (
          <div className="auth-buttons">
            <p className="auth-label">Войти через</p>
            <div className="auth-options">
              <button className="auth-btn" onClick={loginWithYandex}>
                <span className="auth-icon auth-ya">Я</span>
                Yandex ID
              </button>
              <button className="auth-btn" onClick={loginWithGoogle}>
                <span className="auth-icon">G</span>
                Google
              </button>
              <button className="auth-btn" onClick={loginWithGithub}>
                <span className="auth-icon auth-vk">GH</span>
                GitHub
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
