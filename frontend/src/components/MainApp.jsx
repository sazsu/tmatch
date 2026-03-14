import { useState } from 'react'
import Profile from './Profile'
import Matches from './Matches'
import Chat from './Chat'
import Stats from './Stats'
import { mockMatches } from '../data/mockData'
import './MainApp.css'

export default function MainApp({ userProfile }) {
  const [activeTab, setActiveTab] = useState('matches')
  const [matchedProfiles, setMatchedProfiles] = useState([])
  const [blockedIds, setBlockedIds] = useState([])
  const [reportedIds, setReportedIds] = useState([])
  const [auditLog, setAuditLog] = useState([])

  const addAuditEvent = (event) => {
    setAuditLog(prev => [...prev, { ...event, timestamp: new Date().toISOString() }])
  }

  const handleMatch = (profile) => {
    setMatchedProfiles(prev => {
      // Prevent adding the same profile twice
      if (prev.some(p => p.id === profile.id)) return prev
      return [...prev, {
        ...profile,
        lastMessage: '',
        messages: [],
      }]
    })
    addAuditEvent({ type: 'match', profileId: profile.id, name: profile.name })
  }

  const handleBlock = (profileId) => {
    setBlockedIds(prev => [...prev, profileId])
    setMatchedProfiles(prev => prev.filter(p => p.id !== profileId))
    addAuditEvent({ type: 'block', profileId })
  }

  const handleReport = (profileId, reason) => {
    setReportedIds(prev => [...prev, profileId])
    addAuditEvent({ type: 'report', profileId, reason })
  }

  const tabs = [
    { id: 'profile', label: 'Профиль' },
    { id: 'matches', label: 'Мэтчи' },
    { id: 'chat', label: 'Чат' },
    { id: 'stats', label: 'Статистика' },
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
              onClick={() => setActiveTab(tab.id)}
            >
              {tab.label}
              {tab.id === 'chat' && (mockMatches.length + matchedProfiles.length) > 0 && (
                <span className="tab-badge">{mockMatches.length + matchedProfiles.length}</span>
              )}
            </button>
          ))}
        </nav>
      </header>

      <main className="main-content">
        {activeTab === 'profile' && (
          <Profile userProfile={userProfile} />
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
            onBlock={handleBlock}
            onReport={handleReport}
          />
        )}
        {activeTab === 'stats' && (
          <Stats auditLog={auditLog} matchCount={matchedProfiles.length} />
        )}
      </main>
    </div>
  )
}
