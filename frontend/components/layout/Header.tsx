export function Header() {
  return (
    <header className="border-b border-border bg-background/95 backdrop-blur p-4">
      <div className="max-w-4xl mx-auto flex items-center justify-between">
        <h1 className="text-xl font-semibold">Cappy</h1>
        <div className="text-sm text-muted-foreground">
          Free Plan • 1000 tokens/day
        </div>
      </div>
    </header>
  )
}