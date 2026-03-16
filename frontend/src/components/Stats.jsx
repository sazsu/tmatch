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
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><polyline points="15 18 9 12 15 6"/></svg>
          Назад
        </button>
        <h2 className="detail-title">{title}</h2>
        {!loading && <span className="detail-count">{items.length}</span>}
      </div>

      {loading ? (
        <div className="detail-loading">Загрузка...</div>
      ) : items.length === 0 ? (
        <div className="detail-empty">
          <div className="empty-icon"><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#ccc" strokeWidth="1.5" strokeLinecap="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg></div>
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
  viewed:   {
    label: 'Просмотрено', sub: 'анкет', variant: 'default',
    icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>,
  },
  outgoing: {
    label: 'Я лайкнул', sub: 'профилей', variant: 'green',
    icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3H14z"/><path d="M7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3" fill="none" stroke="currentColor" strokeWidth="2"/></svg>,
  },
  incoming: {
    label: 'Меня лайкнули', sub: 'человек', variant: 'pink',
    icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>,
  },
  matches:  {
    label: 'Мэтчей', sub: 'совпадений', variant: 'hero',
    icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>,
  },
}

function StatCard({ metaKey, value, onClick }) {
  const m = BLOCK_META[metaKey]
  return (
    <div className={`stat-card stat-card--${m.variant}`} onClick={onClick}>
      <div className="stat-card-top">
        <span className="stat-icon">{m.icon}</span>
        <span className="stat-chevron">›</span>
      </div>
      <div className="stat-number">{value ?? '—'}</div>
      <div className="stat-bottom">
        <span className="stat-label">{m.label}</span>
        <span className="stat-sub">{m.sub}</span>
      </div>
    </div>
  )
}

const AUDIT_ICONS = {
  like:    { bg: '#E8F5E9', color: '#2E7D32', svg: <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3H14z"/></svg> },
  dislike: { bg: '#F5F5F5', color: '#9E9E9E', svg: <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg> },
  match:   { bg: '#FFF9C4', color: '#C8A000', svg: <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg> },
  report:  { bg: '#FFEBEE', color: '#C62828', svg: <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/></svg> },
  block:   { bg: '#FFF3E0', color: '#E65100', svg: <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><circle cx="12" cy="12" r="10"/><line x1="4.93" y1="4.93" x2="19.07" y2="19.07"/></svg> },
}

const AUDIT_TEXT = {
  like:    (e) => `Вы лайкнули ${e.name || 'профиль'}`,
  dislike: (e) => `Пропустили ${e.name || 'профиль'}`,
  match:   (e) => `Мэтч с ${e.name || 'профилем'}!`,
  report:  (e) => `Жалоба на ${e.name || 'профиль'}`,
  block:   (e) => `Заблокировали профиль`,
}

function formatTime(iso) {
  const d = new Date(iso)
  const now = new Date()
  const diffMin = Math.floor((now - d) / 60000)
  if (diffMin < 1) return 'только что'
  if (diffMin < 60) return `${diffMin} мин назад`
  const diffH = Math.floor(diffMin / 60)
  if (diffH < 24) return `${diffH} ч назад`
  return d.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })
}

function FunnelBar({ label, value, max, color }) {
  const pct = max > 0 ? Math.min(100, Math.round((value / max) * 100)) : 0
  return (
    <div className="funnel-row">
      <div className="funnel-meta">
        <span className="funnel-label">{label}</span>
        <span className="funnel-value">{value}</span>
      </div>
      <div className="funnel-track">
        <div className="funnel-fill" style={{ width: `${pct}%`, background: color }} />
      </div>
      <span className="funnel-pct">{pct}%</span>
    </div>
  )
}

