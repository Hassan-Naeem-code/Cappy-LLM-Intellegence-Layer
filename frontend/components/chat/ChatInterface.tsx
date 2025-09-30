'use client'

import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Send, Paperclip, Image, FileText } from 'lucide-react'
import { Message } from '@/types/chat'
import { useChatStore } from '@/store/chatStore'
import { MessageList } from './MessageList'
import { WelcomeScreen } from './WelcomeScreen'
import { TokenUsage } from './TokenUsage'
import { TypingIndicator } from './TypingIndicator'
import { FileUpload } from './FileUpload'
import toast from 'react-hot-toast'

export default function ChatInterface() {
  const [input, setInput] = useState('')
  const [isUploading, setIsUploading] = useState(false)
  const textareaRef = useRef<HTMLTextAreaElement>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)
  
  const {
    messages,
    isLoading,
    tokenUsage,
    sendMessage,
    uploadFile,
  } = useChatStore()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return

    if (tokenUsage.used >= tokenUsage.limit) {
      toast.error('Daily token limit reached. Try again tomorrow!')
      return
    }

    const message = input.trim()
    setInput('')
    await sendMessage(message)
  }

  const handleFileUpload = async (files: FileList) => {
    if (files.length === 0) return

    setIsUploading(true)
    try {
      for (const file of Array.from(files)) {
        await uploadFile(file)
      }
      toast.success('Files uploaded successfully!')
    } catch (error) {
      toast.error('Failed to upload files')
    } finally {
      setIsUploading(false)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`
    }
  }, [input])

  const hasMessages = messages.length > 0

  return (
    <div className="flex flex-col h-full">
      {/* Token Usage */}
      <TokenUsage usage={tokenUsage} />

      {/* Messages Area */}
      <div className="flex-1 overflow-hidden">
        {hasMessages ? (
          <MessageList messages={messages} />
        ) : (
          <WelcomeScreen />
        )}
        
        {/* Typing Indicator */}
        <AnimatePresence>
          {isLoading && <TypingIndicator />}
        </AnimatePresence>
      </div>

      {/* Input Area */}
      <div className="border-t border-border bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="max-w-4xl mx-auto p-4">
          <form onSubmit={handleSubmit} className="relative">
            <div className="flex items-end space-x-2">
              {/* File Upload */}
              <div className="flex space-x-1">
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={isLoading || isUploading}
                  className="p-2 rounded-lg hover:bg-muted transition-colors disabled:opacity-50"
                  title="Upload files"
                >
                  <Paperclip className="w-5 h-5" />
                </button>
                
                <input
                  ref={fileInputRef}
                  type="file"
                  multiple
                  accept="image/*,.pdf,.doc,.docx,.txt"
                  onChange={(e) => e.target.files && handleFileUpload(e.target.files)}
                  className="hidden"
                />
              </div>

              {/* Text Input */}
              <div className="flex-1 relative">
                <textarea
                  ref={textareaRef}
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder={
                    tokenUsage.used >= tokenUsage.limit
                      ? "Daily token limit reached..."
                      : "Message Cappy..."
                  }
                  disabled={isLoading || tokenUsage.used >= tokenUsage.limit}
                  className="w-full min-h-[52px] max-h-32 p-3 pr-12 rounded-xl border border-border bg-background resize-none focus:outline-none focus:ring-2 focus:ring-cappy-500 focus:border-transparent disabled:opacity-50 disabled:cursor-not-allowed"
                  rows={1}
                />
                
                {/* Send Button */}
                <button
                  type="submit"
                  disabled={!input.trim() || isLoading || tokenUsage.used >= tokenUsage.limit}
                  className="absolute right-2 bottom-2 p-2 rounded-lg bg-cappy-500 text-white hover:bg-cappy-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  <Send className="w-4 h-4" />
                </button>
              </div>
            </div>

            {/* File Upload Component */}
            <FileUpload
              onFileUpload={handleFileUpload}
              isUploading={isUploading}
            />
          </form>

          {/* Usage Warning */}
          {tokenUsage.used >= tokenUsage.limit * 0.9 && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="mt-2 text-sm text-orange-600 dark:text-orange-400"
            >
              ⚠️ You've used {Math.round((tokenUsage.used / tokenUsage.limit) * 100)}% of your daily tokens
            </motion.div>
          )}
        </div>
      </div>
    </div>
  )
}