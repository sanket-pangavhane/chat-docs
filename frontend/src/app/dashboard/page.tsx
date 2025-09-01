'use client';

import { useQuery } from '@tanstack/react-query';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { FileText, MessageSquare, Upload, TrendingUp } from 'lucide-react';
import { documentService } from '@/services/documents';
import { chatService } from '@/services/chat';

export default function DashboardPage() {
  const { data: documents } = useQuery({
    queryKey: ['documents'],
    queryFn: documentService.getDocuments,
  });

  const { data: sessions } = useQuery({
    queryKey: ['chat-sessions-with-messages'],
    queryFn: chatService.getSessionsWithLastMessage,
  });

  const stats = [
    {
      title: 'Total Documents',
      value: documents?.total || 0,
      icon: FileText,
      color: 'text-blue-600',
      bgColor: 'bg-blue-50',
    },
    {
      title: 'Chat Sessions',
      value: sessions?.length || 0,
      icon: MessageSquare,
      color: 'text-green-600',
      bgColor: 'bg-green-50',
    },
    {
      title: 'Storage Used',
      value: `${Math.round((documents?.documents?.reduce((acc, doc) => acc + doc.file_size, 0) || 0) / 1024 / 1024)} MB`,
      icon: Upload,
      color: 'text-purple-600',
      bgColor: 'bg-purple-50',
    },
    {
      title: 'This Month',
      value: documents?.documents?.filter(doc => 
        new Date(doc.upload_date).getMonth() === new Date().getMonth()
      ).length || 0,
      icon: TrendingUp,
      color: 'text-orange-600',
      bgColor: 'bg-orange-50',
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Welcome back! Here&apos;s an overview of your ChatDoc.</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => (
          <Card key={stat.title}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium text-gray-600">
                {stat.title}
              </CardTitle>
              <div className={`p-2 rounded-md ${stat.bgColor}`}>
                <stat.icon className={`h-4 w-4 ${stat.color}`} />
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-gray-900">{stat.value}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Recent Documents</CardTitle>
            <CardDescription>Your recently uploaded documents</CardDescription>
          </CardHeader>
          <CardContent>
            {documents?.documents?.slice(0, 5).map((doc) => (
              <div key={doc.id} className="flex items-center space-x-3 py-2">
                <FileText className="h-5 w-5 text-blue-600" />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {doc.filename}
                  </p>
                  <p className="text-xs text-gray-500">
                    {new Date(doc.upload_date).toLocaleDateString()}
                  </p>
                </div>
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                  doc.processing_status === 'completed' 
                    ? 'bg-green-100 text-green-800'
                    : doc.processing_status === 'processing'
                    ? 'bg-yellow-100 text-yellow-800'
                    : doc.processing_status === 'failed'
                    ? 'bg-red-100 text-red-800'
                    : 'bg-gray-100 text-gray-800'
                }`}>
                  {doc.processing_status}
                </span>
              </div>
            )) || (
              <p className="text-gray-500 text-sm">No documents uploaded yet</p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Recent Chats</CardTitle>
            <CardDescription>Your recent chat sessions</CardDescription>
          </CardHeader>
          <CardContent>
            {sessions?.slice(0, 5).map((session) => (
              <div key={session.id} className="flex items-center space-x-3 py-2">
                <MessageSquare className="h-5 w-5 text-green-600" />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {session.documentName}
                  </p>
                  <p className="text-xs text-gray-600 truncate">
                    {session.lastMessage || 'New chat session'}
                  </p>
                  <p className="text-xs text-gray-500">
                    {new Date(session.created_at).toLocaleDateString()}
                  </p>
                </div>
              </div>
            )) || (
              <p className="text-gray-500 text-sm">No chat sessions yet</p>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
