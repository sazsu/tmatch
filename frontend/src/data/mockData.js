export const mockProfiles = [
  {
    id: 1,
    name: 'Алина',
    age: 27,
    city: 'Москва',
    bio: 'Люблю современное искусство',
    photo: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Alina&backgroundColor=b6e3f4',
    interests: ['рестораны', 'выставки', 'кино'],
    compatibility: {
      lifestyle: 88,
      spending: 74,
      activity: 91,
    },
    explanation: 'Похожий досуг по вечерам в будни. Схожие категории трат на развлечения. Активны в похожее время дня.',
    isNew: true,
  },
  {
    id: 2,
    name: 'Мария',
    age: 25,
    city: 'Москва',
    bio: 'Бегаю марафоны и пеку хлеб',
    photo: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Maria&backgroundColor=ffd5dc',
    interests: ['бег', 'кулинария', 'ЗОЖ'],
    compatibility: {
      lifestyle: 72,
      spending: 85,
      activity: 68,
    },
    explanation: 'Похожий ритм трат на продукты. Оба предпочитают активный отдых. Совпадают районы прогулок.',
    isNew: false,
  },
  {
    id: 3,
    name: 'Екатерина',
    age: 29,
    city: 'Санкт-Петербург',
    bio: 'Театр, книги и путешествия',
    photo: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Ekaterina&backgroundColor=c0aede',
    interests: ['театр', 'книги', 'путешествия'],
    compatibility: {
      lifestyle: 65,
      spending: 90,
      activity: 77,
    },
    explanation: 'Высокая совместимость в категориях трат. Похожие предпочтения в досуге. Оба часто посещают культурные мероприятия.',
    isNew: true,
  },
  {
    id: 4,
    name: 'Дарья',
    age: 24,
    city: 'Москва',
    bio: 'Фотограф и кофеман',
    photo: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Darya&backgroundColor=ffdfbf',
    interests: ['концерты', 'кино', 'кулинария'],
    compatibility: {
      lifestyle: 80,
      spending: 66,
      activity: 83,
    },
    explanation: 'Совпадают любимые кофейни. Похожее время активности. Оба часто бывают в одних районах.',
    isNew: false,
  },
];

export const mockMatches = [
  {
    id: 1,
    name: 'Катя',
    photo: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Katya&backgroundColor=b6e3f4',
    online: true,
    lastMessage: 'Привет! Ты тоже...',
    messages: [
      { id: 1, from: 'them', text: 'Привет! Увидела, что мы оба любим японскую кухню', time: '18:42' },
      { id: 2, from: 'me', text: 'Да! Кстати, знаю место в центре — там лучший рамен в городе', time: '18:44' },
      { id: 3, from: 'them', text: 'Серьезно? Надо попробовать. Ты там часто бываешь?', time: '18:45' },
      { id: 4, from: 'me', text: 'Раз в пару недель точно. Можем сходить как-нибудь', time: '18:47' },
    ],
  },
];

export const interestOptions = [
  'рестораны', 'кино', 'театр', 'бег', 'путешествия',
  'кулинария', 'выставки', 'концерты', 'книги', 'ЗОЖ',
  'фотография', 'музыка', 'йога', 'танцы', 'настолки',
];
