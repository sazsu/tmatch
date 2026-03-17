import { useState, useEffect } from 'react'
import Profile from './Profile'
import Matches from './Matches'
import Chat from './Chat'
import Stats from './Stats'
import Transactions from './Transactions'
import HomeModal from './HomeModal'
import { getChats, fileComplaint, getUserById } from '../services/api'
import './MainApp.css'

export default function MainApp({ userProfile, onLogout, onProfileUpdate }) {
  const [activeTab, setActiveTab] = useState('matches')
  const [showHome, setShowHome] = useState(false)

  const handleTabChange = (tab) => {
    setActiveTab(tab)
  }

  const [apiChats, setApiChats]               = useState([])
  const [partnerProfiles, setPartnerProfiles] = useState({})
  const [blockedIds, setBlockedIds]           = useState([])
  const [reportedIds, setReportedIds]         = useState([])
  const [auditLog, setAuditLog]               = useState([])

  const loadChats = () =>
    getChats().then(data => setApiChats(data || []))

  useEffect(() => { loadChats() }, [])

  useEffect(() => {
    if (!userProfile?.id || apiChats.length === 0) return

    apiChats.forEach(chat => {
      const partnerId = String(chat.chat_owner) === String(userProfile.id)
        ? String(chat.chat_member)
        : String(chat.chat_owner)

      if (partnerProfiles[partnerId]) return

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
    loadChats()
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
    {
      id: 'profile', label: 'Профиль',
      icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4 20c0-4 3.582-7 8-7s8 3 8 7"/></svg>,
    },
    {
      id: 'matches', label: 'Мэтчи',
      icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>,
    },
    {
      id: 'chat', label: 'Чат',
      icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>,
    },
    {
      id: 'stats', label: 'Статистика',
      icon: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/><line x1="2" y1="20" x2="22" y2="20"/></svg>,
    },
  ]

  const txIcon = <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="1" y="4" width="22" height="16" rx="2" ry="2"/><line x1="1" y1="10" x2="23" y2="10"/></svg>

  return (
    <div className="main-app">
      {showHome && (
        <HomeModal
          onClose={() => setShowHome(false)}
          onGoMatches={() => { setActiveTab('matches'); setShowHome(false) }}
        />
      )}
      <div className="mobile-topbar">
        <button className="mobile-brand" onClick={() => setShowHome(true)}>T<span>-Match</span></button>
        <button
          className={`mobile-tx-btn ${activeTab === 'transactions' ? 'active' : ''}`}
          onClick={() => handleTabChange('transactions')}
          title="Транзакции"
        >
          {txIcon}
        </button>
      </div>
      <header className="top-nav">
        <button className="nav-brand" onClick={() => setShowHome(true)}>T<span>-Match</span></button>
        <nav className="nav-tabs">
          {tabs.map(tab => (
            <button
              key={tab.id}
              className={`nav-tab ${activeTab === tab.id ? 'active' : ''}`}
              onClick={() => handleTabChange(tab.id)}
            >
              <span className="nav-tab-icon">{tab.icon}</span>
              <span className="nav-tab-label">{tab.label}</span>
              {tab.id === 'chat' && enrichedChats.length > 0 && (
                <span className="tab-badge">{enrichedChats.length}</span>
              )}
            </button>
          ))}
        </nav>
        <div className="nav-right">
          <button
            className={`nav-tx-btn ${activeTab === 'transactions' ? 'active' : ''}`}
            onClick={() => handleTabChange('transactions')}
            title="Транзакции"
          >
            {txIcon}
            <span>Транзакции</span>
          </button>
        </div>
      </header>

      <main className={`main-content${activeTab === 'chat' ? ' main-content--chat' : ''}`}>
        {activeTab === 'profile' && (
          <Profile userProfile={userProfile} onLogout={onLogout} onProfileUpdate={onProfileUpdate} />
        )}
        {activeTab === 'matches' && (
          <Matches
            onMatch={handleMatch}
            onReport={handleReport}
            addAuditEvent={addAuditEvent}
            userProfile={userProfile}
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
        {activeTab === 'transactions' && (
          <Transactions />
        )}
      </main>
    </div>
  )
}
