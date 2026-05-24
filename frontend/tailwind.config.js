/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        track: {
          bg:      '#0d1117',
          card:    '#161b22',
          border:  '#30363d',
          gold:    '#f0c040',
          green:   '#3fb950',
          red:     '#f85149',
          blue:    '#58a6ff',
          purple:  '#bc8cff',
          orange:  '#f0883e',
          muted:   '#8b949e',
        },
      },
    },
  },
  plugins: [],
}