export default function Stats({ auditLog = [], matchCount = 0 }) {
  const [viewed,   setViewed]   = useState({ items: [], total: null, loading: true })
  const [outgoing, setOutgoing] = useState({ items: [], total: null, loading: true })
  const [incoming, setIncoming] = useState({ items: [], total: null, loading: true })
  const [matches,  setMatches]  = useState({ items: [], total: null, loading: true })
  const [activeView, setActiveView] = useState(null)

  useEffect(() => {
    getAllViewed()    .then(d => setViewed(  { items: d?.items || [], total: d?.total ?? 0, loading: false })).catch(() => setViewed(  s => ({ ...s, loading: false })))
    getOutgoingLikes().then(d => setOutgoing({ items: d?.items || [], total: d?.total ?? 0, loading: false })).catch(() => setOutgoing(s => ({ ...s, loading: false })))
    getIncomingLikes().then(d => setIncoming({ items: d?.items || [], total: d?.total ?? 0, loading: false })).catch(() => setIncoming(s => ({ ...s, loading: false })))
    getMatches()     .then(d => setMatches(  { items: d?.items || [], total: d?.total ?? 0, loading: false })).catch(() => setMatches(  s => ({ ...s, loading: false })))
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

  // Derive local counts from auditLog for when API returns nothing
  const localLikes    = auditLog.filter(e => e.type === 'like').length
  const localDislikes = auditLog.filter(e => e.type === 'dislike').length
  const localMatches  = auditLog.filter(e => e.type === 'match').length
  const localViewed   = localLikes + localDislikes

  const val = {
    viewed:   viewed.loading   ? '—' : (viewed.total   || localViewed   || '—'),
    outgoing: outgoing.loading ? '—' : (outgoing.total || localLikes    || '—'),
    incoming: incoming.loading ? '—' : (incoming.total || '—'),
    matches:  matches.loading  ? '—' : (matches.total  || matchCount   || localMatches || '—'),
  }

  // Funnel: use API data if available and consistent, otherwise use only auditLog
  const apiReady = !viewed.loading && !outgoing.loading && !matches.loading && viewed.total > 0
  const fViewed   = apiReady ? viewed.total   : localViewed
  const fOutgoing = apiReady ? outgoing.total : localLikes
  const fMatches  = apiReady ? matches.total  : localMatches
  const showFunnel = fViewed > 0

  const recentLog = [...auditLog].reverse().slice(0, 8)

  return (
    <div className="stats-page">
      <div className="stats-header">
        <h2 className="stats-title">Статистика</h2>
      </div>

      {/* Hero — Мэтчи */}
      <StatCard metaKey="matches" value={val.matches} onClick={() => setActiveView('matches')} />

      {/* 3 карточки */}
      <div className="stats-row">
        <StatCard metaKey="viewed"   value={val.viewed}   onClick={() => setActiveView('viewed')} />
        <StatCard metaKey="outgoing" value={val.outgoing} onClick={() => setActiveView('outgoing')} />
        <StatCard metaKey="incoming" value={val.incoming} onClick={() => setActiveView('incoming')} />
      </div>

      {/* Воронка */}
      {showFunnel && (
        <div className="stats-funnel">
          <p className="funnel-title">Воронка активности</p>
          <FunnelBar label="Просмотрено"  value={fViewed}   max={fViewed}   color="#e0e0e0" />
          <FunnelBar label="Лайкнули"     value={fOutgoing} max={fViewed}   color="#4CAF50" />
          <FunnelBar label="Мэтчи"        value={fMatches}  max={fViewed}   color="#FFD93D" />
        </div>
      )}

      {/* Лента активности */}
      {recentLog.length > 0 && (
        <div className="audit-section">
          <p className="audit-title">Последние действия</p>
          <div className="audit-list">
            {recentLog.map((event, i) => {
              const meta = AUDIT_ICONS[event.type] || AUDIT_ICONS.dislike
              const text = AUDIT_TEXT[event.type]?.(event) || event.type
              return (
                <div key={i} className="audit-item">
                  <div className="audit-type" style={{ background: meta.bg, color: meta.color }}>
                    {meta.svg}
                  </div>
                  <span className="audit-desc">{text}</span>
                  <span className="audit-time">{formatTime(event.timestamp)}</span>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {recentLog.length === 0 && !showFunnel && (
        <div className="stats-empty">
          <div className="stats-empty-icon">
            <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#ccc" strokeWidth="1.5" strokeLinecap="round">
              <line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/>
              <line x1="6" y1="20" x2="6" y2="14"/><line x1="2" y1="20" x2="22" y2="20"/>
            </svg>
          </div>
          <p className="stats-empty-text">Начни свайпать — здесь появится статистика</p>
        </div>
      )}
    </div>
  )
}
