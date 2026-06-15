import Link from "next/link";

import { Chat } from "@/components/Chat";

export default function HomePage() {
  return (
    <div className="mx-auto flex min-h-screen w-full max-w-6xl flex-col gap-6 px-4 py-8">
      <header className="flex items-center justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.2em] text-emerald-600">
            Asimov RAG
          </p>
          <h1 className="text-3xl font-semibold">Chatbot de Base Pessoal</h1>
          <p className="mt-2 text-sm text-zinc-500">
            Converse com seus PDFs e páginas indexadas usando Gemini.
          </p>
        </div>
        <Link
          href="/documents"
          className="rounded-xl border border-zinc-300 px-4 py-2 text-sm font-medium hover:bg-zinc-50 dark:border-zinc-700 dark:hover:bg-zinc-900"
        >
          Gerenciar fontes
        </Link>
      </header>

      <div className="min-h-[70vh] flex-1">
        <Chat />
      </div>
    </div>
  );
}
