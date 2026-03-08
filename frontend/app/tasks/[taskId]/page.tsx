import { ManagerNav } from '../../../components/manager-nav'
import { TaskConfigForm } from '../../../components/task-config-form'
import { fetchTaskSchema } from '../../../lib/api'

export default async function TaskDetailPage({ params }: { params: Promise<{ taskId: string }> }) {
  const { taskId } = await params
  const schema = await fetchTaskSchema(decodeURIComponent(taskId))

  return (
    <main>
      <h1>{decodeURIComponent(taskId)}</h1>
      <ManagerNav schema={schema} />
      <TaskConfigForm schema={schema} />
    </main>
  )
}
