import { useState, useRef, useEffect, useCallback } from 'react'
import { getCards, makeSwipe } from '../services/api'
import ReportModal from './ReportModal'
import './Matches.css'

const BATCH_SIZE = 10
const REFETCH_THRESHOLD = 3

function normalizeCard(card) {
  return {
    cardId: card.id,
    id: card.user_id || card.id,
    name: card.fullname || 'Пользователь',
    photo: card.logo_url || `https://api.dicebear.com/7.x/avataaars/svg?seed=${card.user_id}&backgroundColor=b6e3f4`,
    age: card.age ?? null,
    city: card.city ?? null,
    interests: card.interests || [],
  }
}

export default function Matches({ onMatch, onReport, addAuditEvent, userProfile }) {
  const [currentCard, setCurrentCard] = useState(null)
  const [loading, setLoading] = useState(true)
  const [transitioning, setTransitioning] = useState(false)
  const [dragOffset, setDragOffset] = useState(0)
  const [isDragging, setIsDragging] = useState(false)
  const [swipeDirection, setSwipeDirection] = useState(null)
  const [showReport, setShowReport] = useState(false)
  const [empty, setEmpty] = useState(false)

  const queue = useRef([])
  const isFetching = useRef(false)
  const startX = useRef(0)

  const fetchBatch = useCallback(async () => {
    if (isFetching.current) return
    isFetching.current = true
    try {
      const cards = await getCards(BATCH_SIZE)
      if (cards?.length) {
        const normalized = cards.map(normalizeCard)
        normalized.forEach(card => { const img = new Image(); img.src = card.photo })
        queue.current = [...queue.current, ...normalized]
      }
    } finally {
      isFetching.current = false
    }
  }, [])

  const advanceQueue = useCallback(async () => {
    // Refetch in background when queue is running low
    if (queue.current.length <= REFETCH_THRESHOLD && !isFetching.current) {
      fetchBatch()
    }

    if (queue.current.length === 0) {
      setEmpty(true)
      setCurrentCard(null)
      return
    }

    const [next, ...rest] = queue.current
    queue.current = rest
    setCurrentCard(next)
    setEmpty(false)
  }, [fetchBatch])

  // Initial load
  useEffect(() => {
    const init = async () => {
      await fetchBatch()
      setLoading(false)
      advanceQueue()
    }
    init()
  }, []) // eslint-disable-line

  const loadNextCard = useCallback(() => {
    setTransitioning(true)
    setDragOffset(0)
    setSwipeDirection(null)
    advanceQueue()
    setTransitioning(false)
  }, [advanceQueue])

  const handleLike = () => {
    if (!currentCard || transitioning) return
    const card = currentCard
    addAuditEvent({ type: 'like', profileId: card.id, name: card.name })
    setSwipeDirection('right')
    setTimeout(() => loadNextCard(), 300)
    makeSwipe(card.cardId, 'like').then(result => { if (result?.matched) onMatch(card) })
  }

  const handleDislike = () => {
    if (!currentCard || transitioning) return
    const card = currentCard
    addAuditEvent({ type: 'dislike', profileId: card.id, name: card.name })
    setSwipeDirection('left')
    setTimeout(() => loadNextCard(), 300)
    makeSwipe(card.cardId, 'dislike')
  }

  const handleMouseDown = (e) => { setIsDragging(true); startX.current = e.clientX }
  const handleMouseMove = (e) => { if (isDragging) setDragOffset(e.clientX - startX.current) }
  const handleMouseUp = () => {
    if (!isDragging) return
    setIsDragging(false)
    if (dragOffset > 100) handleLike()
    else if (dragOffset < -100) handleDislike()
    else setDragOffset(0)
  }
  const handleTouchStart = (e) => { setIsDragging(true); startX.current = e.touches[0].clientX }
  const handleTouchMove = (e) => { if (isDragging) setDragOffset(e.touches[0].clientX - startX.current) }

  if (loading) {
    return (
      <div className="matches-empty">
        <div className="empty-icon"><svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#ccc" strokeWidth="1.5" strokeLinecap="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg></div>
        <h2>Загрузка анкет...</h2>
        <p>Подбираем рекомендации для вас</p>
      </div>
    )
  }

  if (empty || !currentCard) {
    return (
      <div className="matches-empty">
        <div className="empty-icon"><svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#ccc" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg></div>
        <h2>Анкеты закончились</h2>
        <p>Новые рекомендации появятся позже</p>
      </div>
    )
  }

  const rotation = dragOffset * 0.05
  const cardStyle = swipeDirection
    ? {
        transform: `translateX(${swipeDirection === 'left' ? -500 : 500}px) rotate(${swipeDirection === 'left' ? -15 : 15}deg)`,
        opacity: 0,
        transition: 'all 0.3s ease-out',
      }
    : {
        transform: `translateX(${dragOffset}px) rotate(${rotation}deg)`,
        transition: isDragging ? 'none' : 'transform 0.2s ease-out',
      }

  const firstName = userProfile?.name?.split(' ')[0] || null

  return (
    <div className="matches-container">
      {firstName && (
        <div className="matches-hero">
          <p className="hero-greeting">Привет, {firstName}</p>
          <p className="hero-sub">Свайпай — находи своего человека</p>
        </div>
      )}

      <div className="swipe-card-stack">
      <div
        className="swipe-card"
        style={cardStyle}
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={() => isDragging && handleMouseUp()}
        onTouchStart={handleTouchStart}
        onTouchMove={handleTouchMove}
        onTouchEnd={handleMouseUp}
      >
        {dragOffset > 50 && <div className="swipe-label swipe-like">ЛАЙК</div>}
        {dragOffset < -50 && <div className="swipe-label swipe-nope">ПРОПУСК</div>}

        <div className="card-photo-section">
          <img src={currentCard.photo} alt={currentCard.name} className="card-photo" />
        </div>

        <div className="card-info">
          <h2 className="card-name">
            {currentCard.name}
            {currentCard.age && <span className="card-age">, {currentCard.age}</span>}
          </h2>
          {currentCard.city && (
              <p className="card-city">
                <svg width="11" height="11" viewBox="0 0 24 24" fill="currentColor" style={{flexShrink:0,marginTop:1}}><path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/></svg>
                {currentCard.city}
              </p>
            )}
          {currentCard.interests.length > 0 && (
            <div className="card-interests">
              {currentCard.interests.map(i => (
                <span key={i} className="card-interest-tag">{i}</span>
              ))}
            </div>
          )}
        </div>
      </div>
      </div>{/* /swipe-card-stack */}

      <div className="action-buttons">
        <button className="action-btn dislike-btn" onClick={handleDislike}>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
          {' '}Пропустить
        </button>
        <button className="action-btn like-btn" onClick={handleLike}>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>
          {' '}Интересно
        </button>
        <button className="action-btn report-btn" onClick={() => setShowReport(true)} title="Пожаловаться">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15" stroke="currentColor" strokeWidth="2" strokeLinecap="round" fill="none"/></svg>
        </button>
      </div>

      {showReport && (
        <ReportModal
          profileName={currentCard.name}
          onReport={(reason, message) => {
            onReport(currentCard.id, reason, message)
            setShowReport(false)
            loadNextCard()
          }}
          onClose={() => setShowReport(false)}
        />
      )}
    </div>
  )
}
