/**
 * Application constants.
 */

export const TRANSPORT_PREFERENCES = [
  { value: 'SMART', label: '🤖 智能推荐' },
  { value: 'FLIGHT', label: '✈️ 飞机' },
  { value: 'TRAIN', label: '🚄 高铁/火车' },
  { value: 'DRIVE', label: '🚗 自驾' },
];

export const BUDGET_RANGES = [
  { value: 'BUDGET', label: '💰 经济型 (¥1000-3000/人)' },
  { value: 'MODERATE', label: '💵 舒适型 (¥3000-8000/人)' },
  { value: 'PREMIUM', label: '💎 高端型 (¥8000-20000/人)' },
  { value: 'LUXURY', label: '👑 奢华型 (¥20000+/人)' },
];

export const ACTIVITY_TYPES = {
  TRANSPORT: { label: '交通', icon: '🚗', color: 'blue' },
  SIGHTSEEING: { label: '景点', icon: '📍', color: 'warm' },
  DINING: { label: '用餐', icon: '🍽️', color: 'green' },
  REST: { label: '休息', icon: '☕', color: 'neutral' },
  SHOPPING: { label: '购物', icon: '🛍️', color: 'yellow' },
  HOTEL: { label: '住宿', icon: '🏨', color: 'blue' },
};

export const POPULAR_CITIES = [
  '北京', '上海', '广州', '深圳', '杭州', '成都', '西安', '南京',
  '重庆', '武汉', '厦门', '昆明', '三亚', '大理', '丽江', '长沙',
  '青岛', '苏州', '桂林', '拉萨', '哈尔滨', '乌鲁木齐',
];
