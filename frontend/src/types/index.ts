// User types
export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  is_active: boolean;
  created_at: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  first_name: string;
  last_name: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
}

// Document types
export interface Document {
  id: string;
  user_id: string;
  filename: string;
  file_path: string;
  file_size: number;
  file_hash: string;
  processing_status: 'pending' | 'processing' | 'completed' | 'failed';
  upload_date: string;
}

export interface DocumentListResponse {
  documents: Document[];
  total: number;
}

// Chat types
export interface ChatSession {
  id: string;
  user_id: string;
  document_id: string;
  created_at: string;
}

export interface ChatMessage {
  id: string;
  session_id: string;
  user_id: string;
  message_type: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

export interface ChatResponse {
  message: string;
  sources: string[];
}

export interface ChatHistoryResponse {
  messages: ChatMessage[];
  total: number;
}

export interface SendMessageRequest {
  content: string;
}
