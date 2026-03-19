'use client'

import React, { useState } from 'react'
import Link from 'next/link'

import type { TaskSummary } from '../lib/api'

interface TaskListProps {
  tasks: TaskSummary[]
  error?: string | null
}

export function TaskList({ tasks, error }: TaskListProps) {
  const [searchQuery, setSearchQuery] = useState('')

  if (error) {
    return (
      <div>
        <p>task registry unavailable</p>
        <button type="button">retry</button>
      </div>
    )
  }

  const filteredTasks = tasks.filter(
    (task) =>
      task.task.id.toLowerCase().includes(searchQuery.toLowerCase()) ||
      task.task.label.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (task.task.description?.toLowerCase().includes(searchQuery.toLowerCase()) ?? false),
  )

  return (
    <div>
      <p>{tasks.length} registered tasks</p>
      <input
        type="text"
        placeholder="search tasks"
        value={searchQuery}
        onChange={(e) => setSearchQuery(e.target.value)}
      />
      {filteredTasks.length === 0 && searchQuery !== '' ? (
        <div>
          <p>no tasks match the current search</p>
          <p>clear the search or browse the full registry</p>
        </div>
      ) : (
        <ul>
          {filteredTasks.map((task) => (
            <li key={task.task.id}>
              <Link href={`/tasks/${encodeURIComponent(task.task.id)}`}>
                <strong>{task.task.label}</strong>
              </Link>
              <div>{task.task.id}</div>
              {task.task.description ? <p>{task.task.description}</p> : null}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
