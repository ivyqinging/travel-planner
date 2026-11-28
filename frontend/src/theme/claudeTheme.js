/**
 * Claude Design theme constants.
 * These values are mirrored in tailwind.config.js and index.css.
 */

export const colors = {
  bg: {
    primary: '#FAF9F6',
    secondary: '#F5F3EE',
    card: '#FFFFFF',
  },
  text: {
    primary: '#1A1A1A',
    secondary: '#6B6B6B',
    muted: '#9CA3AF',
  },
  accent: {
    primary: '#D4A574',
    hover: '#C4955F',
    active: '#B5854A',
  },
  border: {
    light: '#E8E4DD',
  },
};

export const typography = {
  fontFamily: '-apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif',
  fontWeight: {
    heading: 600,
    body: 400,
  },
  lineHeight: 1.6,
};

export const spacing = {
  pagePadding: '2rem',
  cardPadding: '1.5rem',
  sectionGap: '2rem',
};

export const shadows = {
  card: '0 1px 3px rgba(0, 0, 0, 0.06)',
  cardHover: '0 4px 12px rgba(0, 0, 0, 0.08)',
  elevation: '0 8px 24px rgba(0, 0, 0, 0.08)',
};

export const radii = {
  card: '12px',
  button: '10px',
  full: '9999px',
};

export const transitions = {
  default: 'all 0.2s ease',
  slow: 'all 0.5s ease-out',
};
