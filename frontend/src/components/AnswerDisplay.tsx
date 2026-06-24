import type { ChatResponse } from "../types/api";

type AnswerDisplayProps = {
  response: ChatResponse | null;
  isLoading: boolean;
};

export function AnswerDisplay({ response, isLoading }: AnswerDisplayProps) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-soft">
      <h2 className="text-xl font-semibold text-ink">Answer</h2>

      {isLoading && (
        <div className="mt-5 rounded-lg bg-slate-50 p-4">
          <div className="h-4 w-2/3 animate-pulse rounded bg-slate-200" />
          <div className="mt-3 h-4 w-full animate-pulse rounded bg-slate-200" />
          <div className="mt-3 h-4 w-5/6 animate-pulse rounded bg-slate-200" />
        </div>
      )}

      {!isLoading && !response && (
        <p className="mt-4 text-sm leading-6 text-slate-600">
          Your answer will appear here after you upload documents and submit a
          question.
        </p>
      )}

      {!isLoading && response && (
        <div className="mt-4 space-y-6">
          <p className="whitespace-pre-wrap text-base leading-7 text-slate-800">
            {response.answer}
          </p>

          {response.citations.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
                Citations
              </h3>
              <ul className="mt-3 space-y-3">
                {response.citations.map((citation) => (
                  <li
                    key={citation.chunk_id}
                    className="rounded-lg border border-slate-200 bg-slate-50 p-4"
                  >
                    <p className="text-sm font-semibold text-slate-800">
                      {citation.filename}, page {citation.page}
                    </p>
                    <p className="mt-2 text-sm leading-6 text-slate-600">
                      {citation.snippet}
                    </p>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </section>
  );
}
