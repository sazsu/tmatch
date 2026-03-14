import './Stats.css'

export default function Stats({ auditLog, matchCount }) {
  const likes = auditLog.filter(e => e.type === 'like').length
  const dislikes = auditLog.filter(e => e.type === 'dislike').length
  const blocks = auditLog.filter(e => e.type === 'block').length
  const reports = auditLog.filter(e => e.type === 'report').length

  return (
    <div className="stats-page">
      <h2 className="stats-title">Статистика</h2>

      <div className="stats-grid">
        <div className="stat-card">
          <span className="stat-value">{likes + dislikes}</span>
          <span className="stat-label">Просмотрено анкет</span>
        </div>
        <div className="stat-card">
          <span className="stat-value stat-green">{likes}</span>
          <span className="stat-label">Лайков</span>
        </div>
        <div className="stat-card">
          <span className="stat-value">{matchCount}</span>
          <span className="stat-label">Мэтчей</span>
        </div>
        <div className="stat-card">
          <span className="stat-value stat-yellow">{likes > 0 ? Math.round((matchCount / likes) * 100) : 0}%</span>
          <span className="stat-label">Конверсия в мэтч</span>
        </div>
      </div>

      <div className="safety-stats">
        <h3>Безопасность</h3>
        <div className="safety-row">
          <span>Заблокировано профилей</span>
          <span className="safety-value">{blocks}</span>
        </div>
        <div className="safety-row">
          <span>Отправлено жалоб</span>
          <span className="safety-value">{reports}</span>
        </div>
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
                  {event.type === 'block' && '⊘'}
                  {event.type === 'report' && '⚑'}
                </span>
                <span className="audit-desc">
                  {event.type === 'like' && `Лайк: ${event.name}`}
                  {event.type === 'dislike' && `Пропуск: ${event.name}`}
                  {event.type === 'match' && `Мэтч: ${event.name}`}
                  {event.type === 'block' && `Блокировка профиля #${event.profileId}`}
                  {event.type === 'report' && `Жалоба: ${event.reason}`}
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
