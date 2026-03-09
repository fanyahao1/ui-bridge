import React from 'react'
import RootLayout from './layout'

describe('RootLayout', () => {
  it('suppresses expected hydration warnings on body', () => {
    const element = RootLayout({ children: <div>content</div> })

    expect(element.props.children.props.suppressHydrationWarning).toBe(true)
  })
})
