import Link from "next/link";

import { SourceUpload } from "@/components/SourceUpload";

export default function DocumentsPage() {
  return (
    <div className="mx-auto flex min-h-screen w-full max-w-5xl flex-col gap-6 px-4 py-8">
      <header className="flex items-center justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.2em] text-emerald-600">
            Base de conhecimento
          </p>
          <h1 className="text-3xl font-semibold">Documentos e URLs</h1>
        </div>
        <Link
          href="/"
          className="rounded-xl border border-zinc-300 px-4 py-2 text-sm font-medium hover:bg-zinc-50 dark:border-zinc-700 dark:hover:bg-zinc-900"
        >
          Voltar ao chat
        </Link>
      </header>

      <SourceUpload />
    </div>
  );
}
