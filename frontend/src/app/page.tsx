export default function Home() {
  return (
    <main className="grid min-h-screen place-content-center gap-3 text-center">
      <h1 className="text-3xl font-semibold tracking-tight">Taskora</h1>
      <p className="text-zinc-400">Development environment</p>
      <a className="underline underline-offset-4" href="/api/health">
        Check API health
      </a>
    </main>
  );
}
