import React from 'react'

export const metadata = {
  title: 'Isaac Lab UI Bridge',
  description: 'Standalone UI for launching and monitoring Isaac Lab training jobs.',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body suppressHydrationWarning>{children}</body>
    </html>
  )
}
