'use client'

import { motion } from 'framer-motion'
import { Sparkles, Brain, Zap } from 'lucide-react'

export function WelcomeScreen() {
  const features = [
    {
      icon: Brain,
      title: "Intelligent Processing",
      description: "Advanced ML algorithms enhance every response"
    },
    {
      icon: Zap,
      title: "Lightning Fast",
      description: "Optimized for speed and efficiency"
    },
    {
      icon: Sparkles,
      title: "Context Aware",
      description: "RAG technology for relevant, contextual answers"
    }
  ]

  return (
    <div className="flex flex-col items-center justify-center h-full p-8 text-center">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="max-w-2xl"
      >
        {/* Logo/Header */}
        <div className="mb-8">
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.2, type: "spring", stiffness: 200 }}
            className="w-20 h-20 mx-auto mb-4 bg-gradient-to-br from-cappy-400 to-cappy-600 rounded-2xl flex items-center justify-center"
          >
            <Sparkles className="w-10 h-10 text-white" />
          </motion.div>
          
          <h1 className="text-4xl font-bold text-foreground mb-2">
            Hey there, I'm{' '}
            <span className="bg-gradient-to-r from-cappy-500 to-cappy-600 bg-clip-text text-transparent">
              Cappy
            </span>
          </h1>
          
          <p className="text-lg text-muted-foreground">
            Your intelligent AI assistant with advanced reasoning capabilities
          </p>
        </div>

        {/* Features */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          {features.map((feature, index) => {
            const Icon = feature.icon
            return (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.4 + index * 0.1 }}
                className="p-4 rounded-lg border border-border hover:border-cappy-200 transition-colors"
              >
                <Icon className="w-8 h-8 text-cappy-500 mx-auto mb-3" />
                <h3 className="font-semibold text-foreground mb-2">{feature.title}</h3>
                <p className="text-sm text-muted-foreground">{feature.description}</p>
              </motion.div>
            )
          })}
        </div>

        {/* Call to Action */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.8 }}
          className="text-muted-foreground"
        >
          <p className="mb-2">Ask me anything to get started!</p>
          <p className="text-sm">You have 1000 tokens per day • Resets daily</p>
        </motion.div>
      </motion.div>
    </div>
  )
}