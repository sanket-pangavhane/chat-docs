'use client';

import { useState, useRef, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { 
  MessageSquare, 
  Send, 
  FileText, 
  User, 
  Bot,
  Plus,
  Loader2 
} from 'lucide-react';
import { documentService } from '@/services/documents';
import { chatService } from '@/services/chat';
import { ChatSession } from '@/types';

// Local message type for UI state
interface LocalMessage {
  id: string;
  type: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: string[];
}

// Helper function to group sessions by document
function groupSessionsByDocument(sessions: (ChatSession & { lastMessage?: string; documentName?: string })[]) {
  return sessions.reduce((acc, session) => {
    const docName = session.documentName || 'Unknown document';
    if (!acc[docName]) {
      acc[docName] = [];
    }
    acc[docName].push(session);
    return acc;
  }, {} as Record<string, (ChatSession & { lastMessage?: string; documentName?: string })[]>);
}

export default function ChatPage() {
  const [selectedDocumentId, setSelectedDocumentId] = useState<string>('');
  const [selectedSessionId, setSelectedSessionId] = useState<string>('');
  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState<LocalMessage[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const queryClient = useQueryClient();

  const { data: documents } = useQuery({
    queryKey: ['documents'],
    queryFn: documentService.getDocuments,
  });

  const { data: sessions } = useQuery({
    queryKey: ['chat-sessions-with-messages'],
    queryFn: chatService.getSessionsWithLastMessage,
  });

  const { data: chatHistory } = useQuery({
    queryKey: ['chat-history', selectedSessionId],
    queryFn: () => chatService.getChatHistory(selectedSessionId),
    enabled: !!selectedSessionId,
  });

  const createSessionMutation = useMutation({
    mutationFn: chatService.createSession,
    onSuccess: (session) => {
      setSelectedSessionId(session.id);
      queryClient.invalidateQueries({ queryKey: ['chat-sessions'] });
    },
  });

  const sendMessageMutation = useMutation({
    mutationFn: ({ sessionId, content }: { sessionId: string; content: string }) =>
      chatService.sendMessage(sessionId, { content }),
    onSuccess: (response) => {
      setMessages((prev) => [
        ...prev,
        {
          id: `user-${Date.now()}`,
          type: 'user',
          content: message,
          timestamp: new Date(),
        },
        {
          id: `assistant-${Date.now()}`,
          type: 'assistant',
          content: response.message,
          sources: response.sources,
          timestamp: new Date(),
        },
      ]);
      setMessage('');
      queryClient.invalidateQueries({ queryKey: ['chat-history', selectedSessionId] });
    },
  });

  useEffect(() => {
    if (chatHistory?.messages) {
      setMessages(
        chatHistory.messages.map((msg) => ({
          id: msg.id,
          type: msg.message_type,
          content: msg.content,
          timestamp: new Date(msg.timestamp),
        }))
      );
    }
  }, [chatHistory]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleStartNewChat = () => {
    if (selectedDocumentId) {
      createSessionMutation.mutate(selectedDocumentId);
    }
  };

  const handleSendMessage = () => {
    if (message.trim() && selectedSessionId) {
      sendMessageMutation.mutate({ sessionId: selectedSessionId, content: message });
    }
  };

  const selectedDocument = documents?.documents?.find(doc => doc.id === selectedDocumentId);

  return (
    <div className="h-[calc(100vh-10rem)] flex gap-6">
      {/* Left Sidebar - Document & Session Selection */}
      <div className="w-80 space-y-4">
        {/* Document Selection */}
        <Card className="border-0 shadow-sm">
          <CardHeader className="pb-3">
            <CardTitle className="text-lg font-semibold text-gray-800">Select Document</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {documents?.documents?.map((doc) => (
                <Button
                  key={doc.id}
                  variant={selectedDocumentId === doc.id ? "secondary" : "ghost"}
                  className={`w-full justify-start h-auto p-3 transition-all duration-200 ${
                    selectedDocumentId === doc.id 
                      ? 'bg-blue-50 text-blue-700 border-blue-200 hover:bg-blue-100' 
                      : 'hover:bg-gray-50 text-gray-700'
                  }`}
                  onClick={() => setSelectedDocumentId(doc.id)}
                >
                  <FileText className="mr-3 h-4 w-4" />
                  <span className="truncate text-sm font-medium">{doc.filename}</span>
                </Button>
              )) || (
                <p className="text-gray-500 text-sm">No documents available</p>
              )}
            </div>
            
            {selectedDocumentId && (
              <Button
                className="w-full mt-4 bg-blue-600 hover:bg-blue-700 text-white shadow-sm"
                onClick={handleStartNewChat}
                disabled={createSessionMutation.isPending}
              >
                {createSessionMutation.isPending && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                <Plus className="mr-2 h-4 w-4" />
                New Chat
              </Button>
            )}
          </CardContent>
        </Card>

        {/* Chat Sessions */}
        <Card className="border-0 shadow-sm">
          <CardHeader className="pb-3">
            <CardTitle className="text-lg font-semibold text-gray-800">Chat Sessions</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {sessions && sessions.length > 0 ? (
                Object.entries(groupSessionsByDocument(sessions)).map(([docName, docSessions]) => (
                  <div key={docName} className="space-y-2">
                    <div className="flex items-center space-x-2 px-3 py-2 bg-gradient-to-r from-gray-50 to-gray-100 rounded-lg border">
                      <FileText className="h-4 w-4 text-blue-600" />
                      <span className="text-sm font-medium text-gray-700 truncate">
                        {docName}
                      </span>
                    </div>
                    <div className="space-y-1 ml-2">
                      {docSessions.map((session) => (
                        <Button
                          key={session.id}
                          variant="ghost"
                          className={`w-full justify-start h-auto p-3 text-left transition-all duration-200 rounded-lg ${
                            selectedSessionId === session.id 
                              ? 'bg-green-50 text-green-800 border-green-200 hover:bg-green-100' 
                              : 'hover:bg-gray-50 text-gray-700'
                          }`}
                          onClick={() => setSelectedSessionId(session.id)}
                        >
                          <MessageSquare className="mr-3 h-4 w-4 flex-shrink-0" />
                          <div className="flex flex-col items-start flex-1 min-w-0">
                            <span className="text-sm font-medium truncate w-full">
                              {session.lastMessage || 'New chat session'}
                            </span>
                            <span className="text-xs text-gray-500 mt-1">
                              {new Date(session.created_at).toLocaleDateString()}
                            </span>
                          </div>
                        </Button>
                      ))}
                    </div>
                  </div>
                ))
              ) : (
                <p className="text-gray-500 text-sm">No chat sessions</p>
              )}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {selectedSessionId ? (
          <>
            {/* Chat Header */}
            <Card className="mb-4 border-0 shadow-sm bg-gradient-to-r from-blue-50 to-indigo-50">
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center text-gray-800">
                  <MessageSquare className="mr-3 h-5 w-5 text-blue-600" />
                  <span className="font-semibold">Chat with {selectedDocument?.filename || 'Document'}</span>
                </CardTitle>
              </CardHeader>
            </Card>

            {/* Messages */}
            <Card className="flex-1 flex flex-col border-0 shadow-sm overflow-hidden">
              <CardContent className="flex-1 p-6 overflow-y-auto bg-gray-50/30 min-h-0">
                <div className="space-y-6 pb-4">
                  {messages.map((msg) => (
                    <div
                      key={msg.id}
                      className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
                    >
                      <div className={`flex max-w-[85%] ${msg.type === 'user' ? 'flex-row-reverse' : 'flex-row'} items-start space-x-3`}>
                        <Avatar className={`h-8 w-8 ${msg.type === 'user' ? 'ml-3' : 'mr-3'}`}>
                          <AvatarFallback className={msg.type === 'user' ? 'bg-blue-100 text-blue-600' : 'bg-green-100 text-green-600'}>
                            {msg.type === 'user' ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
                          </AvatarFallback>
                        </Avatar>
                        <div className={`${msg.type === 'user' ? 'text-right' : 'text-left'} flex-1`}>
                          <div
                            className={`inline-block p-4 rounded-2xl shadow-sm max-w-full ${
                              msg.type === 'user'
                                ? 'bg-blue-600 text-white rounded-br-md'
                                : 'bg-white text-gray-800 border border-gray-200 rounded-bl-md'
                            }`}
                          >
                            <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</p>
                          </div>
                          {msg.sources && msg.sources.length > 0 && (
                            <div className="mt-3 p-3 bg-gray-50 rounded-lg border-l-4 border-blue-200">
                              <p className="text-xs font-medium text-gray-600 mb-2">Sources:</p>
                              <ul className="space-y-1">
                                {msg.sources.map((source: string, sourceIndex: number) => (
                                  <li key={`${msg.id}-source-${sourceIndex}`} className="text-xs text-gray-600 flex items-start">
                                    <span className="w-1 h-1 bg-gray-400 rounded-full mt-2 mr-2 flex-shrink-0"></span>
                                    <span>{source}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}
                          <div className="mt-2">
                            <span className="text-xs text-gray-500">{msg.timestamp.toLocaleTimeString()}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                  {sendMessageMutation.isPending && (
                    <div className="flex justify-start">
                      <div className="flex items-start space-x-3">
                        <Avatar className="h-8 w-8">
                          <AvatarFallback className="bg-green-100 text-green-600">
                            <Bot className="h-4 w-4" />
                          </AvatarFallback>
                        </Avatar>
                        <div>
                          <div className="inline-block p-4 rounded-2xl rounded-bl-md bg-white border border-gray-200 shadow-sm">
                            <div className="flex items-center space-x-2">
                              <Loader2 className="h-4 w-4 animate-spin text-blue-600" />
                              <span className="text-sm text-gray-600">Thinking...</span>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                  <div ref={messagesEndRef} />
                </div>
              </CardContent>

              {/* Message Input - Fixed at bottom */}
              <div className="border-t bg-white p-4 flex-shrink-0">
                <div className="flex space-x-3">
                  <Input
                    placeholder="Ask a question about your document..."
                    value={message}
                    onChange={(e) => setMessage(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        handleSendMessage();
                      }
                    }}
                    disabled={sendMessageMutation.isPending}
                    className="flex-1 border-gray-300 focus:border-blue-500 focus:ring-blue-500 rounded-xl px-4 py-3"
                  />
                  <Button 
                    onClick={handleSendMessage} 
                    disabled={!message.trim() || sendMessageMutation.isPending}
                    className="bg-blue-600 hover:bg-blue-700 text-white rounded-xl px-4 py-3 shadow-sm"
                  >
                    <Send className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </Card>
          </>
        ) : (
          <Card className="flex-1 flex items-center justify-center border-0 shadow-sm bg-gradient-to-br from-gray-50 to-blue-50">
            <CardContent className="text-center">
              <div className="bg-blue-100 rounded-full p-4 w-20 h-20 mx-auto mb-6 flex items-center justify-center">
                <MessageSquare className="h-8 w-8 text-blue-600" />
              </div>
              <h3 className="text-xl font-semibold text-gray-800 mb-3">Start a Conversation</h3>
              <p className="text-gray-600 max-w-md">
                Select a document from the sidebar and create a new chat session to begin asking questions about your content.
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
