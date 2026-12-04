/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f0fdf6',
          100: '#dcfce8',
          200: '#b9f5d5',
          300: '#7ee8b5',
          400: '#48d28e',
          500: '#24b86e',
          600: '#159857',
          700: '#137a47',
          800: '#15603b',
          900: '#134f32',
          950: '#062d1b',
        },
        accent: {
          50: '#fff7ed',
          100: '#ffedd5',
          200: '#ffd9a8',
          300: '#ffbe6f',
          400: '#ff9a3c',
          500: '#ff7b1c',
          600: '#f05e0d',
          700: '#c7470d',
          800: '#9e3912',
          900: '#7f3012',
          950: '#451507',
        },
        warm: {
          50: '#fefdfb',
          100: '#fdf9f1',
          200: '#faf2e0',
          300: '#f5e8c7',
          400: '#eed7a2',
          500: '#e5c27a',
          600: '#d9a854',
          700: '#bf8c3e',
          800: '#9d7034',
          900: '#7f5c2f',
        }
      },
      fontFamily: {
        display: ['"Onest"', '"PingFang SC"', '"Microsoft YaHei"', 'system-ui', 'sans-serif'],
        body: ['"Inter"', '"PingFang SC"', '"Microsoft YaHei"', 'system-ui', 'sans-serif'],
      },
      animation: {
        'fade-up': 'fadeUp 0.6s cubic-bezier(0.22, 1, 0.36, 1) forwards',
        'fade-in': 'fadeIn 0.4s ease-out forwards',
        'scale-in': 'scaleIn 0.3s cubic-bezier(0.34, 1.56, 0.64, 1) forwards',
        'slide-right': 'slideRight 0.5s cubic-bezier(0.22, 1, 0.36, 1) forwards',
        'shimmer': 'shimmer 2s infinite',
        'float': 'float 6s ease-in-out infinite',
        'pulse-soft': 'pulseSoft 2s ease-in-out infinite',
      },
      keyframes: {
        fadeUp: {
          '0%': { opacity: '0', transform: 'translateY(24px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        scaleIn: {
          '0%': { opacity: '0', transform: 'scale(0.9)' },
          '100%': { opacity: '1', transform: 'scale(1)' },
        },
        slideRight: {
          '0%': { opacity: '0', transform: 'translateX(-16px)' },
          '100%': { opacity: '1', transform: 'translateX(0)' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-12px)' },
        },
        pulseSoft: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.7' },
        },
      },
      boxShadow: {
        'card': '0 1px 3px rgba(0,0,0,0.04), 0 4px 12px rgba(0,0,0,0.04)',
        'card-hover': '0 2px 6px rgba(0,0,0,0.06), 0 8px 24px rgba(0,0,0,0.06)',
        'glass': '0 8px 32px rgba(0,0,0,0.06)',
        'button': '0 2px 4px rgba(21,152,87,0.2)',
        'button-hover': '0 4px 12px rgba(21,152,87,0.3)',
      },
      borderRadius: {
        '2.5xl': '20px',
        '3.5xl': '28px',
      },
    },
  },
  plugins: [],
}
