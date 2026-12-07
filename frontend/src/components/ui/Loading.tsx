import { Loader2 } from "lucide-react";

export default function Loading({
  message = "Loading your workspace...",
}: {
  message?: string;
}) {
  return (
    <div className="flex min-h-64 flex-col items-center justify-center gap-4">
      <Loader2
        size={32}
        className="animate-spin text-indigo-600"
      />

      <p className="text-sm text-slate-500">
        {message}
      </p>
    </div>
  );
}