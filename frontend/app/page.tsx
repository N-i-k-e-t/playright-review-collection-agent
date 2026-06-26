import Link from "next/link";

export default function HomePage() {
  return (
    <main style={{ padding: 24 }}>
      <h1>Automation Platform</h1>
      <p>Overview of jobs, workers, plugins, and results.</p>
      <ul>
        <li><Link href="/jobs">Jobs</Link></li>
        <li><Link href="/workers">Workers</Link></li>
        <li><Link href="/plugins">Plugins</Link></li>
        <li><Link href="/results">Results</Link></li>
        <li><Link href="/logs">Logs</Link></li>
      </ul>
    </main>
  );
}
