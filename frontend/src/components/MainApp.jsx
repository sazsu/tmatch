import { useState, useEffect } from 'react'
import Profile from './Profile'
import Matches from './Matches'
import Chat from './Chat'
import Stats from './Stats'
import { getChats, createChat, fileComplaint, getUserById } from '../services/api'
import './MainApp.css'

export default function MainApp({ userProfile, onLogout, onProfileUpdate }) {
  const VALID_TABS = ['profile', 'matches', 'chat', 'stats']
  const savedTab = localStorage.getItem('activeTab')
  const [activeTab, setActiveTab] = useState(VALID_TABS.includes(savedTab) ? savedTab : 'matches')

  const handleTabChange = (tab) => {
    localStorage.setItem('activeTab', tab)
    setActiveTab(tab)
  }

  const [apiChats, setApiChats]               = useState([])
  // кэш профилей партнёров: { [partnerId]: User }
  const [partnerProfiles, setPartnerProfiles] = useState({})
  const [blockedIds, setBlockedIds]           = useState([])
  const [reportedIds, setReportedIds]         = useState([])
  const [auditLog, setAuditLog]               = useState([])

  const loadChats = () =>
    getChats().then(data => setApiChats(data || []))

  useEffect(() => { loadChats() }, [])

  // При изменении списка чатов подгружаем профиль каждого партнёра
  useEffect(() => {
    if (!userProfile?.id || apiChats.length === 0) return

    apiChats.forEach(chat => {
      const partnerId = String(chat.chat_owner) === String(userProfile.id)
        ? String(chat.chat_member)
        : String(chat.chat_owner)

      if (partnerProfiles[partnerId]) return // уже загружен

      getUserById(partnerId).then(user => {
        if (!user) return
        setPartnerProfiles(prev => ({ ...prev, [partnerId]: user }))
      })
    })
  }, [apiChats, userProfile?.id])

  const enrichedChats = apiChats
    .filter(chat => {
      const partnerId = String(chat.chat_owner) === String(userProfile?.id)
        ? String(chat.chat_member)
        : String(chat.chat_owner)
      return !blockedIds.includes(partnerId)
    })
    .map(chat => {
      const partnerId = String(chat.chat_owner) === String(userProfile?.id)
        ? String(chat.chat_member)
        : String(chat.chat_owner)
      const profile = partnerProfiles[partnerId]
      return {
        ...chat,
        partnerId,
        partnerName:  profile?.fullname  || 'Пользователь',
        partnerPhoto: profile?.logo_url  || null,
      }
    })

  const addAuditEvent = (event) =>
    setAuditLog(prev => [...prev, { ...event, timestamp: new Date().toISOString() }])

  const handleMatch = (profile) => {
    addAuditEvent({ type: 'match', profileId: profile.id, name: profile.name })
    createChat(profile.id)
      .then(() => { loadChats(); loadMatchProfiles() })
      .catch(() => {})
  }

  const handleBlock = (profileId) => {
    setBlockedIds(prev => [...prev, String(profileId)])
    addAuditEvent({ type: 'block', profileId })
  }

  const handleReport = async (profileId, reason, message = null) => {
    setReportedIds(prev => [...prev, String(profileId)])
    addAuditEvent({ type: 'report', profileId, reason })
    try {
      await fileComplaint(profileId, reason, message)
    } catch {
      // жалоба зафиксирована локально, ошибка сети не блокирует UI
    }
  }

  const tabs = [
    { id: 'profile', label: 'Профиль'   },
    { id: 'matches', label: 'Мэтчи'     },
    { id: 'chat',    label: 'Чат'        },
    { id: 'stats',   label: 'Статистика' },
  ]

  return (
    <div className="main-app">
      <header className="top-nav">
        <div className="nav-brand">T-Match</div>
        <nav className="nav-tabs">
          {tabs.map(tab => (
            <button
              key={tab.id}
              className={`nav-tab ${activeTab === tab.id ? 'active' : ''}`}
              onClick={() => handleTabChange(tab.id)}
            >
              {tab.label}
              {tab.id === 'chat' && enrichedChats.length > 0 && (
                <span className="tab-badge">{enrichedChats.length}</span>
              )}
            </button>
          ))}
        </nav>
      </header>

      <main className="main-content">
        {activeTab === 'profile' && (
          <Profile userProfile={userProfile} onLogout={onLogout} onProfileUpdate={onProfileUpdate} />
        )}
        {activeTab === 'matches' && (
          <Matches
            onMatch={handleMatch}
            onReport={handleReport}
            addAuditEvent={addAuditEvent}
          />
        )}
        {activeTab === 'chat' && (
          <Chat
            chats={enrichedChats}
            currentUserId={userProfile?.id}
            onBlock={handleBlock}
            onReport={handleReport}
          />
        )}
        {activeTab === 'stats' && (
          <Stats auditLog={auditLog} matchCount={enrichedChats.length} />
        )}
      </main>
    </div>
  )
}
