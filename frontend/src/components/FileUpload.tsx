import type { FormEvent } from "react";
import type { DocumentInfo } from "../types/api";

type FileUploadProps = {
  documents: DocumentInfo[];
  isUploading: boolean;
  onUpload: (files: File[]) => Promise<void>;
};

export function FileUpload({
  documents,
  isUploading,
  onUpload,
}: FileUploadProps) {
  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const input = event.currentTarget.elements.namedItem("files");

    if (!(input instanceof HTMLInputElement) || !input.files?.length) {
      return;
    }

    await onUpload(Array.from(input.files));
    event.currentTarget.reset();
  }

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-soft">
      <div className="mb-5">
        <h2 className="text-xl font-semibold text-ink">Upload files</h2>
        <p className="mt-1 text-sm text-slate-600">
          Add PDF, TXT, or Markdown files before asking questions.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <label className="block">
          <span className="sr-only">Choose files</span>
          <input
            name="files"
            type="file"
            multiple
            accept=".pdf,.txt,.md"
            disabled={isUploading}
            className="block w-full cursor-pointer rounded-lg border border-dashed border-slate-300 bg-slate-50 p-4 text-sm text-slate-700 file:mr-4 file:rounded-md file:border-0 file:bg-ink file:px-4 file:py-2 file:text-sm file:font-semibold file:text-white hover:border-slate-400 disabled:cursor-not-allowed disabled:opacity-60"
          />
        </label>

        <button
          type="submit"
          disabled={isUploading}
          className="inline-flex items-center justify-center rounded-md bg-ink px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-slate-700 disabled:cursor-not-allowed disabled:bg-slate-400"
        >
          {isUploading ? "Uploading..." : "Upload documents"}
        </button>
      </form>

      {documents.length > 0 && (
        <div className="mt-6">
          <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
            Uploaded documents
          </h3>
          <ul className="mt-3 divide-y divide-slate-100 rounded-lg border border-slate-200">
            {documents.map((document) => (
              <li
                key={document.id}
                className="flex flex-col gap-1 px-4 py-3 sm:flex-row sm:items-center sm:justify-between"
              >
                <span className="font-medium text-slate-800">
                  {document.filename}
                </span>
                <span className="text-sm text-slate-500">
                  {document.num_pages} pages | {document.num_chunks} chunks
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
