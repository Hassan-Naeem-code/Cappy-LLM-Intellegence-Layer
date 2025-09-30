import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { ChatState, Message, Conversation, TokenUsage, SendMessageRequest } from '@/types/chat'
import { chatAPI } from '@/lib/api'

interface ChatStore extends ChatState {
  // Actions
  sendMessage: (message: string, attachments?: string[]) => Promise<void>
  createConversation: () => void
  selectConversation: (id: string) => void
  deleteConversation: (id: string) => void
  clearMessages: () => void
  uploadFile: (file: File) => Promise<string>
  refreshTokenUsage: () => Promise<void>
}

export const useChatStore = create<ChatStore>()(
  persist(
    (set, get) => ({
      // Initial state
      messages: [],
      conversations: [],
      currentConversationId: null,
      isLoading: false,
      tokenUsage: {
        used: 0,
        limit: 1000,
        resetAt: new Date(Date.now() + 24 * 60 * 60 * 1000), // 24 hours from now
      },
      user: null,

      // Actions
      sendMessage: async (message: string, attachments?: string[]) => {
        const state = get()
        if (state.tokenUsage.used >= state.tokenUsage.limit) {
          throw new Error('Daily token limit exceeded')
        }

        set({ isLoading: true })

        try {
          const userMessage: Message = {
            id: Date.now().toString(),
            role: 'user',
            content: message,
            timestamp: new Date(),
            attachments: attachments?.map(id => ({
              id,
              name: 'File',
              type: 'document' as const,
              url: '',
              size: 0,
              mimeType: '',
            })),
          }

          // Add user message immediately
          set(state => ({
            messages: [...state.messages, userMessage]
          }))

          const request: SendMessageRequest = {
            message,
            conversationId: state.currentConversationId || undefined,
            attachments,
          }

          const response = await chatAPI.sendMessage(request)

          // Add assistant response
          set(state => ({
            messages: [...state.messages, response.message],
            tokenUsage: {
              ...state.tokenUsage,
              used: state.tokenUsage.used + response.tokensUsed,
            },
            currentConversationId: response.conversationId,
          }))

        } catch (error) {
          console.error('Failed to send message:', error)
          throw error
        } finally {
          set({ isLoading: false })
        }
      },

      createConversation: () => {
        const newConversation: Conversation = {
          id: Date.now().toString(),
          title: 'New Chat',
          messages: [],
          createdAt: new Date(),
          updatedAt: new Date(),
          totalTokens: 0,
        }

        set(state => ({
          conversations: [newConversation, ...state.conversations],
          currentConversationId: newConversation.id,
          messages: [],
        }))
      },

      selectConversation: (id: string) => {
        const state = get()
        const conversation = state.conversations.find(c => c.id === id)
        if (conversation) {
          set({
            currentConversationId: id,
            messages: conversation.messages,
          })
        }
      },

      deleteConversation: (id: string) => {
        set(state => ({
          conversations: state.conversations.filter(c => c.id !== id),
          currentConversationId: state.currentConversationId === id ? null : state.currentConversationId,
          messages: state.currentConversationId === id ? [] : state.messages,
        }))
      },

      clearMessages: () => {
        set({ messages: [], currentConversationId: null })
      },

      uploadFile: async (file: File) => {
        try {
          const response = await chatAPI.uploadFile(file)
          return response.fileId
        } catch (error) {
          console.error('Failed to upload file:', error)
          throw error
        }
      },

      refreshTokenUsage: async () => {
        try {
          const usage = await chatAPI.getTokenUsage()
          set({ tokenUsage: usage })
        } catch (error) {
          console.error('Failed to refresh token usage:', error)
        }
      },
    }),
    {
      name: 'cappy-chat-store',
      partialize: (state) => ({
        conversations: state.conversations,
        currentConversationId: state.currentConversationId,
        tokenUsage: state.tokenUsage,
      }),
    }
  )
)