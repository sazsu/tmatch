import { useState } from 'react'
import './ReportModal.css'

const reportReasons = [
  'Неприемлемое фото',
  'Оскорбительное поведение',
  'Спам или мошенничество',
  'Фейковый профиль',
  'Другое',
]

export default function ReportModal({ profileName, onReport, onBlock, onClose }) {
  const [selectedReason, setSelectedReason] = useState('')
  const [customReason, setCustomReason] = useState('')

  const handleSubmit = () => {
    const reason = selectedReason === 'Другое' ? customReason : selectedReason
    if (reason) {
      onReport(reason)
    }
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={e => e.stopPropagation()}>
        <h3>Пожаловаться на {profileName}</h3>
        <p className="modal-subtitle">Выберите причину жалобы</p>

        <div className="report-reasons">
          {reportReasons.map(reason => (
            <label key={reason} className="report-reason">
              <input
                type="radio"
                name="reason"
                value={reason}
                checked={selectedReason === reason}
                onChange={() => setSelectedReason(reason)}
              />
              <span>{reason}</span>
            </label>
          ))}
        </div>

        {selectedReason === 'Другое' && (
          <textarea
            className="report-textarea"
            placeholder="Опишите причину..."
            value={customReason}
            onChange={e => setCustomReason(e.target.value)}
          />
        )}

        <div className="modal-actions">
          <button className="btn-outline" onClick={onClose}>Отмена</button>
          <button className="btn-block" onClick={onBlock}>Заблокировать</button>
          <button
            className="btn-yellow"
            disabled={!selectedReason || (selectedReason === 'Другое' && !customReason)}
            onClick={handleSubmit}
          >
            Отправить жалобу
          </button>
        </div>
      </div>
    </div>
  )
}
