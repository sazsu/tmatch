import { useState, useEffect, useRef } from 'react'
import { getMessages, sendMessage as apiSendMessage } from '../services/api'
import ReportModal from './ReportModal'
import './Chat.css'

export default function Chat({ matches, apiChats, currentUserId, onBlock, onReport }) {
  const allMatches = matches || []
  const allApiChats = apiChats || []

  const [selectedMatchId, setSelectedMatchId] = useState(null)
  const [selectedChatId, setSelectedChatId] = useState(null)
  const [messageInput, setMessageInput] = useState('')
  const [chatMessages, setChatMessages] = useState({})
  const [showReport, setShowReport] = useState(false)
  const messagesEndRef = useRef(null)

  useEffect(() => {
    if (allMatches.length > 0 && !selectedMatchId && !selectedChatId) {
      setSelectedMatchId(allMatches[0].id)
    }
  }, [allMatches])

  useEffect(() => {
    if (selectedChatId) {
      getMessages(selectedChatId).then(msgs => {
        setChatMessages(prev => ({ ...prev, [selectedChatId]: msgs || [] }))
      })
    }
  }, [selectedChatId])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [chatMessages, selectedMatchId, selectedChatId])

  const selectedMatch = selectedMatchId ? allMatches.find(m => m.id === selectedMatchId) : null

  const sendMessageLocal = () => {
    const text = messageInput.trim()
    if (!text) return

    if (selectedChatId) {
      apiSendMessage(selectedChatId, text).then(() => {
        getMessages(selectedChatId).then(msgs => {
          setChatMessages(prev => ({ ...prev, [selectedChatId]: msgs || [] }))
        })
      })
    } else if (selectedMatchId) {
      setChatMessages(prev => ({
        ...prev,
        [selectedMatchId]: [
          ...(prev[selectedMatchId] || []),
          {
            id: Date.now(),
            owner_id: currentUserId,
            content: text,
            created_at: new Date().toISOString(),
          },
        ],
      }))
    }
    setMessageInput('')
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessageLocal()
    }
  }

  const totalCount = allMatches.length + allApiChats.length

  if (totalCount === 0) {
    return (
      <div className="matches-empty">
        <div className="empty-icon">💬</div>
        <h2>Пока нет мэтчей</h2>
        <p>Когда вы совпадете с кем-то, здесь появится чат</p>
      </div>
    )
  }

  const activeKey = selectedChatId || selectedMatchId
  const msgs = chatMessages[activeKey] || []

  return (
    <div className="chat-container">
      <div className="chat-sidebar">
        <div className="chat-sidebar-header">
          <h2>Мои <span className="accent-text">мэтчи</span></h2>
          <span className="match-count">МЭТЧИ: {totalCount}</span>
        </div>

        <div className="chat-list">
          {allMatches.map(match => (
            <div
              key={match.id}
              className={`chat-item ${selectedMatchId === match.id && !selectedChatId ? 'active' : ''}`}
              onClick={() => { setSelectedMatchId(match.id); setSelectedChatId(null) }}
            >
              <div className="chat-item-avatar">
                <img src={match.photo} alt={match.name} />
              </div>
              <div className="chat-item-info">
                <span className="chat-item-name">{match.name}</span>
                <span className="chat-item-preview">
                  {(chatMessages[match.id] || []).slice(-1)[0]?.content || 'Начните общение!'}
                </span>
              </div>
            </div>
          ))}
          {allApiChats.map(chat => (
            <div
              key={chat.id}
              className={`chat-item ${selectedChatId === chat.id ? 'active' : ''}`}
              onClick={() => { setSelectedChatId(chat.id); setSelectedMatchId(null) }}
            >
              <div className="chat-item-avatar">
                <div style={{ width: 40, height: 40, background: '#eee', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 18 }}>💬</div>
              </div>
              <div className="chat-item-info">
                <span className="chat-item-name">Чат</span>
                <span className="chat-item-preview">
                  {(chatMessages[chat.id] || []).slice(-1)[0]?.content || 'Открыть чат'}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="chat-main">
        {(selectedMatch || selectedChatId) ? (
          <>
            <div className="chat-header">
              <div className="chat-header-info">
                <strong>{selectedMatch ? selectedMatch.name : 'Чат'}</strong>
              </div>
              <div className="chat-header-actions">
                <button className="chat-action-btn" onClick={() => setShowReport(true)}>
                  ⚑ Пожаловаться
                </button>
              </div>
            </div>

            <div className="chat-messages">
              {msgs.map((msg, idx) => {
                const isMe = msg.owner_id === currentUserId || msg.from === 'me'
                return (
                  <div key={msg.id || idx} className={`message ${isMe ? 'message-me' : 'message-them'}`}>
                    <div className="message-bubble">
                      <p>{msg.content || msg.text}</p>
                      <span className="message-time">
                        {msg.created_at
                          ? new Date(msg.created_at).toLocaleTimeString('ru', { hour: '2-digit', minute: '2-digit' })
                          : msg.time || ''}
                      </span>
                    </div>
                  </div>
                )
              })}
              <div ref={messagesEndRef} />
            </div>

            <div className="chat-input-area">
              <input
                type="text"
                placeholder="Написать сообщение..."
                value={messageInput}
                onChange={e => setMessageInput(e.target.value)}
                onKeyDown={handleKeyDown}
                className="chat-input"
              />
              <button className="chat-send-btn" onClick={sendMessageLocal}>→</button>
            </div>
          </>
        ) : (
          <div className="chat-placeholder">
            <p>Выберите чат</p>
          </div>
        )}
      </div>

      {showReport && (selectedMatch || selectedChatId) && (
        <ReportModal
          profileName={selectedMatch ? selectedMatch.name : 'пользователь'}
          onReport={(reason, message) => {
            if (selectedMatch) onReport(selectedMatch.id, reason, message)
            setShowReport(false)
            setSelectedMatchId(null)
            setSelectedChatId(null)
          }}
          onBlock={() => {
            if (selectedMatch) onBlock(selectedMatch.id)
            setShowReport(false)
            setSelectedMatchId(null)
            setSelectedChatId(null)
          }}
          onClose={() => setShowReport(false)}
        />
      )}
    </div>
  )
}
