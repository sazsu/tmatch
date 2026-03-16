import { useState } from 'react'
import { createPortal } from 'react-dom'
import logo from '../assets/logo.png'
import './HomeModal.css'

const IconBrain = () => (
  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M12 5a3 3 0 1 0-5.993.142A4 4 0 0 0 5 13l.5 1.5A4.5 4.5 0 0 0 12 19a4.5 4.5 0 0 0 6.5-4.5L19 13a4 4 0 0 0-1.007-7.858A3 3 0 0 0 12 5z"/>
    <path d="M12 13v6"/>
    <path d="M9 9h.01"/>
    <path d="M15 9h.01"/>
    <path d="M9.5 12.5a2.5 2.5 0 0 0 5 0"/>
  </svg>
)

const IconShield = () => (
  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
    <polyline points="9 12 11 14 15 10"/>
  </svg>
)

const IconMap = () => (
  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="12" cy="10" r="3"/>
    <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7z"/>
    <path d="M6 18H3l3-6"/>
    <path d="M18 18h3l-3-6"/>
  </svg>
)

const FEATURES = [
  {
    icon: <IconBrain />,
    title: 'Умный подбор',
    desc: 'Алгоритм анализирует образ жизни, ценности и цели — не только внешность.',
  },
  {
    icon: <IconShield />,
    title: 'Только мэтчи',
    desc: 'Ваш профиль видят лишь те, кому вы тоже понравились. Никакого спама.',
  },
  {
    icon: <IconMap />,
    title: 'План встречи',
    desc: 'AI составляет персональный roadmap первого свидания — шаг за шагом.',
  },
]

const FAQ = [
  {
    q: 'Как работает подбор?',
    a: 'Мы анализируем реальный образ жизни: чем вы занимаетесь, что цените, каких целей ищете. Свайп — это лишь финальный шаг после глубокого matching.',
  },
  {
    q: 'Кто видит мой профиль?',
    a: 'Только те, с кем произошёл взаимный мэтч. До этого момента ваши данные не передаются другим пользователям.',
  },
  {
    q: 'Что такое T-Match план?',
    a: 'После мэтча AI генерирует пошаговый roadmap для первой встречи: формат, темы для разговора, советы — всё под вас двоих.',
  },
  {
    q: 'Это безопасно?',
    a: 'Все данные шифруются. Вы можете заблокировать или пожаловаться на любого пользователя — мы реагируем в течение 24 часов.',
  },
  {
    q: 'Сколько это стоит?',
    a: 'T-Match полностью бесплатный. Все функции доступны без каких-либо платежей и подписок.',
  },
]

function FaqItem({ item }) {
  const [open, setOpen] = useState(false)
  return (
    <div className={`hm-faq-item ${open ? 'hm-faq-item--open' : ''}`}>
      <button className="hm-faq-q" onClick={() => setOpen(v => !v)}>
        <span>{item.q}</span>
        <svg className="hm-faq-chevron" width="18" height="18" viewBox="0 0 24 24"
          fill="none" stroke="currentColor" strokeWidth="2.5"
          strokeLinecap="round" strokeLinejoin="round">
          <polyline points="6 9 12 15 18 9"/>
        </svg>
      </button>
      <div className="hm-faq-a-wrap">
        <p className="hm-faq-a">{item.a}</p>
      </div>
    </div>
  )
}

function HomeModalInner({ onClose, onGoMatches }) {
  return (
    <div className="hm-overlay" onClick={e => e.target === e.currentTarget && onClose()}>
      <div className="hm-sheet">

        {/* Close */}
        <button className="hm-close" onClick={onClose} aria-label="Закрыть">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none"
            stroke="currentColor" strokeWidth="2.5"
            strokeLinecap="round" strokeLinejoin="round">
            <line x1="18" y1="6" x2="6" y2="18"/>
            <line x1="6" y1="6" x2="18" y2="18"/>
          </svg>
        </button>

        {/* Hero */}
        <div className="hm-hero">
          <div className="hm-orb hm-orb--1" />
          <div className="hm-orb hm-orb--2" />
          <div className="hm-logo-wrap">
            <img src={logo} alt="T-Match" className="hm-logo-icon" />
            <h1 className="hm-logo-text">T<span>-Match</span></h1>
          </div>
          <p className="hm-tagline">Знакомства на основе<br/>реального образа жизни</p>
          <div className="hm-stats">
            <div className="hm-stat">
              <span className="hm-stat-num">500K+</span>
              <span className="hm-stat-label">пользователей</span>
            </div>
            <div className="hm-stat-divider"/>
            <div className="hm-stat">
              <span className="hm-stat-num">74K+</span>
              <span className="hm-stat-label">мэтчей</span>
            </div>
            <div className="hm-stat-divider"/>
            <div className="hm-stat">
              <span className="hm-stat-num">98%</span>
              <span className="hm-stat-label">довольны</span>
            </div>
          </div>
        </div>

        {/* Scrollable body */}
        <div className="hm-body">

          {/* Features */}
          <section className="hm-section">
            <h2 className="hm-section-title">Почему T-Match?</h2>
            <div className="hm-features">
              {FEATURES.map((f, i) => (
                <div className="hm-feature" key={i} style={{ animationDelay: `${0.1 + i * 0.08}s` }}>
                  <div className="hm-feature-icon">{f.icon}</div>
                  <div>
                    <h3 className="hm-feature-title">{f.title}</h3>
                    <p className="hm-feature-desc">{f.desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </section>

          {/* FAQ */}
          <section className="hm-section">
            <h2 className="hm-section-title">Частые вопросы</h2>
            <div className="hm-faq">
              {FAQ.map((item, i) => <FaqItem key={i} item={item} />)}
            </div>
          </section>

          {/* CTA */}
          <div className="hm-cta">
            <button className="hm-cta-btn" onClick={() => { onClose(); onGoMatches() }}>
              Начать свайпать →
            </button>
            <p className="hm-cta-note">Полностью бесплатно · Без подписок</p>
          </div>

        </div>
      </div>
    </div>
  )
}

export default function HomeModal(props) {
  return createPortal(<HomeModalInner {...props} />, document.body)
}
