import { useState } from 'react'
import './DatePlanModal.css'

export const MOCK_PLAN = {
  id:                     'mock_plan_001',
  title:                  'План первой встречи',
  subtitle:               'Персональный roadmap знакомства',
  generated_at:           '2026-03-16T12:00:00Z',
  estimated_duration_min: 120,
  tags:                   ['бизнес', 'знакомство', 'нетворкинг'],
  nodes: [
    {
      id:           'intro',
      type:         'start',
      label:        'Знакомство',
      description:  '15-минутный звонок — представиться, обменяться контекстом и убедиться в совместимости целей.',
      duration_min: 15,
      icon:         '👋',
      tip:          'Подготовьте elevator pitch: кто вы, что делаете, чего ищете — не дольше 2 минут.',
      children:     ['prep'],
    },
    {
      id:           'prep',
      type:         'activity',
      label:        'Подготовка',
      description:  'Изучите профиль партнёра и сформулируйте 3 конкретных вопроса до встречи.',
      duration_min: 20,
      icon:         '📋',
      tip:          'Чем точнее вопросы — тем продуктивнее встреча. Избегайте вопросов, ответы на которые есть в профиле.',
      children:     ['format'],
    },
    {
      id:           'format',
      type:         'branch',
      label:        'Формат',
      description:  'Выберите формат встречи исходя из расположения и предпочтений обеих сторон.',
      duration_min: 0,
      icon:         '🔀',
      children:     ['online', 'offline'],
    },
    {
      id:           'online',
      type:         'activity',
      label:        'Онлайн',
      description:  'Видеозвонок в Zoom, Google Meet или Telegram. Включите камеру — это важно для доверия.',
      duration_min: 60,
      icon:         '💻',
      tip:          'Записывайте ключевые тезисы во время звонка — потом будет сложно восстановить.',
      children:     ['debrief'],
    },
    {
      id:           'offline',
      type:         'activity',
      label:        'Офлайн',
      description:  'Встреча в кофейне или переговорной. Нейтральная территория снижает формальный барьер.',
      duration_min: 60,
      icon:         '☕',
      tip:          'Выберите место без фонового шума — детали переговоров должны оставаться конфиденциальными.',
      children:     ['debrief'],
    },
    {
      id:           'debrief',
      type:         'activity',
      label:        'Итоги',
      description:  'Зафиксируйте договорённости письменно в течение 24 часов. Отправьте краткое резюме партнёру.',
      duration_min: 15,
      icon:         '📝',
      tip:          'Письменное резюме встречи — признак профессионализма и снижает риск расхождений в понимании.',
      children:     ['next'],
    },
    {
      id:           'next',
      type:         'end',
      label:        'Следующий шаг',
      description:  'Определите конкретное действие: повторная встреча, обмен документами или пауза для анализа.',
      duration_min: 0,
      icon:         '🎯',
      children:     [],
    },
  ],
}

const NODE_W = 176
const NODE_H = 88
const H_GAP  = 48
const V_GAP  = 72
const PAD    = 24

function typeColor(type) {
  switch (type) {
    case 'start':    return '#4caf50'
    case 'end':      return '#6366f1'
    case 'branch':   return '#f97316'
    default:         return '#f5c518'
  }
}

function buildLayout(rawNodes) {
  if (!rawNodes?.length) return { nodes: [], edges: [], svgW: 0, svgH: 0 }
  const byId = Object.fromEntries(rawNodes.map(n => [n.id, n]))

  // BFS — assign levels (take max level at convergence points)
  const level = {}
  const queue = [[rawNodes[0].id, 0]]
  while (queue.length) {
    const [id, lvl] = queue.shift()
    if (level[id] !== undefined && level[id] >= lvl) continue
    level[id] = lvl
    byId[id]?.children.forEach(cid => queue.push([cid, lvl + 1]))
  }

  // Group by level
  const byLevel = {}
  rawNodes.forEach(n => {
    const lvl = level[n.id] ?? 0
    ;(byLevel[lvl] ??= []).push(n.id)
  })

  // Assign x — centered per level
  const xPos = {}
  Object.values(byLevel).forEach(ids => {
    const span = ids.length * NODE_W + (ids.length - 1) * H_GAP
    ids.forEach((id, i) => { xPos[id] = i * (NODE_W + H_GAP) - span / 2 })
  })

  const allX = rawNodes.map(n => xPos[n.id])
  const minX = Math.min(...allX)
  const maxX = Math.max(...allX) + NODE_W
  const offsetX = -minX + PAD

  const layoutNodes = rawNodes.map(n => ({
    ...n,
    x: xPos[n.id] + offsetX,
    y: (level[n.id] ?? 0) * (NODE_H + V_GAP) + PAD,
    w: NODE_W,
    h: NODE_H,
  }))

  const nodeMap = Object.fromEntries(layoutNodes.map(n => [n.id, n]))

  const edges = []
  rawNodes.forEach(n => {
    const from = nodeMap[n.id]
    n.children.forEach(cid => {
      const to = nodeMap[cid]
      if (from && to) {
        edges.push({
          key:  `${n.id}→${cid}`,
          x1:   from.x + NODE_W / 2,
          y1:   from.y + NODE_H,
          x2:   to.x   + NODE_W / 2,
          y2:   to.y,
          color: typeColor(from.type),
        })
      }
    })
  })

  const maxLevel = Math.max(...rawNodes.map(n => level[n.id] ?? 0))
  const svgW = maxX - minX + 2 * PAD
  const svgH = (maxLevel + 1) * (NODE_H + V_GAP) - V_GAP + 2 * PAD

  return { nodes: layoutNodes, edges, svgW, svgH }
}

