/**
 * Formatting utilities for display.
 */

export function formatCurrency(amount) {
  if (amount >= 10000) {
    return `¥${(amount / 10000).toFixed(1)}万`;
  }
  return `¥${amount.toLocaleString('zh-CN')}`;
}

export function formatDate(dateStr) {
  if (!dateStr) return '';
  const d = new Date(dateStr);
  const weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
  const month = d.getMonth() + 1;
  const day = d.getDate();
  return `${month}月${day}日 ${weekdays[d.getDay()]}`;
}

export function formatTime(timeStr) {
  if (!timeStr) return '';
  return timeStr.substring(0, 5);
}

export function formatDuration(minutes) {
  if (minutes < 60) return `${minutes}分钟`;
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return m > 0 ? `${h}小时${m}分钟` : `${h}小时`;
}

export function activityTypeLabel(type) {
  const map = {
    TRANSPORT: '交通',
    SIGHTSEEING: '景点',
    DINING: '用餐',
    REST: '休息',
    SHOPPING: '购物',
    HOTEL: '住宿',
  };
  return map[type] || type;
}

export function activityTypeIcon(type) {
  const map = {
    TRANSPORT: '🚗',
    SIGHTSEEING: '📍',
    DINING: '🍽️',
    REST: '☕',
    SHOPPING: '🛍️',
    HOTEL: '🏨',
  };
  return map[type] || '📌';
}

export function paceLabel(pace) {
  const map = {
    INTENSE: '🏃 特种兵式',
    RELAXED: '🌿 慢节奏',
    MODERATE: '🚶 适中节奏',
  };
  return map[pace] || pace;
}

export function travelStyleLabel(style) {
  const map = {
    NATURE: '🏔️ 自然风光',
    CITY: '🏙️ 城市风光',
    BALANCED: '⚖️ 均衡搭配',
  };
  return map[style] || style;
}

export function foodStyleLabel(style) {
  const map = {
    STREET: '🍢 街边美食',
    FINE_DINING: '🍽️ 高档餐厅',
    MIXED: '🎲 混合体验',
  };
  return map[style] || style;
}

export function accommodationLabel(type) {
  const map = {
    LUXURY: '🏨 豪华酒店',
    FAMILY: '🏠 家庭式住宿',
    BNB: '🏡 特色民宿',
    HOSTEL: '🎒 青年旅舍',
  };
  return map[type] || type;
}
