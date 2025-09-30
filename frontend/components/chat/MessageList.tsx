import { Message } from '@/types/chat'

interface MessageListProps {
  messages: Message[]
}

export function MessageList({ messages }: MessageListProps) {
  return (
    <div className="flex-1 overflow-y-auto p-4">
      {messages.map((message) => (
        <div key={message.id} className={`mb-4 ${message.role === 'user' ? 'text-right' : 'text-left'}`}>
          <div className={`inline-block p-3 rounded-lg max-w-3xl ${
            message.role === 'user' 
              ? 'bg-cappy-500 text-white' 
              : 'bg-muted text-foreground'
          }`}>
            {message.content}
          </div>
        </div>
      ))}
    </div>
  )
}