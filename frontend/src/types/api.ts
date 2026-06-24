export type SessionCreateResponse = {
  session_id: string;
  created_at: string;
};

export type DocumentInfo = {
  id: string;
  filename: string;
  num_pages: number;
  num_chunks: number;
};

export type DocumentUploadResponse = {
  session_id: string;
  documents: DocumentInfo[];
};

export type Citation = {
  filename: string;
  page: number;
  chunk_id: string;
  snippet: string;
};

export type ChatResponse = {
  session_id: string;
  answer: string;
  citations: Citation[];
};
