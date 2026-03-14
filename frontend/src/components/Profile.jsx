import { useState } from 'react'
import './Profile.css'

function CustomSelect({ options, value, onChange }) {
  const [open, setOpen] = useState(false)

  return (
    <div className={`custom-select ${open ? 'open' : ''}`}>
      <button className="custom-select-trigger" onClick={() => setOpen(o => !o)}>
        <span>{value}</span>
        <span className="custom-select-arrow">▾</span>
      </button>
      {open && (
        <>
          <div className="custom-select-backdrop" onClick={() => setOpen(false)} />
          <div className="custom-select-dropdown">
            {options.map(opt => (
              <div
                key={opt}
                className={`custom-select-option ${value === opt ? 'selected' : ''}`}
                onClick={() => { onChange(opt); setOpen(false) }}
              >
                {value === opt && <span className="custom-select-check">✓</span>}
                <span>{opt}</span>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}

export default function Profile({ userProfile }) {
  const [visibility, setVisibility] = useState('Все пользователи')

  if (!userProfile) return null

  return (
    <div className="profile-page">
      <div className="profile-card">
        <div className="profile-photo-section">
          {userProfile.photo ? (
            <img src={userProfile.photo} alt="Profile" className="profile-photo" />
          ) : (
            <div className="profile-photo-placeholder">
              {userProfile.name?.[0] || '?'}
            </div>
          )}
        </div>

        <h2 className="profile-name">{userProfile.name}, {userProfile.age}</h2>
        <p className="profile-city">{userProfile.city}</p>

        {userProfile.interests?.length > 0 && (
          <div className="profile-section">
            <h3>Интересы</h3>
            <div className="profile-interests">
              {userProfile.interests.map(i => (
                <span key={i} className="profile-tag">{i}</span>
              ))}
            </div>
          </div>
        )}

        <div className="profile-section">
          <h3>Настройки безопасности</h3>
          <div className="safety-options">
            <div className="safety-item">
              <span>Кто может видеть мой профиль</span>
              <CustomSelect
                options={['Все пользователи', 'Только по совместимости']}
                value={visibility}
                onChange={setVisibility}
              />
            </div>
            <div className="safety-item">
              <span>Показывать город</span>
              <label className="toggle">
                <input type="checkbox" defaultChecked />
                <span className="toggle-slider" />
              </label>
            </div>
            <div className="safety-item">
              <span>Показывать возраст</span>
              <label className="toggle">
                <input type="checkbox" defaultChecked />
                <span className="toggle-slider" />
              </label>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}