import { useState, useEffect } from 'react'
import { mockMatches } from '../data/mockData'
import ReportModal from './ReportModal'
import './Chat.css'

export default function Chat({ matches, onBlock, onReport }) {
  const allMatches = [...mockMatches, ...matches]
  const [selectedId, setSelectedId] = useState(allMatches[0]?.id || null)
  const [messageInputs, setMessageInputs] = useState({})
  const [chatMessages, setChatMessages] = useState(() => {
    const initial = {}
    allMatches.forEach(m => {
      initial[m.id] = m.messages || []
    })
    return initial
  })
  const [showReport, setShowReport] = useState(false)

  // Initialize chatMessages for newly added matches
  useEffect(() => {
    setChatMessages(prev => {
      const updated = { ...prev }
      allMatches.forEach(m => {
        if (!(m.id in updated)) {
          updated[m.id] = m.messages || []
        }
      })
      return updated
    })
  }, [matches])

  const selected = allMatches.find(m => m.id === selectedId)

  const sendMessage = () => {
    const text = messageInputs[selectedId]?.trim()
    if (!text || !selectedId) return

    setChatMessages(prev => ({
      ...prev,
      [selectedId]: [
        ...(prev[selectedId] || []),
        {
          id: Date.now(),
          from: 'me',
          text,
          time: new Date().toLocaleTimeString('ru', { hour: '2-digit', minute: '2-digit' }),
        },
      ],
    }))
    setMessageInputs(prev => ({ ...prev, [selectedId]: '' }))
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  if (allMatches.length === 0) {
    return (
      <div className="matches-empty">
        <div className="empty-icon">💬</div>
        <h2>Пока нет мэтчей</h2>
        <p>Когда вы совпадете с кем-то, здесь появится чат</p>
      </div>
    )
  }

  return (
    <div className="chat-container">
      <div className="chat-sidebar">
        <div className="chat-sidebar-header">
          <h2>Мои <span className="accent-text">мэтчи</span></h2>
          <span className="match-count">МЭТЧИ: {allMatches.length}</span>
        </div>

        <div className="chat-list">
          {allMatches.map(match => (
            <div
              key={match.id}
              className={`chat-item ${selectedId === match.id ? 'active' : ''}`}
              onClick={() => setSelectedId(match.id)}
            >
              <div className="chat-item-avatar">
                <img src={match.photo} alt={match.name} />
              </div>
              <div className="chat-item-info">
                <span className="chat-item-name">{match.name}</span>
                <span className="chat-item-preview">
                  {(chatMessages[match.id] || []).slice(-1)[0]?.text || match.lastMessage || 'Начните общение!'}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="chat-main">
        {selected ? (
          <>
            <div className="chat-header">
              <div className="chat-header-info">
                <strong>{selected.name}</strong>
              </div>
              <div className="chat-header-actions">
                <button className="chat-action-btn" onClick={() => setShowReport(true)}>
                  ⚑ Пожаловаться
                </button>
              </div>
            </div>

            <div className="chat-messages">
              {(chatMessages[selected.id] || []).map(msg => (
                <div key={msg.id} className={`message ${msg.from === 'me' ? 'message-me' : 'message-them'}`}>
                  <div className="message-bubble">
                    <p>{msg.text}</p>
                    <span className="message-time">{msg.time}</span>
                  </div>
                </div>
              ))}
            </div>

            <div className="chat-input-area">
              <input
                type="text"
                placeholder="Написать сообщение..."
                value={messageInputs[selectedId] || ''}
                onChange={e => setMessageInputs(prev => ({ ...prev, [selectedId]: e.target.value }))}
                onKeyDown={handleKeyDown}
                className="chat-input"
              />
              <button className="chat-send-btn" onClick={sendMessage}>→</button>
            </div>
          </>
        ) : (
          <div className="chat-placeholder">
            <p>Выберите чат</p>
          </div>
        )}
      </div>

      {showReport && selected && (
        <ReportModal
          profileName={selected.name}
          onReport={(reason) => {
            onReport(selected.id, reason)
            onBlock(selected.id)
            setShowReport(false)
            setSelectedId(null)
          }}
          onBlock={() => {
            onBlock(selected.id)
            setShowReport(false)
            setSelectedId(null)
          }}
          onClose={() => setShowReport(false)}
        />
      )}
    </div>
  )
}
