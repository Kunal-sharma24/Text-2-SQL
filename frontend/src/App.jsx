import { useState } from "react";
import {
  Send,
  Database,
  Code2,
  Table2,
  Clock,
  RotateCcw,
  Sparkles,
  AlertCircle,
  FileText,
  GitBranch,
  MessageSquare,
} from "lucide-react";
import ResultChart from "./components/ResultChart";

const API_base = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

const SAMPLE_QUESTIONS = [
  "Which customers qualify for VIP Gold status based on completed orders?",
  "What is the refund policy for opened Audio products?",
  "Which product category generated the highest completed revenue?",
  "How many orders are in each status?",
];

const ROUTE_STYLES = {
  SQL_ONLY: "bg-indigo-500/15 text-indigo-400 border-indigo-500/30",
  RAG_ONLY: "bg-amber-500/15 text-amber-400 border-amber-500/30",
  HYBRID: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
};

export default function App() {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);

  const handleSubmit = async (e, customQuestion = null) => {
    if (e) e.preventDefault();
    const queryText = (customQuestion ?? question).trim();
    if (!queryText || loading) return;

    setLoading(true);
    setError(null);
    if (customQuestion) setQuestion(customQuestion);

    try {
      const res = await fetch(`${API_base}/api/copilot`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: queryText }),
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || "Query failed.");
      }

      setResult(data);
      setHistory((prev) => [
        {
          question: queryText,
          route: data.route,
          latency_ms: data.latency_ms,
        },
        ...prev.slice(0, 9),
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 flex flex-col">
      {/* Top Navbar */}
      <header className="border-b border-zinc-800 px-6 py-4 flex items-center justify-between bg-zinc-900/60 backdrop-blur">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-indigo-500/20 text-indigo-400">
            <Database className="w-5 h-5" />
          </div>
          <div>
            <h1 className="font-semibold text-base tracking-tight">
              AI Revenue & Operations Copilot
            </h1>
            <p className="text-xs text-zinc-400">
              Hybrid RAG + Text-to-SQL • Agentic Router • Read-Only Guard
            </p>
          </div>
        </div>
        <span className="text-xs px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
          PostgreSQL + Policy Docs
        </span>
      </header>

      {/* Main Split-Pane Layout */}
      <main className="flex-1 grid grid-cols-1 lg:grid-cols-12 gap-6 p-6 max-w-7xl w-full mx-auto">
        {/* Left Pane: Input, Suggestions & History */}
        <section className="lg:col-span-5 flex flex-col gap-5">
          <form
            onSubmit={handleSubmit}
            className="bg-zinc-900 border border-zinc-800 rounded-xl p-4 flex flex-col gap-3"
          >
            <label className="text-xs font-medium text-zinc-400 uppercase tracking-wider flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
              Ask data, policy, or both
            </label>
            <textarea
              rows={3}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="e.g., Which customers qualify for VIP Gold status?"
              className="w-full bg-zinc-950 border border-zinc-800 rounded-lg p-3 text-sm focus:outline-none focus:border-indigo-500 resize-none"
            />
            <button
              type="submit"
              disabled={loading || !question.trim()}
              className="w-full py-2.5 px-4 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed text-sm font-medium flex items-center justify-center gap-2 transition"
            >
              {loading ? (
                <>Routing & Executing...</>
              ) : (
                <>
                  <Send className="w-4 h-4" />
                  Run Copilot Query
                </>
              )}
            </button>
          </form>

          {/* Suggested Prompts */}
          <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-4">
            <h2 className="text-xs font-medium text-zinc-400 uppercase tracking-wider mb-3">
              Try Sample Queries
            </h2>
            <div className="flex flex-col gap-2">
              {SAMPLE_QUESTIONS.map((q) => (
                <button
                  key={q}
                  onClick={() => handleSubmit(null, q)}
                  className="text-left text-xs p-2.5 rounded-lg bg-zinc-950 hover:bg-zinc-800 border border-zinc-800/80 text-zinc-300 transition"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>

          {/* Recent Query History */}
          {history.length > 0 && (
            <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-4">
              <h2 className="text-xs font-medium text-zinc-400 uppercase tracking-wider mb-3">
                Recent History
              </h2>
              <div className="flex flex-col gap-2 max-h-48 overflow-y-auto">
                {history.map((item, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSubmit(null, item.question)}
                    className="text-left text-xs p-2 rounded-lg bg-zinc-950 hover:bg-zinc-800 border border-zinc-800/60 flex justify-between items-center gap-2"
                  >
                    <span className="truncate text-zinc-300">
                      {item.question}
                    </span>
                    <span
                      className={`text-[10px] px-1.5 py-0.5 rounded border shrink-0 ${
                        ROUTE_STYLES[item.route] || ROUTE_STYLES.SQL_ONLY
                      }`}
                    >
                      {item.route}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </section>

        {/* Right Pane: Execution Trace, Answer, Citations, SQL, Chart & Table */}
        <section className="lg:col-span-7 flex flex-col gap-5">
          {error && (
            <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-sm flex items-start gap-2.5">
              <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {!result && !error && (
            <div className="flex-1 bg-zinc-900 border border-zinc-800 border-dashed rounded-xl flex flex-col items-center justify-center p-12 text-center text-zinc-500">
              <GitBranch className="w-10 h-10 mb-3 opacity-40" />
              <p className="text-sm font-medium text-zinc-400">
                Copilot ready
              </p>
              <p className="text-xs mt-1">
                Ask a SQL, policy, or hybrid question to see live routing, citations, and charts.
              </p>
            </div>
          )}

          {result && (
            <>
              {/* Metrics Row */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-3 flex items-center gap-2.5">
                  <GitBranch className="w-4 h-4 text-indigo-400 shrink-0" />
                  <div>
                    <p className="text-xs text-zinc-500">Route</p>
                    <span
                      className={`text-[11px] font-semibold px-1.5 py-0.5 rounded border ${
                        ROUTE_STYLES[result.route] || ROUTE_STYLES.SQL_ONLY
                      }`}
                    >
                      {result.route}
                    </span>
                  </div>
                </div>
                <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-3 flex items-center gap-2.5">
                  <Table2 className="w-4 h-4 text-indigo-400 shrink-0" />
                  <div>
                    <p className="text-xs text-zinc-500">Rows</p>
                    <p className="text-sm font-semibold">{result.row_count}</p>
                  </div>
                </div>
                <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-3 flex items-center gap-2.5">
                  <RotateCcw className="w-4 h-4 text-amber-400 shrink-0" />
                  <div>
                    <p className="text-xs text-zinc-500">Retries</p>
                    <p className="text-sm font-semibold">{result.retries}</p>
                  </div>
                </div>
                <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-3 flex items-center gap-2.5">
                  <Clock className="w-4 h-4 text-emerald-400 shrink-0" />
                  <div>
                    <p className="text-xs text-zinc-500">Latency</p>
                    <p className="text-sm font-semibold">
                      {result.latency_ms} ms
                    </p>
                  </div>
                </div>
              </div>

              {/* Synthesized Answer (RAG / HYBRID) */}
              {result.answer && (
                <div className="bg-zinc-900 border border-emerald-500/30 rounded-xl overflow-hidden">
                  <div className="px-4 py-2.5 border-b border-zinc-800 flex items-center gap-2 text-xs font-medium text-emerald-400">
                    <MessageSquare className="w-4 h-4" />
                    Copilot Answer
                  </div>
                  <div className="p-4 text-sm text-zinc-200 leading-relaxed whitespace-pre-line">
                    {result.answer}
                  </div>
                </div>
              )}

              {/* Policy Citations (RAG / HYBRID) */}
              {result.citations && result.citations.length > 0 && (
                <div className="bg-zinc-900 border border-zinc-800 rounded-xl overflow-hidden">
                  <div className="px-4 py-2.5 border-b border-zinc-800 flex items-center gap-2 text-xs font-medium text-zinc-400">
                    <FileText className="w-4 h-4 text-amber-400" />
                    Retrieved Policy Citations
                  </div>
                  <div className="p-4 flex flex-col gap-2.5">
                    {result.citations.map((c, idx) => (
                      <div
                        key={idx}
                        className="p-3 rounded-lg bg-zinc-950 border border-zinc-800 text-xs"
                      >
                        <div className="flex items-center justify-between mb-1">
                          <span className="font-mono text-amber-400">
                            {c.source}
                          </span>
                          <span className="text-zinc-500">
                            score: {c.score}
                          </span>
                        </div>
                        <p className="text-zinc-300">{c.text}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Generated SQL (SQL / HYBRID) */}
              {result.sql && (
                <div className="bg-zinc-900 border border-zinc-800 rounded-xl overflow-hidden">
                  <div className="px-4 py-2.5 border-b border-zinc-800 flex items-center gap-2 text-xs font-medium text-zinc-400">
                    <Code2 className="w-4 h-4 text-indigo-400" />
                    Generated PostgreSQL Query
                  </div>
                  <pre className="p-4 text-xs text-emerald-300 font-mono overflow-x-auto bg-zinc-950">
                    {result.sql}
                  </pre>
                </div>
              )}

              {/* Auto-Generated Chart */}
              {result.columns?.length > 0 && result.rows?.length > 0 && (
                <ResultChart columns={result.columns} rows={result.rows} />
              )}

              {/* Results Table (SQL / HYBRID) */}
              {result.columns?.length > 0 && result.rows?.length > 0 && (
                <div className="bg-zinc-900 border border-zinc-800 rounded-xl overflow-hidden">
                  <div className="px-4 py-2.5 border-b border-zinc-800 flex items-center gap-2 text-xs font-medium text-zinc-400">
                    <Table2 className="w-4 h-4 text-indigo-400" />
                    Query Results
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm text-left">
                      <thead className="bg-zinc-950 text-zinc-400 text-xs uppercase">
                        <tr>
                          {result.columns.map((col) => (
                            <th key={col} className="px-4 py-3 font-medium">
                              {col}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-zinc-800">
                        {result.rows.map((row, i) => (
                          <tr key={i} className="hover:bg-zinc-800/40">
                            {result.columns.map((col) => (
                              <td
                                key={col}
                                className="px-4 py-3 text-zinc-200"
                              >
                                {String(row[col] ?? "NULL")}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </>
          )}
        </section>
      </main>
    </div>
  );
}