export const CANDIDATES = [
  {
    id: 1,
    name: 'Алина',
    age: 27,
    city: 'Москва',
    job: 'Дизайнер',
    emoji: '👩‍🎨',
    state: 'new', // new | liked | skipped | match | chat | cooldown | blocked
    compat: { lifestyle: 88, leisure: 74, activity: 91 },
    tags: ['выставки', 'рестораны', 'кино'],
    explain: 'Похожий досуг по вечерам · схожие категории трат на культуру · оба активны в будние вечера',
  },
  {
    id: 2,
    name: 'Мария',
    age: 29,
    city: 'Москва',
    job: 'Разработчик',
    emoji: '👩‍💻',
    state: 'new',
    compat: { lifestyle: 71, leisure: 83, activity: 68 },
    tags: ['кофейни', 'бег', 'театр'],
    explain: 'Оба предпочитают утренние активности · схожие траты на кофейни и книги в выходные',
  },
  {
    id: 3,
    name: 'Катя',
    age: 31,
    city: 'Москва',
    job: 'Нутрициолог',
    emoji: '🌿',
    state: 'match',
    compat: { lifestyle: 95, leisure: 89, activity: 94 },
    tags: ['ЗОЖ', 'путешествия', 'кулинария'],
    explain: 'Очень высокая синхронность ритмов · похожие места досуга в выходные · схожий подход к питанию',
  },
  {
    id: 4,
    name: 'Дарья',
    age: 25,
    city: 'СПб',
    job: 'Музыкант',
    emoji: '🎵',
    state: 'cooldown',
    compat: { lifestyle: 55, leisure: 60, activity: 72 },
    tags: ['концерты', 'книги'],
    explain: 'Некоторые пересечения в досуге · разные ритмы активности',
  },
]

export const CONVERSATIONS = {
  3: [
    { id: 1, from: 'them', text: 'Привет! Увидела, что мы оба любим японскую кухню 🍜', time: '18:42' },
    { id: 2, from: 'me',   text: 'Да! Кстати, знаю место в Хамовниках — там лучший рамен в городе', time: '18:44' },
    { id: 3, from: 'them', text: 'Серьёзно? Надо попробовать. Ты там часто бываешь?', time: '18:45' },
    { id: 4, from: 'me',   text: 'Раз в пару недель точно. Можем сходить как-нибудь 🙂', time: '18:47' },
  ],
}

export const AUDIT_LOG = [
  { time: '2025-03-13 18:47', event: 'msg.sent',          detail: 'conv_04 → msg_id:208',                                ok: true },
  { time: '2025-03-13 18:45', event: 'match.open',         detail: 'user_01 ↔ user_04 → conv_04',                       ok: true },
  { time: '2025-03-13 18:44', event: 'interaction.like',   detail: 'user_01 → candidate_04',                             ok: true },
  { time: '2025-03-13 18:30', event: 'feed.served',        detail: '7 candidates · ml_score applied · cooldown filter', ok: true },
  { time: '2025-03-13 17:12', event: 'interaction.skip',   detail: 'user_01 → candidate_03 → cooldown_48h set',         ok: true },
  { time: '2025-03-13 16:55', event: 'report.submitted',   detail: 'user_01 → candidate_07 · reason: spam',              ok: false },
  { time: '2025-03-13 16:55', event: 'block.applied',      detail: 'candidate_07 → state: blocked · repeat: prohibited', ok: true },
]

export const REPORT_REASONS = [
  'Спам или мошенничество',
  'Оскорбительное поведение',
  'Фейковый профиль',
  'Нежелательные сообщения',
  'Другое',
]

export const INTERESTS = [
  'рестораны', 'кино', 'театр', 'бег', 'путешествия',
  'кулинария', 'выставки', 'концерты', 'книги', 'ЗОЖ', 'кофейни', 'спорт',
]
