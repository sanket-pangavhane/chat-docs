'use client';

import { useQuery } from '@tanstack/react-query';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { User, Mail, Calendar } from 'lucide-react';
import { useAuthStore } from '@/store/auth';
import { authService } from '@/services/auth';
import { documentService } from '@/services/documents';
import { chatService } from '@/services/chat';

export default function ProfilePage() {
  const { user, logout } = useAuthStore();

  const { data: currentUser } = useQuery({
    queryKey: ['current-user'],
    queryFn: authService.getCurrentUser,
    initialData: user,
  });

  const { data: documents } = useQuery({
    queryKey: ['documents'],
    queryFn: documentService.getDocuments,
  });

  const { data: sessions } = useQuery({
    queryKey: ['chat-sessions-with-messages'],
    queryFn: chatService.getSessionsWithLastMessage,
  });

  // Calculate total questions asked across all sessions
  const { data: totalQuestions } = useQuery({
    queryKey: ['total-questions'],
    queryFn: async () => {
      if (!sessions) return 0;
      const allHistories = await Promise.all(
        sessions.map(session => chatService.getChatHistory(session.id))
      );
      return allHistories.reduce((total, history) => 
        total + history.messages.filter(msg => msg.message_type === 'user').length, 0
      );
    },
    enabled: !!sessions,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Profile</h1>
        <p className="text-gray-600">Manage your account settings and preferences</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Profile Info */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Profile Information</CardTitle>
            <CardDescription>Your account details and settings</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="flex items-center space-x-4">
              <Avatar className="h-20 w-20">
                <AvatarFallback className="text-lg">
                  {currentUser?.first_name?.charAt(0).toUpperCase() || currentUser?.email?.charAt(0).toUpperCase()}
                </AvatarFallback>
              </Avatar>
              <div>
                <h3 className="text-xl font-semibold">
                  {currentUser?.first_name && currentUser?.last_name 
                    ? `${currentUser.first_name} ${currentUser.last_name}`
                    : currentUser?.email
                  }
                </h3>
                <p className="text-gray-500">User</p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label className="flex items-center text-sm font-medium">
                  <Mail className="mr-2 h-4 w-4" />
                  Email Address
                </Label>
                <p className="text-gray-900">{currentUser?.email}</p>
              </div>

              <div className="space-y-2">
                <Label className="flex items-center text-sm font-medium">
                  <Calendar className="mr-2 h-4 w-4" />
                  Member Since
                </Label>
                <p className="text-gray-900">
                  {currentUser?.created_at ? new Date(currentUser.created_at).toLocaleDateString() : 'N/A'}
                </p>
              </div>

              <div className="space-y-2">
                <Label className="flex items-center text-sm font-medium">
                  <User className="mr-2 h-4 w-4" />
                  Account Status
                </Label>
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                  currentUser?.is_active 
                    ? 'bg-green-100 text-green-800'
                    : 'bg-red-100 text-red-800'
                }`}>
                  {currentUser?.is_active ? 'Active' : 'Inactive'}
                </span>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
            <CardDescription>Account management options</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <Button 
              variant="destructive" 
              className="w-full justify-start"
              onClick={() => {
                logout();
              }}
            >
              <User className="mr-2 h-4 w-4" />
              Sign Out
            </Button>
          </CardContent>
        </Card>
      </div>

      {/* Usage Statistics */}
      <Card>
        <CardHeader>
          <CardTitle>Usage Statistics</CardTitle>
          <CardDescription>Your ChatDoc system usage overview</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <div className="text-2xl font-bold text-blue-600">{documents?.total || 0}</div>
              <div className="text-sm text-gray-600">Documents Uploaded</div>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <div className="text-2xl font-bold text-green-600">{sessions?.length || 0}</div>
              <div className="text-sm text-gray-600">Chat Sessions</div>
            </div>
            <div className="text-center p-4 bg-purple-50 rounded-lg">
              <div className="text-2xl font-bold text-purple-600">{totalQuestions || 0}</div>
              <div className="text-sm text-gray-600">Questions Asked</div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function Label({ children, className, ...props }: Readonly<{ children: React.ReactNode; className?: string; [key: string]: unknown }>) {
  return (
    <label className={`text-sm font-medium ${className}`} {...props}>
      {children}
    </label>
  );
}
