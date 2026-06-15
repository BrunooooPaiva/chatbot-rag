"use client";

import { useState } from "react";

import { CitationBadge } from "@/components/CitationBadge";
import { type ChatMessage, streamChat } from "@/lib/api";

export function Chat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    setError(null);
    setLoading(true);
    setInput("");

    const userMessage: ChatMessage = { role: "user", content: trimmed };
    const history = [...messages, userMessage];
    setMessages([...history, { role: "assistant", content: "" }]);

    let assistantText = "";
    let sources: ChatMessage["sources"] = [];

    try {
      await streamChat(
        trimmed,
        messages,
        (token) => {
          assistantText += token;
          setMessages((current) => {
            const next = [...current];
            next[next.length - 1] = {
              role: "assistant",
              content: assistantText,
              sources,
            };
            return next;
          });
        },
        (nextSources) => {
          sources = nextSources;
          setMessages((current) => {
            const next = [...current];
            next[next.length - 1] = {
              role: "assistant",
              content: assistantText,
              sources: nextSources,
            };
            return next;
          });
        },
      );
    } catch (submitError) {
      setError(
        submitError instanceof Error
          ? submitError.message
          : "Erro ao conversar com o assistente",
      );
      setMessages(messages);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex h-full flex-col rounded-2xl border border-zinc-200 bg-white shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
      <div className="flex-1 space-y-4 overflow-y-auto p-6">
        {messages.length === 0 ? (
          <div className="rounded-xl border border-dashed border-zinc-300 p-8 text-center text-zinc-500 dark:border-zinc-700 dark:text-zinc-400">
            Faça uma pergunta sobre os PDFs e URLs que você indexou.
          </div>
        ) : (
          messages.map((message, index) => (
            <div
              key={`${message.role}-${index}`}
              className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-6 ${
                  message.role === "user"
                    ? "bg-zinc-900 text-white dark:bg-zinc-100 dark:text-zinc-900"
                    : "bg-zinc-100 text-zinc-900 dark:bg-zinc-900 dark:text-zinc-100"
                }`}
              >
                <p className="whitespace-pre-wrap">{message.content}</p>
                {message.sources && message.sources.length > 0 ? (
                  <div className="mt-3 flex flex-wrap gap-2">
                    {message.sources.map((source, sourceIndex) => (
                      <CitationBadge
                        key={`${source.source}-${sourceIndex}`}
                        source={source}
                      />
                    ))}
                  </div>
                ) : null}
              </div>
            </div>
          ))
        )}
      </div>

      <form onSubmit={handleSubmit} className="border-t border-zinc-200 p-4 dark:border-zinc-800">
        {error ? (
          <p className="mb-3 text-sm text-red-600 dark:text-red-400">{error}</p>
        ) : null}
        <div className="flex gap-3">
          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Pergunte algo da sua base..."
            className="flex-1 rounded-xl border border-zinc-300 bg-transparent px-4 py-3 text-sm outline-none ring-emerald-500 focus:ring-2 dark:border-zinc-700"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={loading}
            className="rounded-xl bg-emerald-600 px-5 py-3 text-sm font-medium text-white transition hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading ? "..." : "Enviar"}
          </button>
        </div>
      </form>
    </div>
  );
}
