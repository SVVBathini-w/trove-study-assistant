export function Header() {
  return (
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl flex-col gap-6 px-5 py-10 sm:px-6 lg:px-8">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-500">
            Advanced RAG workspace
          </p>
          <h1 className="mt-3 text-4xl font-semibold tracking-tight text-ink sm:text-5xl">
            Trove
          </h1>
        </div>
        <p className="max-w-2xl text-base leading-7 text-slate-600">
          Upload study material, ask direct questions, and review sourced answers
          from your current document session.
        </p>
      </div>
    </header>
  );
}
