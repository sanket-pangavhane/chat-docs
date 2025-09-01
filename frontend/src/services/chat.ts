import api from '@/lib/api';
import { ChatSession, ChatResponse, ChatHistoryResponse, SendMessageRequest } from '@/types';

export const chatService = {
  createSession: (documentId: string): Promise<ChatSession> =>
    api.post('/chat/sessions', { document_id: documentId }).then(res => res.data),

  getSessions: (): Promise<ChatSession[]> =>
    api.get('/chat/sessions').then(res => res.data),

  getSessionsWithLastMessage: (): Promise<(ChatSession & { lastMessage?: string; documentName?: string })[]> =>
    api.get('/chat/sessions').then(async res => {
      const sessions = res.data;
      const documents = await api.get('/documents').then(res => res.data.documents);
      
      const sessionsWithMessages = await Promise.all(
        sessions.map(async (session: ChatSession) => {
          try {
            const history = await chatService.getChatHistory(session.id);
            const lastUserMessage = history.messages
              .filter(msg => msg.message_type === 'user')
              .pop();
            
            // Find the document name
            const document = documents.find((doc: { id: string; filename: string }) => doc.id === session.document_id);
            
            return {
              ...session,
              lastMessage: lastUserMessage?.content || 'New chat session',
              documentName: document?.filename || 'Unknown document'
            };
          } catch {
            const document = documents.find((doc: { id: string; filename: string }) => doc.id === session.document_id);
            return {
              ...session,
              lastMessage: 'New chat session',
              documentName: document?.filename || 'Unknown document'
            };
          }
        })
      );
      return sessionsWithMessages;
    }),

  sendMessage: (sessionId: string, message: SendMessageRequest): Promise<ChatResponse> =>
    api.post(`/chat/sessions/${sessionId}/messages`, message).then(res => res.data),

  getChatHistory: (sessionId: string): Promise<ChatHistoryResponse> =>
    api.get(`/chat/sessions/${sessionId}/messages`).then(res => res.data),
};
