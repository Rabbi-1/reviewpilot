export default function Home() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center gap-4 bg-slate-950 px-6 text-center font-sans text-white">
      <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
        ReviewPilot
      </h1>
      <p className="text-balance text-lg text-slate-400">
        AI-powered code reviews for public GitHub pull requests.
      </p>
    </main>
  );
}
