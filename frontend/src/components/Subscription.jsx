import { useState } from 'react'
import './Subscription.css'

const PLANS = [
  {
    id: 'trial',
    badge: 'Только 1 раз',
    title: 'Пробная неделя',
    subtitle: 'Попробуй без риска',
    price: '199',
    period: '/ 7 дней',
    cta: 'Попробовать бесплатно',
    accent: false,
    features: [
      { label: 'Просмотр мэтчей', desc: 'Смотри, кто уже лайкнул тебя — без ожидания взаимности' },
      { label: 'Приоритет в выдаче', desc: 'Твоя карточка показывается первой в стеке 7 дней' },
      { label: 'Базовая аналитика', desc: 'Узнай, какие категории интересов привлекают больше всего' },
      { label: 'Отмена последнего свайпа', desc: 'Случайно пропустил? Верни карточку обратно' },
    ],
    note: 'Доступно один раз на аккаунт. Без автопродления.',
  },
  {
    id: 'month',
    badge: 'Популярный',
    title: 'Подписка на месяц',
    subtitle: 'Для серьёзного поиска',
    price: '990',
    period: '/ месяц',
    cta: 'Оформить подписку',
    accent: true,
    features: [
      { label: 'Кто лайкнул тебя', desc: 'Полный список людей, которые уже проявили интерес' },
      { label: 'Приоритет в выдаче', desc: 'Максимальная видимость — твоя карточка всегда наверху' },
      { label: 'Глубокая аналитика', desc: 'Поведенческий портрет: как ты совпадаешь с разными типами людей' },
      { label: 'Безлимитные возвраты', desc: 'Возвращай любые карточки сколько угодно раз' },
      { label: 'Фильтры по образу жизни', desc: 'Ритм трат, активность, районы — настрой выдачу под себя' },
      { label: 'Суперлайк × 5 в неделю', desc: 'Дай понять, что этот человек особенный' },
    ],
    note: 'Автопродление. Отменить можно в любой момент.',
  },
]

export default function Subscription() {
  const [promo, setPromo] = useState({ trial: '', month: '' })
  const [promoApplied, setPromoApplied] = useState({ trial: false, month: false })

  const applyPromo = (planId) => {
    if (promo[planId].trim()) {
      setPromoApplied(prev => ({ ...prev, [planId]: true }))
    }
  }

  return (
    <div className="sub-page">
      <div className="sub-header">
        <h2 className="sub-title">T‑Match <span className="sub-title-accent">Premium</span></h2>
        <p className="sub-desc">Находи людей быстрее — с данными, которые работают за тебя</p>
      </div>

      <div className="sub-plans">
        {PLANS.map(plan => (
          <div key={plan.id} className={`sub-card ${plan.accent ? 'sub-card--accent' : ''}`}>
            <div className="sub-card-badge">{plan.badge}</div>

            <div className="sub-card-top">
              <div>
                <div className="sub-card-title">{plan.title}</div>
                <div className="sub-card-subtitle">{plan.subtitle}</div>
              </div>
              <div className="sub-card-price-block">
                <span className="sub-card-price">
                  {promoApplied[plan.id]
                    ? <><span className="sub-price-old">{plan.price} ₽</span> <span className="sub-price-new">{Math.round(+plan.price * 0.8)} ₽</span></>
                    : <>{plan.price} ₽</>
                  }
                </span>
                <span className="sub-card-period">{plan.period}</span>
              </div>
            </div>

            <div className="sub-features">
              {plan.features.map(f => (
                <div key={f.label} className="sub-feature">
                  <span className="sub-feature-check">✓</span>
                  <div className="sub-feature-text">
                    <span className="sub-feature-label">{f.label}</span>
                    <span className="sub-feature-desc">{f.desc}</span>
                  </div>
                </div>
              ))}
            </div>

            <div className="sub-promo-row">
              <input
                className="sub-promo-input"
                placeholder="Промокод"
                value={promo[plan.id]}
                onChange={e => setPromo(prev => ({ ...prev, [plan.id]: e.target.value }))}
                onKeyDown={e => e.key === 'Enter' && applyPromo(plan.id)}
              />
              <button className="sub-promo-btn" onClick={() => applyPromo(plan.id)}>
                {promoApplied[plan.id] ? '✓' : 'Применить'}
              </button>
            </div>

            <button className={`sub-cta ${plan.accent ? 'sub-cta--accent' : ''}`}>
              {plan.cta}
            </button>

            <p className="sub-note">{plan.note}</p>
          </div>
        ))}
      </div>
    </div>
  )
}