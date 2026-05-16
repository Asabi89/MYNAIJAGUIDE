/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./templates/**/*.html'],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#16a34a',
          hover: '#15803d',
          light: '#dcfce7',
          50: '#f0fdf4',
        },
        dash: {
          DEFAULT: '#3454D1',
          hover: '#2a44b0',
          light: '#dbeafe',
          50: '#eff4ff',
        },
        cream: '#FCFBF3',
        ink: '#1a1a2e',
        muted: '#6b7280',
        navy: {
          DEFAULT: '#1e293b',
          50: '#f8fafc',
          100: '#f1f5f9',
          200: '#e2e8f0',
          600: '#475569',
          700: '#334155',
          800: '#1e293b',
          900: '#0f172a',
          950: '#020617',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        heading: ['Satoshi', 'Inter', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
