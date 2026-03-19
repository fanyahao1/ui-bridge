import Link from 'next/link'

import { ManagerNav } from '../../../components/manager-nav'
import { TaskConfigForm } from '../../../components/task-config-form'
import { fetchTaskSchema } from '../../../lib/api'

export default async function TaskDetailPage({ params }: { params: Promise<{ taskId: string }> }) {
  const { taskId } = await params
  const decodedTaskId = decodeURIComponent(taskId)
  const schema = await fetchTaskSchema(decodedTaskId)

  return (
    <main>
      <Link href="/tasks" className="cr-button">
        Back to Tasks
      </Link>
      <h1>{decodedTaskId}</h1>
      <ManagerNav schema={schema} />
      <TaskConfigForm schema={schema} taskId={decodedTaskId} />
    </main>
  )
}
