"use client";

import { FormEvent, useMemo, useState } from "react";
import ReactMarkdown from "react-markdown";
import { Bot, ExternalLink, Loader2, Search, Send, Sparkles } from "lucide-react";

import { streamResearch } from "@/services/research";
import type { ResearchDepth, ResearchResponse, SearchResult } from "@/types/research";

const examples = [
  "Compare Pinecone vs ChromaDB for enterprise RAG systems",
  "Evaluate Vercel vs Railway for deploying full-stack AI apps",
  "Research agentic workflow frameworks for production SaaS teams",
];

export function ResearchWorkspace() {
  const [query, setQuery] = useState(examples[0]);
  const [depth, setDepth] = useState<ResearchDepth>("medium");
  const [isRunning, setIsRunning] = useState(false);
  const [progress, setProgress] = useState<string[]>([]);
  const [tasks, setTasks] = useState<string[]>([]);
  const [result, setResult] = useState<ResearchResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const sources = useMemo(() => dedupeSources(result?.sources ?? []), [result]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!query.trim() || isRunning) return;

    setIsRunning(true);
    setError(null);
    setResult(null);
    setProgress([]);
    setTasks([]);

    try {
      await streamResearch(query.trim(), depth, (eventData) => {
        if (eventData.event === "progress") {
          setProgress((items) => [...items, eventData.message]);
          if (eventData.data?.tasks) {
            setTasks(eventData.data.tasks);
          }
        }
        if (eventData.event === "complete" && eventData.data) {
          setResult(eventData.data as ResearchResponse);
          setProgress((items) => [...items, "Final report ready"]);
        }
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setIsRunning(false);
    }
  }

  return (
    <main className="min-h-screen bg-mist">
      <div className="mx-auto flex min-h-screen w-full max-w-7xl flex-col px-4 py-5 sm:px-6 lg:px-8">
        <header className="flex items-center justify-between border-b border-line pb-4">
          <div className="flex items-center gap-3">
            <div className="grid size-10 place-items-center rounded-md bg-ink text-white">
              <Bot className="size-5" aria-hidden="true" />
            </div>
            <div>
              <h1 className="text-xl font-semibold tracking-normal">MultiMind AI</h1>
              <p className="text-sm text-slate-600">Parallel research, synthesized with citations.</p>
            </div>
          </div>
          <div className="hidden items-center gap-2 rounded-md border border-line bg-white px-3 py-2 text-sm text-slate-600 sm:flex">
            <Sparkles className="size-4 text-signal" aria-hidden="true" />
            LangGraph research workflow
          </div>
        </header>

        <section className="grid flex-1 gap-5 py-5 lg:grid-cols-[390px_1fr]">
          <aside className="flex flex-col gap-4">
            <form onSubmit={handleSubmit} className="rounded-lg border border-line bg-white p-4 shadow-soft">
              <label htmlFor="query" className="text-sm font-medium text-slate-700">
                Research query
              </label>
              <textarea
                id="query"
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                rows={6}
                className="mt-2 w-full resize-none rounded-md border border-line bg-white p-3 text-sm leading-6 outline-none ring-signal/20 transition focus:ring-4"
                placeholder="Ask for a comparison, market scan, technical evaluation..."
              />

              <div className="mt-3 grid grid-cols-[1fr_auto] gap-3">
                <select
                  value={depth}
                  onChange={(event) => setDepth(event.target.value as ResearchDepth)}
                  className="rounded-md border border-line bg-white px-3 py-2 text-sm outline-none ring-signal/20 focus:ring-4"
                  aria-label="Research depth"
                >
                  <option value="quick">Quick</option>
                  <option value="medium">Medium</option>
                  <option value="deep">Deep</option>
                </select>
                <button
                  type="submit"
                  disabled={isRunning}
                  className="inline-flex min-w-32 items-center justify-center gap-2 rounded-md bg-signal px-4 py-2 text-sm font-semibold text-white transition hover:bg-[#286c5a] disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {isRunning ? <Loader2 className="size-4 animate-spin" /> : <Send className="size-4" />}
                  Run
                </button>
              </div>
            </form>

            <div className="rounded-lg border border-line bg-white p-4">
              <div className="mb-3 flex items-center gap-2 text-sm font-semibold">
                <Search className="size-4 text-signal" aria-hidden="true" />
                Examples
              </div>
              <div className="flex flex-col gap-2">
                {examples.map((item) => (
                  <button
                    key={item}
                    type="button"
                    onClick={() => setQuery(item)}
                    className="rounded-md border border-line px-3 py-2 text-left text-sm text-slate-700 transition hover:border-signal hover:text-ink"
                  >
                    {item}
                  </button>
                ))}
              </div>
            </div>

            <ProgressPanel progress={progress} tasks={tasks} isRunning={isRunning} />
          </aside>

          <section className="min-h-[680px] rounded-lg border border-line bg-white shadow-soft">
            {error ? <ErrorState message={error} /> : null}
            {!result && !error ? <EmptyState isRunning={isRunning} /> : null}
            {result ? (
              <div className="grid h-full lg:grid-cols-[1fr_300px]">
                <article className="min-w-0 border-b border-line p-5 lg:border-b-0 lg:border-r">
                  <ReactMarkdown className="prose prose-slate max-w-none">{result.report}</ReactMarkdown>
                </article>
                <SourcesPanel sources={sources} citations={result.citations} />
              </div>
            ) : null}
          </section>
        </section>
      </div>
    </main>
  );
}

function EmptyState({ isRunning }: { isRunning: boolean }) {
  return (
    <div className="flex h-full min-h-[640px] flex-col items-center justify-center px-6 text-center">
      <div className="grid size-14 place-items-center rounded-md bg-mist text-signal">
        {isRunning ? <Loader2 className="size-6 animate-spin" /> : <Search className="size-6" />}
      </div>
      <h2 className="mt-4 text-2xl font-semibold">{isRunning ? "Research in progress" : "Ready for research"}</h2>
      <p className="mt-2 max-w-md text-sm leading-6 text-slate-600">
        {isRunning
          ? "The planner, parallel research workers, summarizer, and synthesizer are moving through the workflow."
          : "Enter a question on the left and MultiMind AI will build a structured report with citations."}
      </p>
    </div>
  );
}

function ProgressPanel({ progress, tasks, isRunning }: { progress: string[]; tasks: string[]; isRunning: boolean }) {
  return (
    <div className="rounded-lg border border-line bg-white p-4">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-sm font-semibold">Progress</h2>
        {isRunning ? <Loader2 className="size-4 animate-spin text-signal" /> : null}
      </div>
      {tasks.length ? (
        <div className="mb-3">
          <p className="mb-2 text-xs font-medium uppercase text-slate-500">Plan</p>
          <div className="space-y-2">
            {tasks.map((task) => (
              <div key={task} className="rounded-md bg-mist px-3 py-2 text-xs text-slate-700">
                {task}
              </div>
            ))}
          </div>
        </div>
      ) : null}
      <div className="space-y-2">
        {(progress.length ? progress : ["Waiting for a research run"]).slice(-8).map((item, index) => (
          <div key={`${item}-${index}`} className="flex gap-2 text-sm text-slate-600">
            <span className="mt-2 size-1.5 shrink-0 rounded-full bg-signal" />
            <span>{item}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

function SourcesPanel({ sources, citations }: { sources: SearchResult[]; citations: string[] }) {
  return (
    <aside className="p-4">
      <h2 className="text-sm font-semibold">Sources</h2>
      <p className="mt-1 text-xs text-slate-500">{citations.length} citation links collected</p>
      <div className="mt-4 space-y-3">
        {sources.map((source) => (
          <a
            key={source.url}
            href={source.url}
            target="_blank"
            rel="noreferrer"
            className="block rounded-md border border-line p-3 transition hover:border-signal"
          >
            <div className="flex items-start justify-between gap-2">
              <h3 className="line-clamp-2 text-sm font-medium">{source.title}</h3>
              <ExternalLink className="mt-0.5 size-4 shrink-0 text-slate-400" />
            </div>
            <p className="mt-2 line-clamp-3 text-xs leading-5 text-slate-600">{source.content}</p>
            <span className="mt-2 inline-flex rounded-sm bg-mist px-2 py-1 text-xs text-slate-600">{source.source}</span>
          </a>
        ))}
      </div>
    </aside>
  );
}

function ErrorState({ message }: { message: string }) {
  return (
    <div className="p-5">
      <div className="rounded-md border border-red-200 bg-red-50 p-4 text-sm text-red-700">{message}</div>
    </div>
  );
}

function dedupeSources(sources: SearchResult[]) {
  const seen = new Set<string>();
  return sources.filter((source) => {
    if (seen.has(source.url)) return false;
    seen.add(source.url);
    return true;
  });
}
