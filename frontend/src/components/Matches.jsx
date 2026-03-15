import { useState, useRef, useEffect, useCallback } from 'react'
import { getRandomCard, makeSwipe } from '../services/api'
import ReportModal from './ReportModal'
import './Matches.css'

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

export default function Matches({ onMatch, onBlock, onReport, blockedIds, addAuditEvent }) {
  const [currentCard, setCurrentCard] = useState(null)
  const [loading, setLoading] = useState(true)
  const [transitioning, setTransitioning] = useState(false)
  const [dragOffset, setDragOffset] = useState(0)
  const [isDragging, setIsDragging] = useState(false)
  const [swipeDirection, setSwipeDirection] = useState(null)
  const [showReport, setShowReport] = useState(false)
  const [empty, setEmpty] = useState(false)
  const startX = useRef(0)

  const loadNextCard = useCallback(async () => {
    setTransitioning(true)
    setDragOffset(0)
    setSwipeDirection(null)
    const raw = await getRandomCard()
    if (!raw) {
      setEmpty(true)
      setCurrentCard(null)
    } else {
      const card = normalizeCard(raw)
      if (blockedIds.includes(card.id)) {
        const raw2 = await getRandomCard()
        setCurrentCard(raw2 ? normalizeCard(raw2) : null)
        if (!raw2) setEmpty(true)
      } else {
        setCurrentCard(card)
        setEmpty(false)
      }
    }
    setLoading(false)
    setTransitioning(false)
  }, [blockedIds])

  useEffect(() => {
    loadNextCard()
  }, []) // eslint-disable-line

  const animateAndNext = async (dir, card, direction) => {
    setSwipeDirection(dir)
    await makeSwipe(card.cardId, direction)
    setTimeout(() => loadNextCard(), 300)
  }

  const handleLike = async () => {
    if (!currentCard || transitioning) return
    const card = currentCard
    setCurrentCard(null)
    addAuditEvent({ type: 'like', profileId: card.id, name: card.name })
    await animateAndNext('left', card, 'like')
  }

  const handleDislike = async () => {
    if (!currentCard || transitioning) return
    const card = currentCard
    setCurrentCard(null)
    addAuditEvent({ type: 'dislike', profileId: card.id, name: card.name })
    await animateAndNext('right', card, 'dislike')
  }

  const handleMouseDown = (e) => { setIsDragging(true); startX.current = e.clientX }
  const handleMouseMove = (e) => { if (isDragging) setDragOffset(e.clientX - startX.current) }
  const handleMouseUp = () => {
    if (!isDragging) return
    setIsDragging(false)
    if (dragOffset < -100) handleLike()
    else if (dragOffset > 100) handleDislike()
    else setDragOffset(0)
  }
  const handleTouchStart = (e) => { setIsDragging(true); startX.current = e.touches[0].clientX }
  const handleTouchMove = (e) => { if (isDragging) setDragOffset(e.touches[0].clientX - startX.current) }

  if (loading) {
    return (
      <div className="matches-empty">
        <div className="empty-icon">⏳</div>
        <h2>Загрузка анкет...</h2>
        <p>Подбираем рекомендации для вас</p>
      </div>
    )
  }

  if (empty || !currentCard) {
    return (
      <div className="matches-empty">
        <div className="empty-icon">✨</div>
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

  return (
    <div className="matches-container">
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
        {dragOffset < -50 && <div className="swipe-label swipe-like">ЛАЙК</div>}
        {dragOffset > 50 && <div className="swipe-label swipe-nope">ПРОПУСК</div>}

        <div className="card-photo-section">
          <img src={currentCard.photo} alt={currentCard.name} className="card-photo" />
        </div>

        <div className="card-info">
          <h2 className="card-name">
            {currentCard.name}
            {currentCard.age && <span className="card-age">, {currentCard.age}</span>}
          </h2>
          {currentCard.city && <p className="card-city">📍 {currentCard.city}</p>}
          {currentCard.interests.length > 0 && (
            <div className="card-interests">
              {currentCard.interests.map(i => (
                <span key={i} className="card-interest-tag">{i}</span>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="action-buttons">
        <button className="action-btn dislike-btn" onClick={handleDislike}>✕ Пропустить</button>
        <button className="action-btn like-btn" onClick={handleLike}>♥ Интересно</button>
        <button className="action-btn report-btn" onClick={() => setShowReport(true)}>⚑</button>
      </div>

      {showReport && (
        <ReportModal
          profileName={currentCard.name}
          onReport={(reason, message) => {
            onReport(currentCard.id, reason, message)
            onBlock(currentCard.id)
            setShowReport(false)
            loadNextCard()
          }}
          onBlock={() => {
            onBlock(currentCard.id)
            setShowReport(false)
            loadNextCard()
          }}
          onClose={() => setShowReport(false)}
        />
      )}
    </div>
  )
}
