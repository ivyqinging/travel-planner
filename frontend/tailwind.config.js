/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        // Claude Design color palette
        cream: {
          50: '#FAF9F6',
          100: '#F5F3EE',
          200: '#EDE9E0',
          300: '#E2DBD0',
        },
        warm: {
          400: '#D4A574',
          500: '#C4955F',
          600: '#B5854A',
        },
        ink: {
          900: '#1A1A1A',
          700: '#4A4A4A',
          500: '#6B6B6B',
          400: '#9CA3AF',
        },
        border: {
          light: '#E8E4DD',
          DEFAULT: '#E8E4DD',
        },
      },
      borderRadius: {
        card: '12px',
        button: '10px',
      },
      boxShadow: {
        card: '0 1px 3px rgba(0, 0, 0, 0.06)',
        'card-hover': '0 4px 12px rgba(0, 0, 0, 0.08)',
        elevation: '0 8px 24px rgba(0, 0, 0, 0.08)',
      },
      fontFamily: {
        sans: [
          '-apple-system',
          'BlinkMacSystemFont',
          '"PingFang SC"',
          '"Microsoft YaHei"',
          '"Helvetica Neue"',
          'sans-serif',
        ],
      },
    },
  },
  plugins: [],
};
