/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Manrope', 'system-ui', 'sans-serif'],
        display: ['Sora', 'Manrope', 'system-ui', 'sans-serif'],
      },
      // Light theme. Token names stay the same as the app grows, but the
      // values are tuned for a bright surface:
      //   ink   = primary TEXT colour (now dark)      sand = the page/base surface (now white)
      //   jade  = mint, "good / on track"            sky  = cyan, "near target"
      //   iris  = violet, the primary action colour   line/panel = translucent dark hairlines
      colors: {
        ink: '#171335',
        sand: '#FFFFFF',
        jade: '#11A97A',
        sky: '#0EA5D6',
        amber: '#B4740E',
        coral: '#E0446B',
        iris: { DEFAULT: '#6C56F0', soft: '#5B47E8', deep: '#4433C4' },
        line: 'rgba(23,19,53,0.10)',
        panel: 'rgba(23,19,53,0.055)',
        modal: '#FFFFFF',
      },
      boxShadow: {
        iris: '0 10px 30px -10px rgba(124,108,255,0.65)',
        mint: '0 0 24px -4px rgba(47,230,166,0.7)',
      },
    },
  },
  plugins: [],
}
