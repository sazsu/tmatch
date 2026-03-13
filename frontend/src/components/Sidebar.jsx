import { useApp } from '../store/AppContext.jsx'
import styles from './Sidebar.module.css'

const NAV = [
  { id: 'onboard',  label: 'Онбординг', icon: '◎' },
  { id: 'feed',     label: 'Выдача',    icon: '✦', badge: 3 },
  { id: 'chat',     label: 'Чат',       icon: '◈', badge: 1 },
  { id: 'progress', label: 'Прогресс',  icon: '◉' },
  { id: 'audit',    label: 'Аудит-лог', icon: '⊟' },
]

export default function Sidebar() {
  const { state, actions } = useApp()

  return (
    <nav className={styles.sidebar}>
      <div className={styles.logo}>
        <span className={styles.logoT}>T</span>
        <span className={styles.logoMatch}>‑Match</span>
        <span className={styles.logoDot} />
      </div>

      <div className={styles.navSection}>Навигация</div>

      {NAV.map(item => (
        <button
          key={item.id}
          className={`${styles.navItem} ${state.screen === item.id ? styles.active : ''}`}
          onClick={() => actions.setScreen(item.id)}
        >
          <span className={styles.navIcon}>{item.icon}</span>
          <span>{item.label}</span>
          {item.badge && state.screen !== item.id && (
            <span className={styles.navBadge}>{item.badge}</span>
          )}
        </button>
      ))}

      <div className={styles.footer}>
        <div className={styles.avatarRow}>
          <div className={styles.avatar}>😊</div>
          <div>
            <div className={styles.avatarName}>Иван П.</div>
            <div className={styles.avatarStatus}>Активен сейчас</div>
          </div>
        </div>
      </div>
    </nav>
  )
}
