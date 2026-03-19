import Link from 'next/link'

import { JobList } from '../../components/job-list'
import { fetchJobs } from '../../lib/api'

export default async function JobsPage() {
  const jobs = await fetchJobs()

  return (
    <main>
      <Link href="/" className="cr-button">
        Back
      </Link>
      <h1>Jobs</h1>
      <JobList jobs={jobs} />
    </main>
  )
}
