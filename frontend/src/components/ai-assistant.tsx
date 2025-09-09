'use client';

import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { Badge } from '@/components/ui/badge';
import { Icons } from '@/components/icons';
import { Skeleton } from '@/components/ui/skeleton';

type AgentAction = {
  action_type: string;
  title: string;
  description: string;
  priority: 'low' | 'medium' | 'high';
  metadata?: Record<string, any>;
};

type AISummary = {
  current_footprint_kg: number;
  change_percent: number;
  change_direction: 'up' | 'down' | 'neutral';
  top_category: string;
  suggested_actions: AgentAction[];
};

interface AIAssistantProps {
  userId: string;
}

export function AIAssistant({ userId }: AIAssistantProps) {
  const [isLoading, setIsLoading] = useState(true);
  const [summary, setSummary] = useState<AISummary | null>(null);
  const [actions, setActions] = useState<AgentAction[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState<Array<{role: 'user' | 'ai', content: string}>>([]);
  
  // Connect to WebSocket for real-time updates
  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const ws = new WebSocket(`${protocol}//${window.location.host}/ws/ai/${userId}`);
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setMessages(prev => [...prev, { role: 'ai', content: data.message }]);
    };
    
    return () => ws.close();
  }, [userId]);
  
  // Fetch AI summary and actions
  useEffect(() => {
    const fetchAIData = async () => {
      try {
        setIsLoading(true);
        
        // Fetch summary and actions in parallel
        const [summaryRes, actionsRes] = await Promise.all([
          fetch(`/api/users/${userId}/ai/summary`),
          fetch(`/api/users/${userId}/ai/actions`)
        ]);
        
        if (!summaryRes.ok || !actionsRes.ok) {
          throw new Error('Failed to fetch AI data');
        }
        
        const summaryData = await summaryRes.json();
        const actionsData = await actionsRes.json();
        
        setSummary(summaryData);
        setActions(actionsData);
        setError(null);
      } catch (err) {
        console.error('Error fetching AI data:', err);
        setError('Failed to load AI assistant. Please try again later.');
      } finally {
        setIsLoading(false);
      }
    };
    
    fetchAIData();
    
    // Set up polling every 5 minutes
    const interval = setInterval(fetchAIData, 5 * 60 * 1000);
    return () => clearInterval(interval);
  }, [userId]);
  
  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!message.trim()) return;
    
    const userMessage = message;
    setMessage('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    
    try {
      const response = await fetch(`/api/ai/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ userId, message: userMessage }),
      });
      
      if (!response.ok) throw new Error('Failed to send message');
      
      const data = await response.json();
      setMessages(prev => [...prev, { role: 'ai', content: data.response }]);
    } catch (err) {
      console.error('Error sending message:', err);
      setMessages(prev => [...prev, { 
        role: 'ai', 
        content: 'Sorry, I encountered an error. Please try again later.' 
      }]);
    }
  };
  
  const getPriorityBadge = (priority: string) => {
    switch (priority) {
      case 'high':
        return <Badge variant="destructive">High Priority</Badge>;
      case 'medium':
        return <Badge variant="secondary">Medium Priority</Badge>;
      default:
        return <Badge variant="outline">Low Priority</Badge>;
    }
  };
  
  if (isLoading) {
    return (
      <Card className="w-full max-w-2xl mx-auto">
        <CardHeader>
          <div className="flex items-center space-x-2">
            <Skeleton className="h-8 w-8 rounded-full" />
            <Skeleton className="h-6 w-48" />
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-3/4" />
          <Skeleton className="h-4 w-1/2" />
        </CardContent>
      </Card>
    );
  }
  
  if (error) {
    return (
      <Card className="w-full max-w-2xl mx-auto">
        <CardContent className="p-6 text-center">
          <Icons.alertCircle className="mx-auto h-8 w-8 text-red-500 mb-2" />
          <p className="text-red-500">{error}</p>
          <Button 
            variant="outline" 
            className="mt-4"
            onClick={() => window.location.reload()}
          >
            Retry
          </Button>
        </CardContent>
      </Card>
    );
  }
  
  return (
    <div className="space-y-6">
      {/* AI Summary Card */}
      {summary && (
        <Card>
          <CardHeader>
            <div className="flex items-center space-x-2">
              <Icons.bot className="h-6 w-6 text-green-500" />
              <CardTitle>Your Weekly Sustainability Summary</CardTitle>
            </div>
          </CardHeader>
          <CardContent>
            <div className="grid gap-4 md:grid-cols-2">
              <div>
                <p className="text-sm text-muted-foreground">Current Footprint</p>
                <p className="text-2xl font-bold">
                  {summary.current_footprint_kg.toFixed(1)} kg CO₂e
                </p>
                <div className="flex items-center mt-1">
                  {summary.change_direction === 'down' ? (
                    <Icons.arrowDown className="h-4 w-4 text-green-500 mr-1" />
                  ) : summary.change_direction === 'up' ? (
                    <Icons.arrowUp className="h-4 w-4 text-red-500 mr-1" />
                  ) : (
                    <Icons.minus className="h-4 w-4 text-gray-500 mr-1" />
                  )}
                  <span className={summary.change_direction === 'down' ? 'text-green-500' : 'text-red-500'}>
                    {Math.abs(summary.change_percent).toFixed(1)}% {summary.change_direction} from last week
                  </span>
                </div>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Top Impact Category</p>
                <p className="text-xl font-semibold capitalize">{summary.top_category}</p>
                <p className="text-sm text-muted-foreground mt-2">
                  Focus on reducing your {summary.top_category} footprint for maximum impact.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
      
      {/* Recommended Actions */}
      <div className="space-y-4">
        <h3 className="text-lg font-semibold">Recommended Actions</h3>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {actions.map((action, index) => (
            <Card key={index} className="hover:shadow-md transition-shadow">
              <CardHeader className="pb-2">
                <div className="flex justify-between items-start">
                  <CardTitle className="text-lg">{action.title}</CardTitle>
                  {getPriorityBadge(action.priority)}
                </div>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground mb-3">{action.description}</p>
                <Button variant="outline" size="sm" className="w-full">
                  Learn More
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
      
      {/* Chat Interface */}
      <div className="fixed bottom-8 right-8 z-50">
        {isChatOpen ? (
          <Card className="w-80 h-[500px] flex flex-col">
            <CardHeader className="p-4 border-b flex flex-row items-center justify-between">
              <div className="flex items-center space-x-2">
                <Avatar>
                  <AvatarImage src="/eco-bot-avatar.png" />
                  <AvatarFallback>EB</AvatarFallback>
                </Avatar>
                <div>
                  <p className="font-semibold">EcoBot</p>
                  <p className="text-xs text-muted-foreground">Online</p>
                </div>
              </div>
              <Button 
                variant="ghost" 
                size="icon" 
                onClick={() => setIsChatOpen(false)}
              >
                <Icons.x className="h-4 w-4" />
              </Button>
            </CardHeader>
            <div className="flex-1 p-4 overflow-y-auto space-y-4">
              {messages.length > 0 ? (
                messages.map((msg, i) => (
                  <div 
                    key={i} 
                    className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div 
                      className={`max-w-[80%] rounded-lg px-4 py-2 ${
                        msg.role === 'user' 
                          ? 'bg-primary text-primary-foreground' 
                          : 'bg-muted'
                      }`}
                    >
                      {msg.content}
                    </div>
                  </div>
                ))
              ) : (
                <div className="h-full flex items-center justify-center text-center text-muted-foreground">
                  <div>
                    <Icons.messageCircle className="h-8 w-8 mx-auto mb-2" />
                    <p>Ask me anything about your carbon footprint!</p>
                  </div>
                </div>
              )}
            </div>
            <div className="p-4 border-t">
              <form onSubmit={handleSendMessage} className="flex space-x-2">
                <input
                  type="text"
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  placeholder="Type your message..."
                  className="flex-1 rounded-md border border-input bg-background px-3 py-2 text-sm"
                />
                <Button type="submit" size="icon">
                  <Icons.send className="h-4 w-4" />
                </Button>
              </form>
            </div>
          </Card>
        ) : (
          <Button 
            onClick={() => setIsChatOpen(true)}
            className="rounded-full h-14 w-14 p-0"
          >
            <Icons.messageCircle className="h-6 w-6" />
          </Button>
        )}
      </div>
    </div>
  );
}
