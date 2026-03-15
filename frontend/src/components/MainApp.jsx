import { useState, useEffect } from 'react'
import Profile from './Profile'
import Matches from './Matches'
import Chat from './Chat'
import Stats from './Stats'
import Subscription from './Subscription'
import { getChats, createChat, fileComplaint } from '../services/api'
import './MainApp.css'

export default function MainApp({ userProfile, onLogout, onProfileUpdate }) {
  const VALID_TABS = ['profile', 'matches', 'chat', 'stats', 'premium']
  const savedTab = localStorage.getItem('activeTab')
  const [activeTab, setActiveTab] = useState(VALID_TABS.includes(savedTab) ? savedTab : 'matches')

  const handleTabChange = (tab) => {
    localStorage.setItem('activeTab', tab)
    setActiveTab(tab)
  }
  const [matchedProfiles, setMatchedProfiles] = useState([])
  const [apiChats, setApiChats] = useState([])
  const [blockedIds, setBlockedIds] = useState([])
  const [reportedIds, setReportedIds] = useState([])
  const [auditLog, setAuditLog] = useState([])

  useEffect(() => {
    getChats().then(data => setApiChats(data || []))
  }, [])

  const addAuditEvent = (event) => {
    setAuditLog(prev => [...prev, { ...event, timestamp: new Date().toISOString() }])
  }

  const handleMatch = (profile) => {
    setMatchedProfiles(prev => {
      if (prev.some(p => p.id === profile.id)) return prev
      return [...prev, { ...profile, lastMessage: '', messages: [] }]
    })
    addAuditEvent({ type: 'match', profileId: profile.id, name: profile.name })
    createChat(profile.id).catch(() => {})
  }

  const handleBlock = (profileId) => {
    setBlockedIds(prev => [...prev, profileId])
    setMatchedProfiles(prev => prev.filter(p => p.id !== profileId))
    addAuditEvent({ type: 'block', profileId })
  }

  const handleReport = async (profileId, reason, message = null) => {
    setReportedIds(prev => [...prev, profileId])
    addAuditEvent({ type: 'report', profileId, reason })
    try {
      await fileComplaint(profileId, reason, message)
    } catch {
      // жалоба зафиксирована локально, ошибка сети не блокирует UI
    }
  }

  const tabs = [
    { id: 'profile', label: 'Профиль' },
    { id: 'matches', label: 'Мэтчи' },
    { id: 'chat', label: 'Чат' },
    { id: 'stats', label: 'Статистика' },
    { id: 'premium', label: 'Premium' },
  ]

  const totalChatCount = apiChats.length + matchedProfiles.length

  return (
    <div className="main-app">
      <header className="top-nav">
        <div className="nav-brand">T-Match</div>
        <nav className="nav-tabs">
          {tabs.map(tab => (
            <button
              key={tab.id}
              className={`nav-tab ${activeTab === tab.id ? 'active' : ''} ${tab.id === 'premium' ? 'nav-tab--premium' : ''}`}
              onClick={() => handleTabChange(tab.id)}
            >
              {tab.label}
              {tab.id === 'chat' && totalChatCount > 0 && (
                <span className="tab-badge">{totalChatCount}</span>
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
            onBlock={handleBlock}
            onReport={handleReport}
            blockedIds={blockedIds}
            addAuditEvent={addAuditEvent}
          />
        )}
        {activeTab === 'chat' && (
          <Chat
            matches={matchedProfiles}
            apiChats={apiChats}
            currentUserId={userProfile?.id}
            onBlock={handleBlock}
            onReport={handleReport}
          />
        )}
        {activeTab === 'stats' && (
          <Stats auditLog={auditLog} matchCount={matchedProfiles.length} />
        )}
        {activeTab === 'premium' && (
          <Subscription />
        )}
      </main>
    </div>
  )
}
