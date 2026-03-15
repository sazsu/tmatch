import { useState } from 'react'
import './ReportModal.css'

// value соответствует ComplaintReason enum на бэкенде
const reportReasons = [
  { label: 'Неприемлемое фото',       value: 'inappropriate_photo' },
  { label: 'Оскорбительное поведение', value: 'offensive_behavior' },
  { label: 'Спам или мошенничество',  value: 'spam' },
  { label: 'Фейковый профиль',        value: 'fake_profile' },
  { label: 'Другое',                  value: 'other' },
]

export default function ReportModal({ profileName, onReport, onBlock = null, onClose }) {
  const [selectedValue, setSelectedValue] = useState('')
  const [customMessage, setCustomMessage] = useState('')

  const handleSubmit = () => {
    if (!selectedValue) return
    // для reason=other бэкенд требует message
    const message = selectedValue === 'other' ? customMessage : null
    onReport(selectedValue, message)
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={e => e.stopPropagation()}>
        <h3>Пожаловаться на {profileName}</h3>
        <p className="modal-subtitle">Выберите причину жалобы</p>

        <div className="report-reasons">
          {reportReasons.map(({ label, value }) => (
            <label key={value} className="report-reason">
              <input
                type="radio"
                name="reason"
                value={value}
                checked={selectedValue === value}
                onChange={() => setSelectedValue(value)}
              />
              <span>{label}</span>
            </label>
          ))}
        </div>

        {selectedValue === 'other' && (
          <textarea
            className="report-textarea"
            placeholder="Опишите причину..."
            value={customMessage}
            onChange={e => setCustomMessage(e.target.value)}
          />
        )}

        <div className="modal-actions">
          <button className="btn-outline" onClick={onClose}>Отмена</button>
          {onBlock && <button className="btn-block" onClick={onBlock}>Заблокировать</button>}
          <button
            className="btn-yellow"
            disabled={!selectedValue || (selectedValue === 'other' && !customMessage)}
            onClick={handleSubmit}
          >
            Отправить жалобу
          </button>
        </div>
      </div>
    </div>
  )
}