function trunc(str, max = 22) {
  return str.length > max ? str.slice(0, max - 1) + '…' : str
}

export default function DatePlanModal({ plan, onClose }) {
  const [selected, setSelected] = useState(null)
  const { nodes, edges, svgW, svgH } = buildLayout(plan.nodes)

  return (
    <div className="dp-overlay" onClick={e => e.target === e.currentTarget && onClose()}>
      <div className="dp-modal">

        {/* ── Header ── */}
        <div className="dp-header">
          <button className="dp-close" onClick={onClose}>←</button>
          <div className="dp-header-center">
            <h2 className="dp-title">{plan.title}</h2>
            <p  className="dp-subtitle">{plan.subtitle}</p>
          </div>
          <div className="dp-header-meta">
            {plan.estimated_duration_min > 0 && (
              <span className="dp-duration">
                ⏱ ~{Math.round(plan.estimated_duration_min / 60)} ч {plan.estimated_duration_min % 60 > 0 ? `${plan.estimated_duration_min % 60} мин` : ''}
              </span>
            )}
            <div className="dp-tags">
              {plan.tags?.map(t => <span key={t} className="dp-tag">{t}</span>)}
            </div>
          </div>
        </div>

        {/* ── Body ── */}
        <div className={`dp-body ${selected ? 'dp-body--split' : ''}`}>

          {/* Graph */}
          <div className="dp-graph-scroll">
            <svg
              width={svgW}
              height={svgH}
              xmlns="http://www.w3.org/2000/svg"
              style={{ display: 'block' }}
            >
              <defs>
                <marker id="dp-arrow" markerWidth="7" markerHeight="7"
                        refX="5" refY="3.5" orient="auto">
                  <polygon points="0 0, 7 3.5, 0 7" fill="#cbd5e1" />
                </marker>
              </defs>

              {/* Edges */}
              {edges.map(e => {
                const my = (e.y1 + e.y2) / 2
                return (
                  <path
                    key={e.key}
                    d={`M ${e.x1} ${e.y1} C ${e.x1} ${my}, ${e.x2} ${my}, ${e.x2} ${e.y2}`}
                    fill="none"
                    stroke="#cbd5e1"
                    strokeWidth="2"
                    markerEnd="url(#dp-arrow)"
                  />
                )
              })}

              {/* Nodes */}
              {nodes.map(node => {
                const sel   = selected?.id === node.id
                const color = typeColor(node.type)
                return (
                  <g
                    key={node.id}
                    onClick={() => setSelected(sel ? null : node)}
                    style={{ cursor: 'pointer' }}
                  >
                    {/* Shadow */}
                    <rect
                      x={node.x + 2} y={node.y + 4}
                      width={node.w} height={node.h}
                      rx="12" fill="rgba(0,0,0,0.06)"
                    />
                    {/* Card */}
                    <rect
                      x={node.x} y={node.y}
                      width={node.w} height={node.h}
                      rx="12"
                      fill="#fff"
                      stroke={sel ? color : '#e2e8f0'}
                      strokeWidth={sel ? 2.5 : 1.5}
                    />
                    {/* Color top strip */}
                    <clipPath id={`dp-clip-${node.id}`}>
                      <rect x={node.x} y={node.y} width={node.w} height={node.h} rx="12" />
                    </clipPath>
                    <rect
                      x={node.x} y={node.y}
                      width={node.w} height={7}
                      fill={color}
                      clipPath={`url(#dp-clip-${node.id})`}
                    />
                    {/* Icon */}
                    <text
                      x={node.x + node.w / 2} y={node.y + 34}
                      textAnchor="middle" fontSize="20" dominantBaseline="middle"
                    >{node.icon}</text>
                    {/* Label */}
                    <text
                      x={node.x + node.w / 2} y={node.y + 57}
                      textAnchor="middle" fontSize="12" fontWeight="600"
                      fill="#1e293b" dominantBaseline="middle"
                    >{trunc(node.label)}</text>
                    {/* Duration */}
                    {node.duration_min > 0 && (
                      <text
                        x={node.x + node.w / 2} y={node.y + 73}
                        textAnchor="middle" fontSize="10" fill="#94a3b8"
                        dominantBaseline="middle"
                      >{node.duration_min} мин</text>
                    )}
                  </g>
                )
              })}
            </svg>
          </div>

          {/* Detail panel */}
          {selected && (
            <div className="dp-detail" style={{ '--dp-color': typeColor(selected.type) }}>
              <button className="dp-detail-close" onClick={() => setSelected(null)}>×</button>
              <div className="dp-detail-icon">{selected.icon}</div>
              <div className="dp-detail-type-bar" />
              <h3 className="dp-detail-label">{selected.label}</h3>
              <p  className="dp-detail-desc">{selected.description}</p>
              {selected.tip && (
                <div className="dp-detail-tip">💡 {selected.tip}</div>
              )}
              {selected.duration_min > 0 && (
                <div className="dp-detail-duration">⏱ {selected.duration_min} мин</div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
