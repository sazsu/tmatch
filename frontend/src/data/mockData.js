export const interestOptions = [
  'рестораны', 'кино', 'театр', 'бег', 'путешествия',
  'кулинария', 'выставки', 'концерты', 'книги', 'ЗОЖ',
  'фотография', 'музыка', 'йога', 'танцы', 'настолки',
]

const avatarUrl = (seed, bg) =>
  `https://api.dicebear.com/7.x/avataaars/svg?seed=${seed}&backgroundColor=${bg}&radius=50`

export const MOCK_CARDS = [
  { id: 'mc1', user_id: 'mc1', fullname: 'Анна Смирнова',      logo_url: avatarUrl('anna',   'ffdfbf'), age: 23, city: 'Москва',           interests: ['кино', 'путешествия', 'йога'] },
  { id: 'mc2', user_id: 'mc2', fullname: 'Мария Петрова',      logo_url: avatarUrl('maria',  'b6e3f4'), age: 25, city: 'Санкт-Петербург', interests: ['музыка', 'кулинария', 'книги'] },
  { id: 'mc3', user_id: 'mc3', fullname: 'Дарья Козлова',      logo_url: avatarUrl('daria',  'd1d4f9'), age: 22, city: 'Москва',           interests: ['театр', 'выставки', 'ЗОЖ'] },
  { id: 'mc4', user_id: 'mc4', fullname: 'Екатерина Новикова', logo_url: avatarUrl('katya',  'c0aede'), age: 27, city: 'Казань',            interests: ['бег', 'фотография', 'концерты'] },
  { id: 'mc5', user_id: 'mc5', fullname: 'Ольга Соколова',     logo_url: avatarUrl('olga',   'ffd5dc'), age: 24, city: 'Москва',           interests: ['настолки', 'книги', 'кулинария'] },
  { id: 'mc6', user_id: 'mc6', fullname: 'Полина Белова',      logo_url: avatarUrl('polina', 'f9c0ab'), age: 26, city: 'Новосибирск',      interests: ['рестораны', 'танцы', 'концерты'] },
]

export const MOCK_CHATS = [
  { id: 'mock-chat-1', chat_owner: 'preview', chat_member: 'mc1', partnerId: 'mc1', partnerName: 'Анна Смирнова',      partnerPhoto: avatarUrl('anna',  'ffdfbf') },
  { id: 'mock-chat-2', chat_owner: 'preview', chat_member: 'mc2', partnerId: 'mc2', partnerName: 'Мария Петрова',      partnerPhoto: avatarUrl('maria', 'b6e3f4') },
  { id: 'mock-chat-3', chat_owner: 'preview', chat_member: 'mc3', partnerId: 'mc3', partnerName: 'Дарья Козлова',      partnerPhoto: avatarUrl('daria', 'd1d4f9') },
]

export const MOCK_MESSAGES = {
  'mock-chat-1': [
    { id: 'msg-1-1', owner_id: 'mc1',     content: 'Привет! Ты тоже любишь путешествия?',                   created_at: '2024-03-15T10:30:00Z' },
    { id: 'msg-1-2', owner_id: 'preview', content: 'Да! Только что вернулся из Тбилиси',                    created_at: '2024-03-15T10:32:00Z' },
    { id: 'msg-1-3', owner_id: 'mc1',     content: 'Ого, как там было? Давно хочу съездить',                created_at: '2024-03-15T10:33:00Z' },
    { id: 'msg-1-4', owner_id: 'preview', content: 'Потрясающе! Особенно старый город и еда — очень советую', created_at: '2024-03-15T10:35:00Z' },
    { id: 'msg-1-5', owner_id: 'mc1',     content: 'Слушай, может кофе как-нибудь? Хочу послушать подробнее', created_at: '2024-03-15T11:00:00Z' },
  ],
  'mock-chat-2': [
    { id: 'msg-2-1', owner_id: 'mc2',     content: 'Привет! Вижу ты тоже любишь кино',      created_at: '2024-03-14T18:00:00Z' },
    { id: 'msg-2-2', owner_id: 'preview', content: 'Привет! Да, особенно артхаус',           created_at: '2024-03-14T18:05:00Z' },
    { id: 'msg-2-3', owner_id: 'mc2',     content: 'О, я тоже! Видел новый фильм Звягинцева?', created_at: '2024-03-14T18:07:00Z' },
  ],
  'mock-chat-3': [
    { id: 'msg-3-1', owner_id: 'mc3',     content: 'Добрый день! Приятно познакомиться',  created_at: '2024-03-13T09:00:00Z' },
    { id: 'msg-3-2', owner_id: 'preview', content: 'И вам! Давно занимаешься ЗОЖ?',       created_at: '2024-03-13T09:10:00Z' },
  ],
}
