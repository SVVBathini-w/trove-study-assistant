import type {
  ChatResponse,
  DocumentUploadResponse,
  SessionCreateResponse,
} from "../types/api";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function parseError(response: Response): Promise<string> {
  try {
    const data = (await response.json()) as { detail?: unknown };

    if (typeof data.detail === "string") {
      return data.detail;
    }

    if (Array.isArray(data.detail)) {
      return data.detail
        .map((item) => {
          if (typeof item === "object" && item !== null && "msg" in item) {
            return String(item.msg);
          }
          return String(item);
        })
        .join(", ");
    }
  } catch {
    // Fall through to the generic status message.
  }

  return `Request failed with status ${response.status}`;
}

async function requestJson<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, options);

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  return response.json() as Promise<T>;
}

export async function createSession(): Promise<SessionCreateResponse> {
  return requestJson<SessionCreateResponse>("/sessions", {
    method: "POST",
  });
}

export async function uploadDocuments(
  sessionId: string,
  files: File[]
): Promise<DocumentUploadResponse> {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));

  return requestJson<DocumentUploadResponse>(
    `/sessions/${sessionId}/documents`,
    {
      method: "POST",
      body: formData,
    }
  );
}

export async function askQuestion(
  sessionId: string,
  question: string
): Promise<ChatResponse> {
  return requestJson<ChatResponse>(`/sessions/${sessionId}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ question }),
  });
}
