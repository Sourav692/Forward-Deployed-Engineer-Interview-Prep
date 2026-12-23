import type { Metadata } from 'next'
import { Analytics } from '@vercel/analytics/next'
import { Inter } from 'next/font/google'
import Link from 'next/link'
import { FOOTER_NAV, NAV, SITE_URL, UTILITY_NAV, reportHref } from '@/lib/editorial'
import { SITE } from '@/lib/registry'
import { SearchDialog } from '@/components/SearchDialog'
import { ThemeToggle } from '@/components/ThemeToggle'
import { BottomBar } from '@/components/shell/BottomBar'
import { Logo } from '@/components/shell/Logo'
import { MobileNav } from '@/components/shell/MobileNav'
import { editorialDisplay } from '@/lib/editorial-fonts'
import { TopNav } from '@/components/shell/TopNav'
import './globals.css'
import '@/components/editorial/editorial.css'

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
})

const footerLink = 'inline-flex min-h-11 min-w-11 items-center text-muted underline-offset-2 hover:text-text hover:underline'
const isAbout = (id: string) => id === 'about' || id === 'changelog'
const FOOTER_COLUMNS = [
  { title: 'Study', items: NAV },
  { title: 'Reference', items: [...FOOTER_NAV.filter((i) => !isAbout(i.id)), ...UTILITY_NAV] },
  { title: 'About', items: FOOTER_NAV.filter((i) => isAbout(i.id)) },
]

export const metadata: Metadata = {
  title: {
    default: `${SITE.name} — ${SITE.tagline}`,
    template: `%s · ${SITE.name}`,
  },
  description: SITE.description,
  // Resolves relative metadata URLs, such as the share image, against production.
  metadataBase: new URL(SITE_URL),
  openGraph: {
    title: `${SITE.name} — ${SITE.tagline}`,
    description: SITE.description,
    type: 'website',
  },
  twitter: { card: 'summary_large_image' },
}

/**
 * Applies the stored theme before first paint. Inline and synchronous on purpose:
 * anything async here means a flash of the wrong theme on every load.
 */
const THEME_SCRIPT = `
try {
  var stored = localStorage.getItem('fd:v1:theme');
  var dark = stored ? stored === 'dark'
    : window.matchMedia('(prefers-color-scheme: dark)').matches;
  if (dark) document.documentElement.classList.add('dark');
} catch (e) {}
`

export default async function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className={`${inter.variable} ${editorialDisplay.variable}`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
      </head>
      {/* Below 768 px the bottom bar is fixed over the viewport; this padding keeps the
          end of every page clear of it. */}
      <body
        className="editorial-page min-h-screen pb-[calc(3.5rem+env(safe-area-inset-bottom))] md:pb-0"
      >
        <a
          href="#main"
          className="shell-chrome no-print sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:rounded-md focus:bg-accent focus:px-3 focus:py-2 focus:text-sm focus:font-semibold focus:text-surface"
        >
          Skip to content
        </a>

        {/* The layout stays a Server Component. Only TopNav, MobileNav, BottomBar,
            SearchDialog and ThemeToggle are Client Components ('use client'). */}
        <header className="shell-chrome no-print sticky top-0 z-30 border-b border-border bg-bg">
          <div className="mx-auto flex h-[3.75rem] max-w-[90rem] items-center gap-2 px-4 sm:px-6 lg:gap-4">
            <MobileNav />
            <Logo />
            <TopNav />
            <div className="ml-auto flex items-center gap-1.5 lg:ml-0">
              <SearchDialog />
              <ThemeToggle />
            </div>
          </div>
        </header>

        <main id="main" className="mx-auto max-w-[90rem] px-4 sm:px-6">
          {children}
        </main>

        <footer className="shell-chrome no-print mt-24 border-t border-border">
          <div className="mx-auto grid max-w-[90rem] gap-8 px-4 py-10 text-sm sm:px-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
            <div>
              <Logo />
              <p className="mt-2 max-w-sm text-muted">{SITE.tagline}. Your answers are stored in this browser only.</p>
            </div>
            <nav aria-label="Footer" className="grid gap-6 sm:grid-cols-3">
              {FOOTER_COLUMNS.map(({ title, items }) => (
                <div key={title}>
                  <h2 className="text-sm font-semibold text-text">{title}</h2>
                  <ul className="mt-1">
                    {items.map((item) => (
                      <li key={item.href}>
                        <Link href={item.href} className={footerLink}>
                          {item.label}
                        </Link>
                      </li>
                    ))}
                    {title === 'About' && (
                      <li>
                        <a href={reportHref()} className={footerLink}>
                          Report an issue
                        </a>
                      </li>
                    )}
                  </ul>
                </div>
              ))}
            </nav>
          </div>
        </footer>

        <BottomBar />
        <Analytics />
      </body>
    </html>
  )
}
