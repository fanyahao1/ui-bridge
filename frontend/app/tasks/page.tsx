import Link from 'next/link'

import { fetchTasks } from '../../lib/api'
import { TaskList } from '../../components/task-list'

export default async function TasksPage() {
  const tasks = await fetchTasks()

  return (
    <main>
      <Link href="/" className="cr-button">
        Back to Home
      </Link>
      <h1>Tasks</h1>
      <TaskList tasks={tasks} />
    </main>
  )
}
