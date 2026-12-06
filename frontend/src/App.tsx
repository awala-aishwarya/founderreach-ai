import { Rocket, CheckCircle2 } from 'lucide-react'

function App() {
  return (
    <main className="min-h-screen flex items-center justify-center bg-slate-950 text-white">
      <div className="text-center p-8">
        <div className="mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-2xl bg-indigo-600">
          <Rocket size={40} />
        </div>

        <h1 className="text-5xl font-bold tracking-tight">
          FounderReach<span className="text-indigo-400"> AI</span>
        </h1>

        <p className="mt-4 text-lg text-slate-400">
          Discover. Connect. Grow.
        </p>

        <div className="mt-8 flex items-center justify-center gap-2 text-emerald-400">
          <CheckCircle2 size={20} />
          Frontend configured successfully
        </div>
      </div>
    </main>
  )
}

export default App