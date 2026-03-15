import { useState, useEffect, useRef } from 'react'
import { getMessages, sendMessage as apiSendMessage, subscribeToChat } from '../services/api'
import ReportModal from './ReportModal'
import './Chat.css'

export default function Chat({ chats, currentUserId, onBlock, onReport }) {
  const allChats = chats || []

  const [selectedChatId, setSelectedChatId] = useState(null)
  const [messageInput, setMessageInput]     = useState('')
  const [chatMessages, setChatMessages]     = useState({})
  const [showReport, setShowReport]         = useState(false)
  const messagesEndRef = useRef(null)
  const sseRef         = useRef(null)

  // Автовыбор первого чата
  useEffect(() => {
    if (allChats.length > 0 && !selectedChatId) {
      setSelectedChatId(allChats[0].id)
    }
  }, [allChats])

  // Загрузка сообщений + SSE при смене чата
  useEffect(() => {
    if (!selectedChatId) return

    getMessages(selectedChatId).then(msgs => {
      setChatMessages(prev => ({ ...prev, [selectedChatId]: msgs || [] }))
    })

    // Закрываем предыдущее SSE-соединение
    if (sseRef.current) sseRef.current.close()

    sseRef.current = subscribeToChat(selectedChatId, (msg) => {
      setChatMessages(prev => {
        const existing = prev[selectedChatId] || []
        // деdup по реальному id
        if (existing.some(m => String(m.id) === String(msg.id))) return prev
        // если есть оптимистичный плейсхолдер — заменяем его вместо добавления нового
        const optIdx = existing.findIndex(m => String(m.id).startsWith('opt-'))
        if (optIdx !== -1) {
          const updated = [...existing]
          updated[optIdx] = msg
          return { ...prev, [selectedChatId]: updated }
        }
        return { ...prev, [selectedChatId]: [...existing, msg] }
      })
    })

    return () => {
      if (sseRef.current) { sseRef.current.close(); sseRef.current = null }
    }
  }, [selectedChatId])

  // Скролл вниз при новых сообщениях
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [chatMessages, selectedChatId])

  const selectedChat = allChats.find(c => String(c.id) === String(selectedChatId))

  const sendMsg = () => {
    const text = messageInput.trim()
    if (!text || !selectedChatId) return

    // Оптимистичное добавление
    const optimistic = {
      id:         `opt-${Date.now()}`,
      owner_id:   currentUserId,
      content:    text,
      created_at: new Date().toISOString(),
    }
    setChatMessages(prev => ({
      ...prev,
      [selectedChatId]: [...(prev[selectedChatId] || []), optimistic],
    }))
    setMessageInput('')

    apiSendMessage(selectedChatId, text)
      .catch(() => {
        // при ошибке убираем оптимистичный плейсхолдер
        setChatMessages(prev => ({
          ...prev,
          [selectedChatId]: (prev[selectedChatId] || []).filter(
            m => !String(m.id).startsWith('opt-')
          ),
        }))
      })
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMsg()
    }
  }

  if (allChats.length === 0) {
    return (
      <div className="matches-empty">
        <div className="empty-icon">💬</div>
        <h2>Пока нет мэтчей</h2>
        <p>Когда вы совпадёте с кем-то, здесь появится чат</p>
      </div>
    )
  }

  const msgs = chatMessages[selectedChatId] || []

  return (
    <div className="chat-container">
      <div className="chat-sidebar">
        <div className="chat-sidebar-header">
          <h2>Мои <span className="accent-text">мэтчи</span></h2>
          <span className="match-count">МЭТЧИ: {allChats.length}</span>
        </div>

        <div className="chat-list">
          {allChats.map(chat => {
            const photo = chat.partnerPhoto
              || `https://api.dicebear.com/7.x/avataaars/svg?seed=${chat.partnerId}&backgroundColor=b6e3f4`
            const lastMsg = (chatMessages[chat.id] || []).slice(-1)[0]?.content || 'Начните общение!'
            return (
              <div
                key={chat.id}
                className={`chat-item ${String(selectedChatId) === String(chat.id) ? 'active' : ''}`}
                onClick={() => setSelectedChatId(chat.id)}
              >
                <div className="chat-item-avatar">
                  <img src={photo} alt={chat.partnerName} />
                </div>
                <div className="chat-item-info">
                  <span className="chat-item-name">{chat.partnerName}</span>
                  <span className="chat-item-preview">{lastMsg}</span>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      <div className="chat-main">
        {selectedChat ? (
          <>
            <div className="chat-header">
              <div className="chat-header-info">
                <strong>{selectedChat.partnerName}</strong>
              </div>
              <div className="chat-header-actions">
                <button className="chat-action-btn" onClick={() => setShowReport(true)}>
                  ⚑ Пожаловаться
                </button>
              </div>
            </div>

            <div className="chat-messages">
              {msgs.map((msg, idx) => {
                const isMe = String(msg.owner_id) === String(currentUserId)
                return (
                  <div key={msg.id || idx} className={`message ${isMe ? 'message-me' : 'message-them'}`}>
                    <div className="message-bubble">
                      <p>{msg.content}</p>
                      <span className="message-time">
                        {msg.created_at
                          ? new Date(msg.created_at).toLocaleTimeString('ru', { hour: '2-digit', minute: '2-digit' })
                          : ''}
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
              <button className="chat-send-btn" onClick={sendMsg}>→</button>
            </div>
          </>
        ) : (
          <div className="chat-placeholder">
            <p>Выберите чат</p>
          </div>
        )}
      </div>

      {showReport && selectedChat && (
        <ReportModal
          profileName={selectedChat.partnerName}
          onReport={(reason, message) => {
            onReport(selectedChat.partnerId, reason, message)
            setShowReport(false)
            setSelectedChatId(null)
          }}
          onBlock={() => {
            onBlock(selectedChat.partnerId)
            setShowReport(false)
            setSelectedChatId(null)
          }}
          onClose={() => setShowReport(false)}
        />
      )}
    </div>
  )
}
