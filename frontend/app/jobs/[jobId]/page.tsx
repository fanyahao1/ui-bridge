import Link from 'next/link'

import { JobDetail } from '../../../components/job-detail'
import { fetchJob, fetchJobLogs } from '../../../lib/api'

export default async function JobDetailPage({ params }: { params: Promise<{ jobId: string }> }) {
  const { jobId } = await params
  const decodedJobId = decodeURIComponent(jobId)
  const [job, logs] = await Promise.all([fetchJob(decodedJobId), fetchJobLogs(decodedJobId)])

  return (
    <main>
      <Link href="/jobs" className="cr-button">
        Back to Jobs
      </Link>
      <JobDetail job={job} logs={logs} />
    </main>
  )
}
