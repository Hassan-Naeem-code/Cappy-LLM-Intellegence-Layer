export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  tokens?: number
  attachments?: Attachment[]
  metadata?: MessageMetadata
}

export interface Attachment {
  id: string
  name: string
  type: 'image' | 'document' | 'audio' | 'video'
  url: string
  size: number
  mimeType: string
}

export interface MessageMetadata {
  model?: string
  processingTime?: number
  confidence?: number
  sources?: Source[]
}

export interface Source {
  id: string
  title: string
  url?: string
  snippet: string
  relevance: number
}

export interface Conversation {
  id: string
  title: string
  messages: Message[]
  createdAt: Date
  updatedAt: Date
  totalTokens: number
}

export interface TokenUsage {
  used: number
  limit: number
  resetAt: Date
}

export interface User {
  id: string
  name: string
  email: string
  plan: 'free' | 'premium'
  tokenUsage: TokenUsage
}

export interface ChatState {
  messages: Message[]
  conversations: Conversation[]
  currentConversationId: string | null
  isLoading: boolean
  tokenUsage: TokenUsage
  user: User | null
}

export interface SendMessageRequest {
  message: string
  conversationId?: string
  attachments?: string[]
}

export interface SendMessageResponse {
  message: Message
  tokensUsed: number
  conversationId: string
}