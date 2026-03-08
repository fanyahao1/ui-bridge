import { buildApiUrl } from './api'

describe('api client', () => {
  it('builds api urls from configured base url', () => {
    expect(buildApiUrl('/api/tasks', 'http://localhost:8000')).toBe('http://localhost:8000/api/tasks')
  })
})
