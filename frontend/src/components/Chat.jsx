import { useState, useEffect, useRef } from 'react'
import { getMessages, sendMessage as apiSendMessage, subscribeToChat,
         proposeDatePlan, getDatePlan } from '../services/api'
import ReportModal   from './ReportModal'
import DatePlanModal, { MOCK_PLAN } from './DatePlanModal'
import './Chat.css'

// TODO: remove MOCK_MODE once backend /date-plan endpoint is live
const MOCK_MODE = true

export default function Chat({ chats, currentUserId, onBlock, onReport }) {
  const allChats = chats || []

  const [selectedChatId, setSelectedChatId] = useState(null)
  const [messageInput, setMessageInput]     = useState('')
  const [chatMessages, setChatMessages]     = useState({})
  const [showReport, setShowReport]         = useState(false)
  const [datePlanStates, setDatePlanStates] = useState({})
  const [showPlanModal, setShowPlanModal]   = useState(false)
  const [proposing, setProposing]           = useState(false)
  const messagesEndRef = useRef(null)
  const sseRef         = useRef(null)

  // Auto-select first chat (desktop only — mobile shows list first)
  useEffect(() => {
    if (allChats.length > 0 && !selectedChatId && window.innerWidth > 767) {
      setSelectedChatId(allChats[0].id)
    }
  }, [allChats])

  // Load messages + date plan state + SSE on chat change
  useEffect(() => {
    if (!selectedChatId) return

    getMessages(selectedChatId).then(msgs => {
      setChatMessages(prev => ({ ...prev, [selectedChatId]: msgs || [] }))
    })

    getDatePlan(selectedChatId).then(state => {
      if (state) setDatePlanStates(prev => ({ ...prev, [selectedChatId]: state }))
    })

    if (sseRef.current) sseRef.current.close()

    sseRef.current = subscribeToChat(selectedChatId, (event) => {
      // Date plan events
      if (event.type === 'date_plan_ready') {
        setDatePlanStates(prev => ({
          ...prev,
          [selectedChatId]: { status: 'ready', proposed_by: [], plan: event.plan },
        }))
        return
      }
      if (event.type === 'date_plan_proposed') {
        setDatePlanStates(prev => ({
          ...prev,
          [selectedChatId]: {
            status: 'pending',
            proposed_by: event.proposed_by || [],
            plan: null,
          },
        }))
        return
      }
      // Regular chat message
      setChatMessages(prev => {
        const existing = prev[selectedChatId] || []
        if (existing.some(m => String(m.id) === String(event.id))) return prev
        const optIdx = existing.findIndex(m => String(m.id).startsWith('opt-'))
        if (optIdx !== -1) {
          const updated = [...existing]
          updated[optIdx] = event
          return { ...prev, [selectedChatId]: updated }
        }
        return { ...prev, [selectedChatId]: [...existing, event] }
      })
    })

    return () => {
      if (sseRef.current) { sseRef.current.close(); sseRef.current = null }
    }
  }, [selectedChatId])

  // Scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [chatMessages, selectedChatId])

  const selectedChat = allChats.find(c => String(c.id) === String(selectedChatId))

  const sendMsg = () => {
    const text = messageInput.trim()
    if (!text || !selectedChatId) return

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

    apiSendMessage(selectedChatId, text).catch(() => {
      setChatMessages(prev => ({
        ...prev,
        [selectedChatId]: (prev[selectedChatId] || []).filter(
          m => !String(m.id).startsWith('opt-')
        ),
      }))
    })
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMsg() }
  }

  const handleProposeDatePlan = async () => {
    if (proposing) return
    setProposing(true)
    try {
      const result = await proposeDatePlan(selectedChatId)
      if (result) {
        setDatePlanStates(prev => ({ ...prev, [selectedChatId]: result }))
        if (result.status === 'ready') setShowPlanModal(true)
      }
    } finally {
      setProposing(false)
    }
  }

  if (allChats.length === 0) {
    return (
      <div className="matches-empty">
        <div className="empty-icon"><svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#ccc" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg></div>
        <h2>Пока нет мэтчей</h2>
        <p>Когда вы совпадёте с кем-то, здесь появится чат</p>
      </div>
    )
  }

  const msgs     = chatMessages[selectedChatId] || []
  const dpState  = datePlanStates[selectedChatId]
  const dpStatus = dpState?.status
  const isReady        = dpStatus === 'ready'
  const iProposed      = dpState?.proposed_by?.includes(String(currentUserId))
  const partnerWaiting = dpStatus === 'pending' &&
    dpState?.proposed_by?.some(id => String(id) !== String(currentUserId))

  const effectiveReady = MOCK_MODE || isReady
  const effectivePlan  = MOCK_MODE ? MOCK_PLAN : dpState?.plan

  const dpBtnLabel = effectiveReady ? 'Открыть план' : proposing ? '...' : iProposed && !isReady ? 'Ожидаем...' : partnerWaiting ? 'Принять встречу' : 'Встреча'

  const dpBtnClass = `chat-action-btn dp-propose-btn${effectiveReady ? ' dp-btn--ready' : partnerWaiting ? ' dp-btn--accept' : iProposed ? ' dp-btn--waiting' : ''}`

  return (
    <div className="chat-container" data-selected={selectedChatId ? 'true' : 'false'}>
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
                <button className="chat-back-btn" onClick={() => setSelectedChatId(null)} aria-label="Назад">
                  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                    <polyline points="15 18 9 12 15 6"/>
                  </svg>
                </button>
                <strong>{selectedChat.partnerName}</strong>
              </div>
              <div className="chat-header-actions">
                <button
                  className={dpBtnClass}
                  onClick={effectiveReady ? () => setShowPlanModal(true) : handleProposeDatePlan}
                  disabled={(iProposed && !isReady && !MOCK_MODE) || proposing}
                >
                  {dpBtnLabel}
                </button>
                <button className="chat-action-btn" onClick={() => setShowReport(true)}>
                  Пожаловаться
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
                maxLength={2000}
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

      {showPlanModal && effectivePlan && (
        <DatePlanModal
          plan={effectivePlan}
          onClose={() => setShowPlanModal(false)}
        />
      )}
    </div>
  )
}
