import Link from 'next/link'

export default function HomePage() {
  return (
    <main>
      <h1>Isaac Lab UI Bridge</h1>
      <ul>
        <li>
          <Link href="/tasks">Browse Tasks</Link>
        </li>
        <li>
          <Link href="/jobs">View Jobs</Link>
        </li>
      </ul>
    </main>
  )
}
