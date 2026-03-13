import { createContext, useContext, useReducer, useCallback } from 'react'
import { CANDIDATES, CONVERSATIONS } from '../data/mock.js'

const AppContext = createContext(null)

const initialState = {
  screen: 'feed',           // feed | chat | onboard | progress | audit
  candidates: CANDIDATES,
  conversations: CONVERSATIONS,
  activeChatId: 3,
  toast: null,              // { msg, id }
  safetyTarget: null,       // candidate name string
  matchMoment: null,        // candidate object
  auditLog: [],             // runtime events appended here
}

function reducer(state, action) {
  switch (action.type) {

    case 'SET_SCREEN':
      return { ...state, screen: action.payload }

    case 'LIKE_CANDIDATE': {
      const candidate = state.candidates.find(c => c.id === action.payload)
      // mutual match if already match state
      const newState = candidate?.state === 'match' ? 'chat' : 'liked'
      return {
        ...state,
        candidates: state.candidates.map(c =>
          c.id === action.payload ? { ...c, state: newState } : c
        ),
        auditLog: [
          { time: now(), event: 'interaction.like', detail: `candidate_${action.payload}`, ok: true },
          ...state.auditLog,
        ],
      }
    }

    case 'SKIP_CANDIDATE':
      return {
        ...state,
        candidates: state.candidates.map(c =>
          c.id === action.payload ? { ...c, state: 'cooldown' } : c
        ),
        auditLog: [
          { time: now(), event: 'interaction.skip', detail: `candidate_${action.payload} → cooldown_48h`, ok: true },
          ...state.auditLog,
        ],
      }

    case 'TRIGGER_MATCH':
      return { ...state, matchMoment: action.payload }

    case 'CLOSE_MATCH':
      return { ...state, matchMoment: null }

    case 'OPEN_SAFETY':
      return { ...state, safetyTarget: action.payload }

    case 'CLOSE_SAFETY':
      return { ...state, safetyTarget: null }

    case 'SUBMIT_REPORT':
      return {
        ...state,
        safetyTarget: null,
        candidates: state.candidates.map(c =>
          c.name === action.payload ? { ...c, state: 'blocked' } : c
        ),
        auditLog: [
          { time: now(), event: 'report.submitted', detail: `${action.payload} · ${action.reason}`, ok: false },
          { time: now(), event: 'block.applied',    detail: `${action.payload} → blocked · repeat: prohibited`, ok: true },
          ...state.auditLog,
        ],
      }

    case 'SEND_MESSAGE': {
      const convId = state.activeChatId
      const existing = state.conversations[convId] || []
      return {
        ...state,
        conversations: {
          ...state.conversations,
          [convId]: [
            ...existing,
            { id: Date.now(), from: 'me', text: action.payload, time: 'сейчас' },
          ],
        },
        auditLog: [
          { time: now(), event: 'msg.sent', detail: `conv_${convId}`, ok: true },
          ...state.auditLog,
        ],
      }
    }

    case 'SHOW_TOAST':
      return { ...state, toast: { msg: action.payload, id: Date.now() } }

    case 'HIDE_TOAST':
      return { ...state, toast: null }

    case 'SET_ACTIVE_CHAT':
      return { ...state, activeChatId: action.payload }

    default:
      return state
  }
}

function now() {
  return new Date().toLocaleString('ru-RU', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit',
  }).replace(',', '')
}

export function AppProvider({ children }) {
  const [state, dispatch] = useReducer(reducer, initialState)

  const actions = {
    setScreen:     useCallback(s => dispatch({ type: 'SET_SCREEN', payload: s }), []),
    likeCandidate: useCallback(id => dispatch({ type: 'LIKE_CANDIDATE', payload: id }), []),
    skipCandidate: useCallback(id => dispatch({ type: 'SKIP_CANDIDATE', payload: id }), []),
    triggerMatch:  useCallback(c  => dispatch({ type: 'TRIGGER_MATCH', payload: c }), []),
    closeMatch:    useCallback(()  => dispatch({ type: 'CLOSE_MATCH' }), []),
    openSafety:    useCallback(n  => dispatch({ type: 'OPEN_SAFETY', payload: n }), []),
    closeSafety:   useCallback(()  => dispatch({ type: 'CLOSE_SAFETY' }), []),
    submitReport:  useCallback((name, reason) => dispatch({ type: 'SUBMIT_REPORT', payload: name, reason }), []),
    sendMessage:   useCallback(t  => dispatch({ type: 'SEND_MESSAGE', payload: t }), []),
    showToast:     useCallback(m  => dispatch({ type: 'SHOW_TOAST', payload: m }), []),
    hideToast:     useCallback(()  => dispatch({ type: 'HIDE_TOAST' }), []),
    setActiveChat: useCallback(id => dispatch({ type: 'SET_ACTIVE_CHAT', payload: id }), []),
  }

  return <AppContext.Provider value={{ state, actions }}>{children}</AppContext.Provider>
}

export function useApp() {
  const ctx = useContext(AppContext)
  if (!ctx) throw new Error('useApp must be used inside AppProvider')
  return ctx
}
