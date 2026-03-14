import './Profile.css'

export default function Profile({ userProfile }) {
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
              <select className="safety-select">
                <option>Все пользователи</option>
                <option>Только по совместимости</option>
              </select>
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
