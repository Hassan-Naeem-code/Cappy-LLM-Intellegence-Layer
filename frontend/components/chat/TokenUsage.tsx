'use client'

import { TokenUsage as TokenUsageType } from '@/types/chat'
import { motion } from 'framer-motion'

interface TokenUsageProps {
  usage: TokenUsageType
}

export function TokenUsage({ usage }: TokenUsageProps) {
  const percentage = (usage.used / usage.limit) * 100
  const isNearLimit = percentage >= 90

  return (
    <div className="border-b border-border bg-background/95 backdrop-blur">
      <div className="max-w-4xl mx-auto px-4 py-2">
        <div className="flex items-center justify-between text-sm">
          <span className="text-muted-foreground">
            Daily Usage: {usage.used.toLocaleString()} / {usage.limit.toLocaleString()} tokens
          </span>
          
          <div className="flex items-center space-x-2">
            <div className="w-24 h-2 bg-muted rounded-full overflow-hidden">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${percentage}%` }}
                transition={{ duration: 0.5 }}
                className={`h-full rounded-full ${
                  isNearLimit 
                    ? 'bg-red-500' 
                    : percentage > 70 
                    ? 'bg-yellow-500' 
                    : 'bg-cappy-500'
                }`}
              />
            </div>
            <span className={`text-xs font-medium ${
              isNearLimit ? 'text-red-600' : 'text-muted-foreground'
            }`}>
              {Math.round(percentage)}%
            </span>
          </div>
        </div>
      </div>
    </div>
  )
}