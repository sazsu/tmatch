import { useState, useEffect } from 'react'
import { getAllViewed, getOutgoingLikes, getIncomingLikes, getMatches } from '../services/api'
import './Stats.css'

function ProfileCardGrid({ card }) {
  const photo = card.logo_url
    || `https://api.dicebear.com/7.x/avataaars/svg?seed=${card.user_id}&backgroundColor=b6e3f4`
  return (
    <div className="grid-card">
      <img src={photo} alt={card.fullname} className="grid-card-photo" />
      <div className="grid-card-overlay">
        <span className="grid-card-name">
          {card.fullname || 'Пользователь'}
          {card.age ? `, ${card.age}` : ''}
        </span>
        {card.city && <span className="grid-card-city">{card.city}</span>}
        {card.interests && card.interests.length > 0 && (
          <div className="grid-card-interests">
            {card.interests.slice(0, 3).map((interest, i) => (
              <span key={i} className="grid-card-interest-tag">{interest}</span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function DetailView({ title, items, loading, onBack }) {
  return (
    <div className="detail-view">
      <div className="detail-header">
        <button className="detail-back" onClick={onBack}>
          ← Назад
        </button>
        <h2 className="detail-title">{title}</h2>
        {!loading && <span className="detail-count">{items.length}</span>}
      </div>

      {loading ? (
        <div className="detail-loading">Загрузка...</div>
      ) : items.length === 0 ? (
        <div className="detail-empty">
          <div className="empty-icon">🔍</div>
          <p>Пока ничего нет</p>
        </div>
      ) : (
        <div className="cards-grid">
          {items.map(card => (
            <ProfileCardGrid key={card.id} card={card} />
          ))}
        </div>
      )}
    </div>
  )
}

export default function Stats({ auditLog }) {
  const [viewed,   setViewed]   = useState({ items: [], total: 0, loading: true })
  const [outgoing, setOutgoing] = useState({ items: [], total: 0, loading: true })
  const [incoming, setIncoming] = useState({ items: [], total: 0, loading: true })
  const [matches,  setMatches]  = useState({ items: [], total: 0, loading: true })
  const [activeView, setActiveView] = useState(null) // null | 'viewed' | 'outgoing' | 'incoming' | 'matches'

  useEffect(() => {
    getAllViewed()    .then(d => setViewed(  { items: d.items, total: d.total, loading: false })).catch(() => setViewed(  s => ({ ...s, loading: false })))
    getOutgoingLikes().then(d => setOutgoing({ items: d.items, total: d.total, loading: false })).catch(() => setOutgoing(s => ({ ...s, loading: false })))
    getIncomingLikes().then(d => setIncoming({ items: d.items, total: d.total, loading: false })).catch(() => setIncoming(s => ({ ...s, loading: false })))
    getMatches()     .then(d => setMatches(  { items: d.items, total: d.total, loading: false })).catch(() => setMatches(  s => ({ ...s, loading: false })))
  }, [])

  const views = {
    viewed:   { title: 'Просмотренные анкеты', ...viewed },
    outgoing: { title: 'Я лайкнул',            ...outgoing },
    incoming: { title: 'Меня лайкнули',         ...incoming },
    matches:  { title: 'Мэтчи',                 ...matches },
  }

  if (activeView) {
    const v = views[activeView]
    return (
      <DetailView
        title={v.title}
        items={v.items}
        loading={v.loading}
        onBack={() => setActiveView(null)}
      />
    )
  }

  const blocks = [
    { key: 'viewed',   value: viewed.loading   ? '…' : viewed.total,   label: 'Просмотрено',    color: '' },
    { key: 'outgoing', value: outgoing.loading  ? '…' : outgoing.total, label: 'Я лайкнул',      color: 'stat-green' },
    { key: 'incoming', value: incoming.loading  ? '…' : incoming.total, label: 'Меня лайкнули',  color: 'stat-pink' },
    { key: 'matches',  value: matches.loading   ? '…' : matches.total,  label: 'Мэтчей',         color: 'stat-yellow' },
  ]

  return (
    <div className="stats-page">
      <h2 className="stats-title">Статистика</h2>

      <div className="stats-grid">
        {blocks.map(b => (
          <div
            key={b.key}
            className="stat-card stat-card--clickable"
            onClick={() => setActiveView(b.key)}
          >
            <span className={`stat-value ${b.color}`}>{b.value}</span>
            <span className="stat-label">{b.label}</span>
            <span className="stat-arrow">→</span>
          </div>
        ))}
      </div>

      {auditLog.length > 0 && (
        <div className="audit-section">
          <h3>Аудит-лог</h3>
          <div className="audit-list">
            {auditLog.slice().reverse().map((event, i) => (
              <div key={i} className="audit-item">
                <span className={`audit-type audit-${event.type}`}>
                  {event.type === 'like' && '♥'}
                  {event.type === 'dislike' && '✕'}
                  {event.type === 'match' && '✓'}
                </span>
                <span className="audit-desc">
                  {event.type === 'like' && `Лайк: ${event.name}`}
                  {event.type === 'dislike' && `Пропуск: ${event.name}`}
                  {event.type === 'match' && `Мэтч: ${event.name}`}
                </span>
                <span className="audit-time">
                  {new Date(event.timestamp).toLocaleTimeString('ru', { hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
