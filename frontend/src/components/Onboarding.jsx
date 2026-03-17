import { useState } from 'react'
import { interestOptions } from '../data/mockData'
import { updateUser, uploadLogo } from '../services/api'
import './Onboarding.css'

export default function Onboarding({ onComplete }) {
  const [step, setStep] = useState(1)
  const [name, setName] = useState('')
  const [age, setAge] = useState('')
  const [city, setCity] = useState('Москва')
  const [gender, setGender] = useState('')
  const [photo, setPhoto] = useState(null)
  const [photoPreview, setPhotoPreview] = useState(null)
  const [interests, setInterests] = useState([])
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState(null)

  const ALLOWED_TYPES = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']

  const handlePhotoChange = (e) => {
    const file = e.target.files[0]
    if (!file) return
    if (!ALLOWED_TYPES.includes(file.type)) {
      setError('Допустимые форматы: JPEG, PNG, WebP')
      e.target.value = ''
      return
    }
    setError(null)
    setPhoto(file)
    setPhotoPreview(URL.createObjectURL(file))
  }

  const toggleInterest = (interest) => {
    setInterests(prev =>
      prev.includes(interest)
        ? prev.filter(i => i !== interest)
        : [...prev, interest]
    )
  }

  const handleComplete = async () => {
    setSaving(true)
    setError(null)

    const saved = await updateUser({ fullname: name, age, city, gender: gender || null, interests })
    if (!saved) {
      setError('Не удалось сохранить данные. Попробуйте ещё раз.')
      setSaving(false)
      return
    }

    let photoUrl = photoPreview
    if (photo) {
      const result = await uploadLogo(photo)
      if (result?.logo_url) {
        photoUrl = result.logo_url
      }
    }

    setSaving(false)
    onComplete({ name, age, city, photo: photoUrl, interests, email: null, gender: gender || null })
  }

  const ageNum = Number(age)
  const canProceedStep1 = name.trim().length > 0 && age !== '' && ageNum >= 16 && ageNum <= 99 && city.trim().length > 0
  const canProceedStep2 = photoPreview !== null
  const canProceedStep3 = interests.length > 0

  return (
    <div className="onboarding">
      <div className="onboarding-header">
        <span className="onboarding-title">Создание </span>
        <span className="onboarding-title-accent">профиля</span>
      </div>

      <div className="onboarding-card">
        <div className="step-indicators">
          <div className={`step-line ${step >= 1 ? 'active' : ''}`} />
          <div className={`step-line ${step >= 2 ? 'active' : ''}`} />
          <div className={`step-line ${step >= 3 ? 'active' : ''}`} />
        </div>

        {step === 1 && (
          <div className="step-content">
            <h2>Расскажите о себе</h2>
            <p className="step-subtitle">Минимальный профиль для начала</p>

            <div className="form-group">
              <label className="form-label">ИМЯ</label>
              <input
                type="text"
                placeholder="Ваше имя"
                value={name}
                onChange={e => setName(e.target.value)}
                maxLength={60}
                className="form-input"
              />
            </div>

            <div className="form-group">
              <label className="form-label">ВОЗРАСТ</label>
              <input
                type="text"
                inputMode="numeric"
                value={age}
                onChange={e => {
                  const raw = e.target.value.replace(/\D/g, '')
                  if (raw === '') { setAge(''); return }
                  const n = Math.min(Number(raw), 99)
                  setAge(String(n))
                }}
                placeholder="от 16 до 99"
                className="form-input"
              />
            </div>

            <div className="form-group">
              <label className="form-label">ГОРОД</label>
              <input
                type="text"
                placeholder="Москва"
                value={city}
                onChange={e => setCity(e.target.value)}
                maxLength={60}
                className="form-input"
              />
            </div>

            <div className="form-group">
              <label className="form-label">ПОЛ</label>
              <div className="gender-select">
                {[{ value: 'male', label: 'Мужской' }, { value: 'female', label: 'Женский' }].map(({ value, label }) => (
                  <label key={value} className={`gender-option ${gender === value ? 'selected' : ''}`}>
                    <input
                      type="radio"
                      name="gender"
                      value={value}
                      checked={gender === value}
                      onChange={() => setGender(value)}
                    />
                    <span>{label}</span>
                  </label>
                ))}
              </div>
            </div>

            <div className="step-buttons">
              <button
                className="btn-yellow"
                disabled={!canProceedStep1}
                onClick={() => setStep(2)}
              >
                Далее →
              </button>
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="step-content">
            <h2>Добавьте фото</h2>
            <p className="step-subtitle">Обязательное требование: без фото профиль не активируется</p>

            <div
              className="photo-upload"
              onClick={() => document.getElementById('photo-input').click()}
            >
              {photoPreview ? (
                <img src={photoPreview} alt="Preview" className="photo-preview" />
              ) : (
                <>
                  <div className="photo-icon"><svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg></div>
                  <p>Нажмите или перетащите фото</p>
                  <p className="photo-hint">JPG, PNG, до 10 МБ</p>
                </>
              )}
              <input
                id="photo-input"
                type="file"
                accept="image/*"
                onChange={handlePhotoChange}
                style={{ display: 'none' }}
              />
            </div>

            <div className="step-buttons">
              <button className="btn-outline" onClick={() => setStep(1)}>
                ← Назад
              </button>
              <button
                className="btn-yellow"
                disabled={!canProceedStep2}
                onClick={() => setStep(3)}
              >
                Далее →
              </button>
            </div>
          </div>
        )}

        {step === 3 && (
          <div className="step-content">
            <h2>Что вам интересно?</h2>
            <p className="step-subtitle">Поможет уточнить рекомендации</p>

            <div className="interests-grid">
              {interestOptions.map(interest => (
                <button
                  key={interest}
                  className={`interest-tag ${interests.includes(interest) ? 'selected' : ''}`}
                  onClick={() => toggleInterest(interest)}
                >
                  {interest}
                </button>
              ))}
            </div>

            {error && <p className="onboarding-error">{error}</p>}

            <div className="step-buttons">
              <button className="btn-outline" onClick={() => setStep(2)}>
                ← Назад
              </button>
              <button
                className="btn-yellow"
                disabled={!canProceedStep3 || saving}
                onClick={handleComplete}
              >
                {saving ? 'Сохранение...' : 'Начать →'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
