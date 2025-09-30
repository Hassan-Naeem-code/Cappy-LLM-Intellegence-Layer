'use client'

import { useState } from 'react'

export default function HomePage() {
  const [message, setMessage] = useState('')
  const [isFirstTime, setIsFirstTime] = useState(true)
  const [messages, setMessages] = useState<Array<{id: number, role: string, content: string}>>([])

  const handleSendMessage = () => {
    if (!message.trim()) return
    
    setIsFirstTime(false)
    
    const newMessage = {
      id: Date.now(),
      role: 'user',
      content: message
    }
    
    setMessages(prev => [...prev, newMessage])
    setMessage('')
    
    // Simulate response
    setTimeout(() => {
      const response = {
        id: Date.now() + 1,
        role: 'assistant',
        content: `Thanks for your message! I'm Cappy, your intelligent AI assistant. I'm processing your request: "${newMessage.content}" with my advanced intelligence layer. How can I help you further?`
      }
      setMessages(prev => [...prev, response])
    }, 1000)
  }

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSendMessage()
    }
  }

  return (
    <div className="flex h-screen bg-gray-50 text-gray-900">
      {/* Sidebar */}
      <div className="w-64 bg-white border-r border-gray-200 flex-shrink-0">
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-orange-500 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">C</span>
            </div>
            <h1 className="text-lg font-semibold text-gray-900">Cappy AI</h1>
          </div>
        </div>
        
        {/* Chat History */}
        <div className="p-4">
          <button className="w-full text-left px-3 py-2 rounded-lg hover:bg-gray-100 transition-colors">
            <div className="text-sm text-gray-600">New Chat</div>
          </button>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col">
        {/* Welcome Screen or Chat Messages */}
        {isFirstTime && messages.length === 0 ? (
          <div className="flex-1 flex flex-col items-center justify-center p-8">
            <div className="max-w-2xl text-center">
              <div className="w-16 h-16 bg-orange-500 rounded-2xl flex items-center justify-center mx-auto mb-6">
                <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
                </svg>
              </div>
              
              <h1 className="text-4xl font-bold text-gray-900 mb-2">
                Hey there, I&apos;m <span className="text-orange-500">Cappy</span>
              </h1>
              
              <p className="text-lg text-gray-600 mb-8">
                Your intelligent AI assistant with advanced reasoning capabilities
              </p>

              {/* Feature Cards */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <div className="p-4 border border-gray-200 rounded-lg hover:border-orange-200 transition-colors">
                  <div className="w-8 h-8 text-orange-500 mx-auto mb-3">
                    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                    </svg>
                  </div>
                  <h3 className="font-semibold text-gray-900 mb-2">Intelligent Processing</h3>
                  <p className="text-sm text-gray-600">Advanced ML algorithms enhance every response</p>
                </div>
                
                <div className="p-4 border border-gray-200 rounded-lg hover:border-orange-200 transition-colors">
                  <div className="w-8 h-8 text-orange-500 mx-auto mb-3">
                    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                    </svg>
                  </div>
                  <h3 className="font-semibold text-gray-900 mb-2">Lightning Fast</h3>
                  <p className="text-sm text-gray-600">Optimized for speed and efficiency</p>
                </div>
                
                <div className="p-4 border border-gray-200 rounded-lg hover:border-orange-200 transition-colors">
                  <div className="w-8 h-8 text-orange-500 mx-auto mb-3">
                    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
                    </svg>
                  </div>
                  <h3 className="font-semibold text-gray-900 mb-2">Context Aware</h3>
                  <p className="text-sm text-gray-600">RAG technology for relevant, contextual answers</p>
                </div>
              </div>

              <div className="text-gray-600">
                <p className="mb-2">Ask me anything to get started!</p>
                <p className="text-sm">You have 1000 tokens per day • Resets daily</p>
              </div>
            </div>
          </div>
        ) : (
          <div className="flex-1 overflow-y-auto p-4">
            {messages.map((msg) => (
              <div key={msg.id} className={`mb-4 ${msg.role === 'user' ? 'text-right' : 'text-left'}`}>
                <div className={`inline-block p-3 rounded-lg max-w-3xl ${
                  msg.role === 'user' 
                    ? 'bg-orange-500 text-white' 
                    : 'bg-gray-100 text-gray-900'
                }`}>
                  <div className="whitespace-pre-wrap">{msg.content}</div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Input Area */}
        <div className="border-t border-gray-200 bg-white p-4">
          <div className="max-w-4xl mx-auto">
            <div className="flex items-center space-x-3">
              {/* File Upload */}
              <button className="flex-shrink-0 p-2 rounded-lg hover:bg-gray-100 transition-colors" title="Choose files">
                <svg className="w-5 h-5 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13" />
                </svg>
              </button>

              {/* Text Input Container */}
              <div className="flex-1 relative bg-gray-50 rounded-xl border border-gray-300 focus-within:ring-2 focus-within:ring-orange-500 focus-within:border-transparent">
                <textarea
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Message Cappy..."
                  className="w-full min-h-[52px] max-h-32 p-3 pr-12 bg-transparent border-none resize-none focus:outline-none placeholder-gray-500"
                  rows={1}
                />
                
                {/* Send Button - positioned inside textarea container */}
                <button
                  onClick={handleSendMessage}
                  disabled={!message.trim()}
                  className="absolute right-2 top-1/2 -translate-y-1/2 p-2 rounded-lg bg-orange-500 text-white hover:bg-orange-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}