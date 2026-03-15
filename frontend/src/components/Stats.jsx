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
          <span className="detail-back-arrow">←</span>
          <span className="detail-back-label">Назад</span>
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

const BLOCK_META = {
  viewed:   { icon: '👁',  label: 'Просмотрено',   sub: 'анкет',    variant: 'default' },
  outgoing: { icon: '💚',  label: 'Я лайкнул',      sub: 'профилей', variant: 'green'   },
  incoming: { icon: '🔥',  label: 'Меня лайкнули',  sub: 'человек',  variant: 'pink'    },
  matches:  { icon: '💛',  label: 'Мэтчей',         sub: 'совпадений', variant: 'hero'  },
}

function StatCard({ metaKey, value, onClick }) {
  const m = BLOCK_META[metaKey]
  return (
    <div className={`stat-card stat-card--${m.variant}`} onClick={onClick}>
      <div className="stat-card-top">
        <span className="stat-icon">{m.icon}</span>
        <span className="stat-chevron">›</span>
      </div>
      <div className="stat-number">{value}</div>
      <div className="stat-bottom">
        <span className="stat-label">{m.label}</span>
        <span className="stat-sub">{m.sub}</span>
      </div>
    </div>
  )
}

export default function Stats({ auditLog }) {
  const [viewed,   setViewed]   = useState({ items: [], total: 0, loading: true })
  const [outgoing, setOutgoing] = useState({ items: [], total: 0, loading: true })
  const [incoming, setIncoming] = useState({ items: [], total: 0, loading: true })
  const [matches,  setMatches]  = useState({ items: [], total: 0, loading: true })
  const [activeView, setActiveView] = useState(null)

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

  const val = {
    viewed:   viewed.loading   ? '—' : viewed.total,
    outgoing: outgoing.loading ? '—' : outgoing.total,
    incoming: incoming.loading ? '—' : incoming.total,
    matches:  matches.loading  ? '—' : matches.total,
  }

  return (
    <div className="stats-page">
      <div className="stats-header">
        <h2 className="stats-title">Статистика</h2>
        <span className="stats-period">За всё время</span>
      </div>

      {/* Hero — Мэтчи */}
      <StatCard metaKey="matches" value={val.matches} onClick={() => setActiveView('matches')} />

      {/* 3 карточки */}
      <div className="stats-row">
        <StatCard metaKey="viewed"   value={val.viewed}   onClick={() => setActiveView('viewed')} />
        <StatCard metaKey="outgoing" value={val.outgoing} onClick={() => setActiveView('outgoing')} />
        <StatCard metaKey="incoming" value={val.incoming} onClick={() => setActiveView('incoming')} />
      </div>

      {auditLog.length > 0 && (
        <div className="audit-section">
          <h3 className="audit-title">Последние действия</h3>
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
