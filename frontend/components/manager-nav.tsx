import type { EditableSchema } from '../lib/api'

export function ManagerNav({ schema }: { schema: EditableSchema }) {
  return (
    <nav aria-label="Schema sections">
      <ul>
        {schema.sections.map((section) => (
          <li key={section.id}>
            <a href={`#${section.id}`}>{section.label}</a>
          </li>
        ))}
      </ul>
    </nav>
  )
}
