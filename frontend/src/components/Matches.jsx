import { useState, useRef, useEffect } from 'react'
import { getSwipeStack } from '../services/api'
import ReportModal from './ReportModal'
import './Matches.css'

function normalizeCard(card) {
  return {
    id: card.user_id || card.id,
    name: card.fullname || 'Пользователь',
    photo: card.logo_url || `https://api.dicebear.com/7.x/avataaars/svg?seed=${card.user_id}&backgroundColor=b6e3f4`,
    interests: card.interests || [],
    compatibility: {
      lifestyle: card.compatibility_score != null ? Math.round(card.compatibility_score * 100) : null,
    },
    explanation: card.explanation || null,
  }
}

export default function Matches({ onMatch, onBlock, onReport, blockedIds, addAuditEvent }) {
  const [profiles, setProfiles] = useState([])
  const [loading, setLoading] = useState(true)
  const [dragOffset, setDragOffset] = useState(0)
  const [isDragging, setIsDragging] = useState(false)
  const [swipeDirection, setSwipeDirection] = useState(null)
  const [showReport, setShowReport] = useState(false)
  const [liked, setLiked] = useState([])
  const [disliked, setDisliked] = useState([])
  const startX = useRef(0)

  useEffect(() => {
    setLoading(true)
    getSwipeStack(15).then(cards => {
      setProfiles((cards || []).map(normalizeCard))
      setLoading(false)
    }).catch(() => setLoading(false))
  }, [])

  const availableProfiles = profiles.filter(
    p => !blockedIds.includes(p.id) && !liked.includes(p.id) && !disliked.includes(p.id)
  )

  const currentProfile = availableProfiles[0]

  const handleLike = () => {
    if (!currentProfile) return
    setSwipeDirection('left')
    setLiked(prev => [...prev, currentProfile.id])
    addAuditEvent({ type: 'like', profileId: currentProfile.id, name: currentProfile.name })

    if (Math.random() > 0.5) {
      setTimeout(() => {
        onMatch(currentProfile)
      }, 300)
    }

    setTimeout(() => {
      setSwipeDirection(null)
      setDragOffset(0)
    }, 300)
  }

  const handleDislike = () => {
    if (!currentProfile) return
    setSwipeDirection('right')
    setDisliked(prev => [...prev, currentProfile.id])
    addAuditEvent({ type: 'dislike', profileId: currentProfile.id, name: currentProfile.name })

    setTimeout(() => {
      setSwipeDirection(null)
      setDragOffset(0)
    }, 300)
  }

  const handleMouseDown = (e) => {
    setIsDragging(true)
    startX.current = e.clientX
  }

  const handleMouseMove = (e) => {
    if (!isDragging) return
    const diff = e.clientX - startX.current
    setDragOffset(diff)
  }

  const handleMouseUp = () => {
    if (!isDragging) return
    setIsDragging(false)

    if (dragOffset < -100) {
      handleLike()
    } else if (dragOffset > 100) {
      handleDislike()
    } else {
      setDragOffset(0)
    }
  }

  const handleTouchStart = (e) => {
    setIsDragging(true)
    startX.current = e.touches[0].clientX
  }

  const handleTouchMove = (e) => {
    if (!isDragging) return
    const diff = e.touches[0].clientX - startX.current
    setDragOffset(diff)
  }

  const handleTouchEnd = () => {
    handleMouseUp()
  }

  if (loading) {
    return (
      <div className="matches-empty">
        <div className="empty-icon">⏳</div>
        <h2>Загрузка анкет...</h2>
        <p>Подбираем рекомендации для вас</p>
      </div>
    )
  }

  if (!currentProfile) {
    return (
      <div className="matches-empty">
        <div className="empty-icon">✨</div>
        <h2>Анкеты закончились</h2>
        <p>Новые рекомендации появятся завтра</p>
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
        onTouchEnd={handleTouchEnd}
      >
        {dragOffset < -50 && <div className="swipe-label swipe-like">ЛАЙК</div>}
        {dragOffset > 50 && <div className="swipe-label swipe-nope">ПРОПУСК</div>}

        <div className="card-photo-section">
          <img src={currentProfile.photo} alt={currentProfile.name} className="card-photo" />
        </div>

        <div className="card-info">
          <h2 className="card-name">{currentProfile.name}</h2>

          {currentProfile.compatibility.lifestyle != null && (
            <div className="compatibility-bars">
              <div className="compat-row">
                <span className="compat-label">Совместимость</span>
                <div className="compat-bar">
                  <div className="compat-fill" style={{ width: `${currentProfile.compatibility.lifestyle}%` }} />
                </div>
                <span className="compat-value">{currentProfile.compatibility.lifestyle}%</span>
              </div>
            </div>
          )}

          {currentProfile.explanation && (
            <div className="explanation-box">
              <p className="explanation-title">ПОЧЕМУ ВЫ СОВПАДАЕТЕ</p>
              <p className="explanation-text">{currentProfile.explanation}</p>
            </div>
          )}

          {currentProfile.interests.length > 0 && (
            <div className="card-interests">
              {currentProfile.interests.map(i => (
                <span key={i} className="card-interest-tag">{i}</span>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="action-buttons">
        <button className="action-btn dislike-btn" onClick={handleDislike}>
          ✕ Пропустить
        </button>
        <button className="action-btn like-btn" onClick={handleLike}>
          ♥ Интересно
        </button>
        <button
          className="action-btn report-btn"
          onClick={() => setShowReport(true)}
        >
          ⚑
        </button>
      </div>

      {showReport && (
        <ReportModal
          profileName={currentProfile.name}
          onReport={(reason) => {
            onReport(currentProfile.id, reason)
            onBlock(currentProfile.id)
            setShowReport(false)
          }}
          onBlock={() => {
            onBlock(currentProfile.id)
            setShowReport(false)
          }}
          onClose={() => setShowReport(false)}
        />
      )}
    </div>
  )
}
