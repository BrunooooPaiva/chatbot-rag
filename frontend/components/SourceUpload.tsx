"use client";

import { useCallback, useEffect, useState } from "react";

import {
  deleteDocument,
  fetchDocuments,
  ingestUrl,
  type DocumentRecord,
  uploadPdf,
} from "@/lib/api";

export function SourceUpload() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadDocuments = useCallback(async () => {
    const data = await fetchDocuments();
    setDocuments(data);
  }, []);

  useEffect(() => {
    loadDocuments().catch(() => setError("Nao foi possivel carregar documentos"));
  }, [loadDocuments]);

  async function handleUpload(file: File | undefined) {
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      await uploadPdf(file);
      await loadDocuments();
    } catch (uploadError) {
      setError(
        uploadError instanceof Error
          ? uploadError.message
          : "Erro no upload",
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleUrlSubmit(event: React.FormEvent) {
    event.preventDefault();
    if (!url.trim()) return;
    setLoading(true);
    setError(null);
    try {
      await ingestUrl(url.trim());
      setUrl("");
      await loadDocuments();
    } catch (urlError) {
      setError(
        urlError instanceof Error ? urlError.message : "Erro ao indexar URL",
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(id: string) {
    setLoading(true);
    setError(null);
    try {
      await deleteDocument(id);
      await loadDocuments();
    } catch (deleteError) {
      setError(
        deleteError instanceof Error
          ? deleteError.message
          : "Erro ao remover documento",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-zinc-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
        <h2 className="text-lg font-semibold">Adicionar conhecimento</h2>
        <p className="mt-1 text-sm text-zinc-500">
          Envie PDFs ou cole URLs para indexar na base pessoal.
        </p>

        <div className="mt-6 grid gap-4 md:grid-cols-2">
          <label className="flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-zinc-300 px-4 py-8 text-center hover:bg-zinc-50 dark:border-zinc-700 dark:hover:bg-zinc-900">
            <span className="text-sm font-medium">Upload de PDF</span>
            <span className="mt-1 text-xs text-zinc-500">
              Arraste ou clique para selecionar
            </span>
            <input
              type="file"
              accept="application/pdf"
              className="hidden"
              disabled={loading}
              onChange={(event) => handleUpload(event.target.files?.[0])}
            />
          </label>

          <form onSubmit={handleUrlSubmit} className="flex flex-col gap-3">
            <input
              value={url}
              onChange={(event) => setUrl(event.target.value)}
              placeholder="https://exemplo.com/artigo"
              className="rounded-xl border border-zinc-300 bg-transparent px-4 py-3 text-sm outline-none ring-emerald-500 focus:ring-2 dark:border-zinc-700"
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading}
              className="rounded-xl bg-zinc-900 px-4 py-3 text-sm font-medium text-white hover:bg-zinc-700 disabled:opacity-60 dark:bg-zinc-100 dark:text-zinc-900"
            >
              Indexar URL
            </button>
          </form>
        </div>

        {error ? (
          <p className="mt-4 text-sm text-red-600 dark:text-red-400">{error}</p>
        ) : null}
      </div>

      <div className="rounded-2xl border border-zinc-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
        <h3 className="text-lg font-semibold">Fontes indexadas</h3>
        <div className="mt-4 space-y-3">
          {documents.length === 0 ? (
            <p className="text-sm text-zinc-500">Nenhum documento indexado ainda.</p>
          ) : (
            documents.map((document) => (
              <div
                key={document.id}
                className="flex flex-col gap-3 rounded-xl border border-zinc-200 p-4 md:flex-row md:items-center md:justify-between dark:border-zinc-800"
              >
                <div>
                  <p className="font-medium">{document.name}</p>
                  <p className="text-xs uppercase tracking-wide text-zinc-500">
                    {document.source_type} · {document.status} ·{" "}
                    {document.chunk_count} chunks
                  </p>
                  {document.error ? (
                    <p className="mt-1 text-xs text-red-500">{document.error}</p>
                  ) : null}
                </div>
                <button
                  type="button"
                  onClick={() => handleDelete(document.id)}
                  disabled={loading}
                  className="rounded-lg border border-red-300 px-3 py-2 text-sm text-red-600 hover:bg-red-50 disabled:opacity-60 dark:border-red-900 dark:text-red-400 dark:hover:bg-red-950"
                >
                  Remover
                </button>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
