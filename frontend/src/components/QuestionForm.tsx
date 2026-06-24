import type { FormEvent } from "react";

type QuestionFormProps = {
  disabled: boolean;
  isLoading: boolean;
  onSubmit: (question: string) => Promise<void>;
};

export function QuestionForm({
  disabled,
  isLoading,
  onSubmit,
}: QuestionFormProps) {
  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    const question = String(formData.get("question") ?? "").trim();

    if (!question) {
      return;
    }

    await onSubmit(question);
  }

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-soft">
      <div className="mb-5">
        <h2 className="text-xl font-semibold text-ink">Ask a question</h2>
        <p className="mt-1 text-sm text-slate-600">
          Questions are answered from the documents uploaded in this session.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <textarea
          name="question"
          rows={5}
          maxLength={4000}
          disabled={disabled || isLoading}
          placeholder="What are the most important takeaways from these documents?"
          className="w-full resize-y rounded-lg border border-slate-300 px-4 py-3 text-sm text-slate-800 outline-none transition placeholder:text-slate-400 focus:border-ink focus:ring-4 focus:ring-slate-200 disabled:cursor-not-allowed disabled:bg-slate-100"
        />
        <button
          type="submit"
          disabled={disabled || isLoading}
          className="inline-flex items-center justify-center rounded-md bg-ink px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-slate-700 disabled:cursor-not-allowed disabled:bg-slate-400"
        >
          {isLoading ? "Thinking..." : "Submit question"}
        </button>
      </form>
    </section>
  );
}
