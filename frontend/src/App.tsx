import { useState } from "react";
import { Alert } from "./components/Alert";
import { AnswerDisplay } from "./components/AnswerDisplay";
import { FileUpload } from "./components/FileUpload";
import { Header } from "./components/Header";
import { QuestionForm } from "./components/QuestionForm";
import { askQuestion, createSession, uploadDocuments } from "./services/apiClient";
import type { ChatResponse, DocumentInfo } from "./types/api";

function App() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [answer, setAnswer] = useState<ChatResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isAsking, setIsAsking] = useState(false);

  async function getOrCreateSession(): Promise<string> {
    if (sessionId) {
      return sessionId;
    }

    const session = await createSession();
    setSessionId(session.session_id);
    return session.session_id;
  }

  async function handleUpload(files: File[]) {
    if (files.length === 0) {
      setError("Choose at least one file to upload.");
      return;
    }

    setError(null);
    setIsUploading(true);

    try {
      const activeSessionId = await getOrCreateSession();
      const response = await uploadDocuments(activeSessionId, files);
      setDocuments((currentDocuments) => [
        ...currentDocuments,
        ...response.documents,
      ]);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not upload the selected files."
      );
    } finally {
      setIsUploading(false);
    }
  }

  async function handleQuestion(question: string) {
    if (documents.length === 0) {
      setError("Upload at least one document before asking a question.");
      return;
    }

    setError(null);
    setIsAsking(true);
    setAnswer(null);

    try {
      const activeSessionId = await getOrCreateSession();
      const response = await askQuestion(activeSessionId, question);
      setAnswer(response);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not get an answer right now."
      );
    } finally {
      setIsAsking(false);
    }
  }

  return (
    <div className="min-h-screen bg-mist">
      <Header />

      <main className="mx-auto grid max-w-6xl gap-6 px-5 py-8 sm:px-6 lg:grid-cols-[0.95fr_1.05fr] lg:px-8">
        <div className="space-y-6">
          {error && <Alert message={error} onDismiss={() => setError(null)} />}
          <FileUpload
            documents={documents}
            isUploading={isUploading}
            onUpload={handleUpload}
          />
          <QuestionForm
            disabled={documents.length === 0}
            isLoading={isAsking}
            onSubmit={handleQuestion}
          />
        </div>

        <AnswerDisplay response={answer} isLoading={isAsking} />
      </main>
    </div>
  );
}

export default App;
