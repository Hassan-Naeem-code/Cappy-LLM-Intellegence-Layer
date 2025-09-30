import './globals.css'
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Cappy - Your Intelligent AI Assistant',
  description: 'Experience the future of AI conversation with Cappy, an intelligent language model with advanced reasoning capabilities.',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="antialiased">
        {children}
      </body>
    </html>
  )
}