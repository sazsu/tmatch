import { useState } from 'react'
import logo from '../assets/logo.png'
import hseLogoSrc from '../assets/hse.webp'
import { loginWithYandex, loginWithGoogle, loginWithGithub } from '../services/api'
import './Welcome.css'

// ── Sponsor SVG logos ──────────────────────────────────────────────────
const LogoTBank = () => (
  <svg width="36" height="36" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
    <rect width="36" height="36" rx="9" fill="#f5c518"/>
    <path d="M18 7.5L27 12v9c0 4.5-9 8-9 8s-9-3.5-9-8v-9z" fill="white"/>
    <rect x="13.5" y="14.5" width="9" height="2.5" rx="1.25" fill="#1a1a1a"/>
    <rect x="16.75" y="17" width="2.5" height="7" rx="1.25" fill="#1a1a1a"/>
  </svg>
)

const LogoHSE = () => (
  <img src={hseLogoSrc} alt="Высшая Школа Экономики" width="36" height="36" style={{ borderRadius: '50%', display: 'block' }} />
)

const LogoCU = () => (
  <svg width="36" height="36" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
    <rect width="36" height="36" rx="9" fill="white" stroke="#e8e8e8" strokeWidth="1"/>
    <g stroke="#1a1a1a" strokeWidth="2" strokeLinejoin="round">
      <path d="M18 8L27 13L18 18L9 13Z"/>
      <path d="M9 13V22L18 27V18Z"/>
      <path d="M27 13V22L18 27V18Z"/>
    </g>
  </svg>
)

// ── Auth SVG icons ──────────────────────────────────────────────────────
const IconYandex = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
    <circle cx="12" cy="12" r="12" fill="#FC3F1D"/>
    <path d="M13.32 5H11.4C9.18 5 7.8 6.24 7.8 8.3c0 1.76.82 2.82 2.38 3.84L8 19h2.2l2.26-6.56-.36-.22C10.66 11.3 9.92 10.5 9.92 8.3c0-1.28.76-1.94 1.96-1.94h1.44V19h2V5h-.02z" fill="white"/>
  </svg>
)

const IconGoogle = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
    <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4"/>
    <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853"/>
    <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l3.66-2.84z" fill="#FBBC05"/>
    <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335"/>
  </svg>
)

const IconGithub = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="white" xmlns="http://www.w3.org/2000/svg">
    <path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>
  </svg>
)

const SPONSORS = [
  { id: 'tbank', name: 'Т-Банк',                    Logo: LogoTBank },
  { id: 'hse',   name: 'Высшая Школа Экономики',    Logo: LogoHSE   },
  { id: 'cu',    name: 'Центральный Университет',   Logo: LogoCU    },
]

const TICKER_ITEMS = [...SPONSORS, ...SPONSORS, ...SPONSORS, ...SPONSORS]

export default function Welcome({ onLogin }) {
  const [showAuth, setShowAuth] = useState(false)

  return (
    <div className="welcome">
      <div className="welcome-content">
        <div className="welcome-logo">
          <img src={logo} alt="T-Match" className="welcome-logo-img" />
        </div>
        <h1 className="welcome-title">T<span>-Match</span></h1>
        <p className="welcome-subtitle">Знакомства на основе реального образа жизни</p>

        {!showAuth ? (
          <button className="btn-start" onClick={() => setShowAuth(true)}>
            Начать
            <span className="btn-start-arrow">→</span>
          </button>
        ) : (
          <div className="auth-buttons">
            <p className="auth-label">Войти через</p>
            <div className="auth-options">
              <button className="auth-btn" onClick={loginWithYandex}>
                <span className="auth-icon auth-ya"><IconYandex /></span>
                Yandex ID
              </button>
              <button className="auth-btn" onClick={loginWithGoogle}>
                <span className="auth-icon auth-google"><IconGoogle /></span>
                Google
              </button>
              <button className="auth-btn" onClick={loginWithGithub}>
                <span className="auth-icon auth-gh"><IconGithub /></span>
                GitHub
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Sponsors ticker */}
      <div className="sponsors-section">
        <p className="sponsors-label">При поддержке</p>
        <div className="sponsors-ticker">
          <div className="sponsors-track">
            {TICKER_ITEMS.map(({ id, name, Logo }, i) => (
              <div className="sponsor-item" key={`${id}-${i}`}>
                <div className="sponsor-logo-badge"><Logo /></div>
                <span className="sponsor-name">{name}</span>
                <div className="sponsor-divider" />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
