import { useState, useRef } from 'react'
import { uploadLogo, updateUser, getCurrentUser } from '../services/api'
import { interestOptions } from '../data/mockData'
import './Profile.css'

const GENDER_LABEL = { male: 'Мужской', female: 'Женский' }

export default function Profile({ userProfile, onLogout, onProfileUpdate }) {
  const [photo, setPhoto] = useState(userProfile?.photo || null)
  const [uploading, setUploading] = useState(false)
  const fileInputRef = useRef(null)
  const txFileInputRef = useRef(null)

  // Edit mode state
  const [editing, setEditing] = useState(false)
  const [saving, setSaving] = useState(false)
  const [saveError, setSaveError] = useState(null)
  const [editName, setEditName] = useState(userProfile?.name || '')
  const [editAge, setEditAge] = useState(userProfile?.age || '')
  const [editCity, setEditCity] = useState(userProfile?.city || '')
  const [editGender, setEditGender] = useState(userProfile?.gender || '')
  const [editInterests, setEditInterests] = useState(userProfile?.interests || [])

  if (!userProfile) return null

  // ── Avatar upload ────────────────────────────────────────────────────────
  const ALLOWED_TYPES = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']

  const handleAvatarChange = async (e) => {
    const file = e.target.files[0]
    if (!file) return
    if (!ALLOWED_TYPES.includes(file.type)) {
      setSaveError('Допустимые форматы: JPEG, PNG, WebP')
      e.target.value = ''
      return
    }
    setPhoto(URL.createObjectURL(file))  // сразу показываем превью
    setUploading(true)
    setSaveError(null)
    const ok = await uploadLogo(file)
    if (ok) {
      // backend возвращает result: null, presigned URL только через GET /users/me
      const user = await getCurrentUser()
      if (user?.logo_url) {
        setPhoto(user.logo_url)
        onProfileUpdate?.({ ...userProfile, photo: user.logo_url })
      }
    }
    setUploading(false)
    e.target.value = ''
  }

  // ── Edit mode ────────────────────────────────────────────────────────────
  const handleEditOpen = () => {
    setEditName(userProfile.name || '')
    setEditAge(userProfile.age || '')
    setEditCity(userProfile.city || '')
    setEditGender(userProfile.gender || '')
    setEditInterests(userProfile.interests || [])
    setSaveError(null)
    setEditing(true)
  }

  const handleEditCancel = () => {
    setEditing(false)
    setSaveError(null)
  }

  const toggleInterest = (interest) => {
    setEditInterests(prev =>
      prev.includes(interest) ? prev.filter(i => i !== interest) : [...prev, interest]
    )
  }

  const handleSave = async () => {
    if (!editName.trim()) return
    setSaving(true)
    setSaveError(null)

    const ok = await updateUser({
      fullname: editName.trim(),
      age: editAge ? Number(editAge) : null,
      city: editCity.trim() || null,
      gender: editGender || null,
      interests: editInterests,
    })

    setSaving(false)
    if (!ok) {
      setSaveError('Не удалось сохранить. Попробуйте ещё раз.')
      return
    }

    onProfileUpdate?.({
      ...userProfile,
      name: editName.trim(),
      age: editAge ? Number(editAge) : null,
      city: editCity.trim() || null,
      gender: editGender || null,
      interests: editInterests,
    })
    setEditing(false)
  }

  // ── Info rows (view mode) ────────────────────────────────────────────────
  const infoRows = [
    { label: 'Email', value: userProfile.email, editable: false },
    { label: 'Возраст', value: userProfile.age, editable: true },
    { label: 'Город', value: userProfile.city, editable: true },
    { label: 'Пол', value: userProfile.gender ? GENDER_LABEL[userProfile.gender] || userProfile.gender : null, editable: false },
  ].filter(r => r.value)

  return (
    <div className="profile-page">
      <div className="profile-card">

        {/* Avatar */}
        <div className="profile-photo-section">
          <div className="profile-avatar-wrap" onClick={() => fileInputRef.current?.click()} title="Изменить фото">
            {photo ? (
              <img src={photo} alt="Profile" className="profile-photo" />
            ) : (
              <div className="profile-photo-placeholder">
                {userProfile.name?.[0] || '?'}
              </div>
            )}
            <div className={`profile-avatar-overlay ${uploading ? 'uploading' : ''}`}>
              {uploading ? '...' : <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>}
            </div>
          </div>
          <input ref={fileInputRef} type="file" accept="image/*" onChange={handleAvatarChange} style={{ display: 'none' }} />
        </div>

        {/* Name */}
        <div className="profile-name-row">
          {editing ? (
            <input
              className="profile-edit-input profile-edit-name"
              value={editName}
              onChange={e => setEditName(e.target.value)}
              placeholder="Имя"
            />
          ) : (
            <h2 className="profile-name">{userProfile.name}</h2>
          )}
        </div>

        {/* ── VIEW MODE ── */}
        {!editing && (
          <>
            {infoRows.length > 0 && (
              <div className="profile-section">
                <div className="profile-info-list">
                  {infoRows.map(row => (
                    <div key={row.label} className="profile-info-row">
                      <span className="profile-info-label">{row.label}</span>
                      <span className="profile-info-value">{row.value}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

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
          </>
        )}

        {/* ── EDIT MODE ── */}
        {editing && (
          <>
            <div className="profile-section">
              <div className="profile-edit-fields">
                <div className="profile-edit-field">
                  <label className="profile-edit-label">Возраст</label>
                  <input
                    className="profile-edit-input"
                    type="number"
                    value={editAge}
                    onChange={e => setEditAge(e.target.value)}
                    min="18" max="100"
                    placeholder="—"
                  />
                </div>
                <div className="profile-edit-field">
                  <label className="profile-edit-label">Город</label>
                  <input
                    className="profile-edit-input"
                    value={editCity}
                    onChange={e => setEditCity(e.target.value)}
                    placeholder="—"
                  />
                </div>
              </div>
            </div>

            <div className="profile-section">
              <div className="profile-edit-field">
                <label className="profile-edit-label">Пол</label>
                <div className="profile-gender-select">
                  {[{ value: 'male', label: 'Мужской' }, { value: 'female', label: 'Женский' }].map(({ value, label }) => (
                    <label key={value} className={`profile-gender-option ${editGender === value ? 'selected' : ''}`}>
                      <input
                        type="radio"
                        name="gender"
                        value={value}
                        checked={editGender === value}
                        onChange={() => setEditGender(value)}
                      />
                      <span>{label}</span>
                    </label>
                  ))}
                  {editGender && (
                    <button
                      type="button"
                      className="profile-gender-clear"
                      onClick={() => setEditGender('')}
                    >
                      ✕
                    </button>
                  )}
                </div>
              </div>
            </div>

            <div className="profile-section">
              <h3>Интересы</h3>
              <div className="profile-interests-edit">
                {interestOptions.map(interest => (
                  <button
                    key={interest}
                    className={`profile-interest-toggle ${editInterests.includes(interest) ? 'selected' : ''}`}
                    onClick={() => toggleInterest(interest)}
                    type="button"
                  >
                    {interest}
                  </button>
                ))}
              </div>
            </div>

            {saveError && <p className="profile-save-error">{saveError}</p>}

            <div className="profile-section profile-edit-actions">
              <button className="profile-save-btn" onClick={handleSave} disabled={saving || !editName.trim()}>
                {saving ? 'Сохранение...' : 'Сохранить изменения'}
              </button>
              <button className="profile-cancel-btn" onClick={handleEditCancel} disabled={saving}>
                Отмена
              </button>
            </div>
          </>
        )}

        {/* Edit / Logout (view mode only) */}
        {!editing && (
          <div className="profile-section profile-bottom-actions">
            <div className="profile-actions-row">
              <button className="profile-save-btn" onClick={handleEditOpen}>
                Редактировать профиль
              </button>
              <button
                className="profile-upload-tx-btn"
                onClick={() => txFileInputRef.current?.click()}
                title="Загрузить транзакции"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none"
                  stroke="currentColor" strokeWidth="2"
                  strokeLinecap="round" strokeLinejoin="round">
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                  <polyline points="17 8 12 3 7 8"/>
                  <line x1="12" y1="3" x2="12" y2="15"/>
                </svg>
              </button>
            </div>
            <input
              ref={txFileInputRef}
              type="file"
              accept=".csv,.xlsx,.xls,.json,.txt"
              style={{ display: 'none' }}
            />
            <button className="profile-logout-btn" onClick={onLogout}>
              Выйти из профиля
            </button>
          </div>
        )}

      </div>
    </div>
  )
}
