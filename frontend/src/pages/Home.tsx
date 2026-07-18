import { useEffect, useMemo, useState } from "react"
import { AnswerCard } from "../components/AnswerCard"
import { queryNotes } from "../services/api"
import { useConversation } from "../hooks/useConversation"
import { Loader2, MessageCircle, Moon, Sparkles, Sun } from "lucide-react"
import type { AnswerSource } from "../types"

export default function Home() {
  const [question, setQuestion] = useState("")
  const [answer, setAnswer] = useState("")
  const [sources, setSources] = useState<AnswerSource[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [modalSource, setModalSource] = useState<AnswerSource | null>(null)
  const [theme, setTheme] = useState<"light" | "dark">("dark")
  const { history, addEntry } = useConversation()

  useEffect(() => {
    document.documentElement.dataset.theme = theme
  }, [theme])

  const hasHistory = history.length > 0

  const answerSection = useMemo(
    () => ({ answer, sources }),
    [answer, sources],
  )

  async function handleSubmit() {
    setError("")
    if (!question.trim()) {
      setError("Please type a question.")
      return
    }

    setLoading(true)
    try {
      const response = await queryNotes(question.trim())
      setAnswer(response.answer)
      setSources(response.sources)
      addEntry(response)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to get answer")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="brand-row">
          <div className="brand-mark">AI</div>
          <div>
            <p className="brand-title">NoteGPT</p>
            <p className="brand-subtitle">Smart note retrieval for markdown teams</p>
          </div>
        </div>

        <button
          type="button"
          className="theme-toggle"
          onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
          aria-label="Toggle dark mode"
        >
          {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
          <span>{theme === "dark" ? "Light" : "Dark"}</span>
        </button>
      </header>

      <main className="page-shell">
        <section className="hero-panel">
          <div className="hero-copy">
            <p className="eyebrow">Premium AI Notes</p>
            <h1>Ask your markdown files like a real AI teammate.</h1>
            <p className="subtitle">
              Get precise answers from your notes, with source citations and
              transparent chunk references. If the answer is not present, the
              assistant says &ldquo;I don't know.&rdquo;
            </p>
          </div>
          <div className="hero-stats">
            <article>
              <span>4.9 / 5</span>
              <p>Trusted prompt accuracy</p>
            </article>
            <article>
              <span>Markdown native</span>
              <p>Works with any note library</p>
            </article>
            <article>
              <span>Instant answers</span>
              <p>Real-time retrieval from your knowledge base</p>
            </article>
          </div>
        </section>

        <section className="query-panel">
          <div className="query-header">
            <div>
              <p className="panel-eyebrow">Ask your notes</p>
              <h2>Start with a question</h2>
            </div>
            <div className="query-pill">
              <Sparkles size={16} />
              <span>Premium AI workflow</span>
            </div>
          </div>

          <label htmlFor="question" className="visually-hidden">
            Question
          </label>
          <textarea
            id="question"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            rows={5}
            placeholder="What do my notes say about project milestones?"
            aria-label="Ask your notes a question"
          />

          {error && <p className="error">{error}</p>}

          <div className="action-row">
            <button
              type="button"
              className="primary-button"
              onClick={handleSubmit}
              disabled={loading}
            >
              {loading ? (
                <>
                  <Loader2 className="icon-spin" size={18} /> Asking...
                </>
              ) : (
                <>
                  <MessageCircle size={18} /> Ask AI
                </>
              )}
            </button>
            <p className="hint">Keep questions concise for the best answer.</p>
          </div>
        </section>

        <div className="content-grid">
          <div className="answer-shell">
            {answerSection.answer ? (
              <AnswerCard
                answer={answerSection.answer}
                sources={answerSection.sources}
                onOpenSource={setModalSource}
              />
            ) : (
              <section className="blank-state">
                <div className="blank-icon">💡</div>
                <h2>Ready when you are</h2>
                <p>Ask a question to see answer cards, source citations, and history.</p>
              </section>
            )}
          </div>

          <aside className="history-panel">
            <div className="history-header">
              <div>
                <p className="panel-eyebrow">Recent activity</p>
                <h2>History</h2>
              </div>
              <span>{history.length} entries</span>
            </div>

            {hasHistory ? (
              <ul>
                {history.map((entry, index) => (
                  <li key={`${entry.answer}-${index}`}>
                    <p className="history-question">{entry.answer}</p>
                    <div className="history-sources">
                      {entry.sources.map((source) => (
                        <span key={`${source.filename}-${source.chunk_id}`} className="history-badge">
                          {source.filename}
                        </span>
                      ))}
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <div className="empty-history">
                <p>No questions yet. Your conversation history appears here.</p>
              </div>
            )}
          </aside>
        </div>

        {modalSource && (
          <dialog open className="modal">
            <div className="modal-content">
              <div className="modal-top">
                <div>
                  <p className="panel-eyebrow">Source detail</p>
                  <h2>Reference chunk</h2>
                </div>
                <button
                  type="button"
                  className="close-button"
                  onClick={() => setModalSource(null)}
                  aria-label="Close source modal"
                >
                  ×
                </button>
              </div>
              <p className="source-meta">{`${modalSource.filename} · chunk ${modalSource.chunk_id}`}</p>
              {modalSource.chunk_text && (
                <pre className="chunk-preview">{modalSource.chunk_text}</pre>
              )}
            </div>
          </dialog>
        )}
      </main>
    </div>
  )
}
