export default {
  darkMode: ['class'],
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      keyframes: {
        'accordion-down': {
          from: { height: '0' },
          to: { height: 'var(--radix-accordion-content-height)' },
        },
        'accordion-up': {
          from: { height: 'var(--radix-accordion-content-height)' },
          to: { height: '0' },
        },
      },
      animation: {
        'accordion-down': 'accordion-down 0.2s ease-out',
        'accordion-up': 'accordion-up 0.2s ease-out',
      },
      colors: {
        background: 'var(--surface)',
        foreground: 'var(--text)',
        primary: { DEFAULT: 'var(--accent)', foreground: '#fff' },
        secondary: { DEFAULT: 'var(--canvas)', foreground: 'var(--text)' },
        accent: { DEFAULT: 'var(--accent-soft)', foreground: 'var(--text)' },
        muted: { DEFAULT: 'var(--canvas)', foreground: 'var(--muted)' },
        border: 'var(--border)',
        input: 'var(--border)',
        ring: 'var(--accent)',
        card: { DEFAULT: 'var(--surface)', foreground: 'var(--text)' },
        destructive: { DEFAULT: '#d83445', foreground: '#fff' },
        sidebar: {
          DEFAULT: 'hsl(var(--sidebar-background))',
          foreground: 'hsl(var(--sidebar-foreground))',
          primary: 'hsl(var(--sidebar-primary))',
          'primary-foreground': 'hsl(var(--sidebar-primary-foreground))',
          accent: 'hsl(var(--sidebar-accent))',
          'accent-foreground': 'hsl(var(--sidebar-accent-foreground))',
          border: 'hsl(var(--sidebar-border))',
          ring: 'hsl(var(--sidebar-ring))',
        },
      },
    },
  },
  plugins: [],
}
