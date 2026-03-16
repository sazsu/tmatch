import { useState } from 'react'
import { createPortal } from 'react-dom'
import './ReportModal.css'

// value соответствует ComplaintReason enum на бэкенде
const reportReasons = [
  { label: 'Неприемлемое фото',        value: 'inappropriate_photo' },
  { label: 'Оскорбительное поведение', value: 'offensive_behavior'  },
  { label: 'Спам или мошенничество',   value: 'spam'                },
  { label: 'Фейковый профиль',         value: 'fake_profile'        },
  { label: 'Другое',                   value: 'other'               },
]

function Modal({ profileName, onReport, onBlock, onClose }) {
  const [selectedValue, setSelectedValue] = useState('')
  const [customMessage, setCustomMessage] = useState('')

  const handleSubmit = () => {
    if (!selectedValue) return
    const message = selectedValue === 'other' ? customMessage : null
    onReport(selectedValue, message)
  }

  const canSubmit = selectedValue && (selectedValue !== 'other' || customMessage.trim())

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-sheet" onClick={e => e.stopPropagation()}>

        {/* Header */}
        <div className="modal-header">
          <div className="modal-drag-handle" />
          <button className="modal-close-btn" onClick={onClose} aria-label="Закрыть">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
        </div>

        {/* Flag icon */}
        <div className="modal-icon-wrap">
          <div className="modal-icon">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/>
              <line x1="4" y1="22" x2="4" y2="15" stroke="currentColor" strokeWidth="2" strokeLinecap="round" fill="none"/>
            </svg>
          </div>
        </div>

        <h3 className="modal-title">Пожаловаться</h3>
        <p className="modal-subtitle">На профиль <strong>{profileName}</strong></p>

        {/* Reasons */}
        <div className="report-reasons">
          {reportReasons.map(({ label, value }) => (
            <button
              key={value}
              className={`report-reason-btn ${selectedValue === value ? 'selected' : ''}`}
              onClick={() => setSelectedValue(value)}
            >
              <span className="reason-check">
                {selectedValue === value && (
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="20 6 9 17 4 12"/>
                  </svg>
                )}
              </span>
              {label}
            </button>
          ))}
        </div>

        {selectedValue === 'other' && (
          <textarea
            className="report-textarea"
            placeholder="Опишите причину..."
            value={customMessage}
            onChange={e => setCustomMessage(e.target.value)}
            autoFocus
          />
        )}

        {/* Actions */}
        <div className="modal-actions">
          {onBlock && (
            <button className="modal-btn modal-btn--block" onClick={onBlock}>
              Заблокировать
            </button>
          )}
          <button
            className="modal-btn modal-btn--submit"
            disabled={!canSubmit}
            onClick={handleSubmit}
          >
            Отправить жалобу
          </button>
        </div>

        <button className="modal-btn modal-btn--cancel" onClick={onClose}>
          Отмена
        </button>

      </div>
    </div>
  )
}

export default function ReportModal(props) {
  return createPortal(<Modal {...props} />, document.body)
}
