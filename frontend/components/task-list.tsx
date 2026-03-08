import Link from 'next/link'

import type { TaskSummary } from '../lib/api'

export function TaskList({ tasks }: { tasks: TaskSummary[] }) {
  return (
    <ul>
      {tasks.map((task) => (
        <li key={task.task.id}>
          <Link href={`/tasks/${encodeURIComponent(task.task.id)}`}>
            <strong>{task.task.label}</strong>
          </Link>
          <div>{task.task.id}</div>
          {task.task.description ? <p>{task.task.description}</p> : null}
        </li>
      ))}
    </ul>
  )
}
