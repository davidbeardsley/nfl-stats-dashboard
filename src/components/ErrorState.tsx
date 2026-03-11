import { AlertTriangle } from 'lucide-react';

export default function ErrorState({ message, retry }: { message: string; retry?: () => void }) {
  return (
    <div className="flex flex-col items-center justify-center gap-4 rounded-lg border border-red-200 bg-red-50 p-8 text-center dark:border-red-900 dark:bg-red-950/30">
      <AlertTriangle className="text-red-500" size={40} />
      <p className="text-red-700 dark:text-red-400">{message}</p>
      {retry && (
        <button
          onClick={retry}
          className="rounded-lg bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700"
        >
          Retry
        </button>
      )}
    </div>
  );
}
