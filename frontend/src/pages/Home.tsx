import { useMemo, useState } from "react"
import { AnswerCard } from "../components/AnswerCard"
import { queryNotes } from "../services/api"
import { useConversation } from "../hooks/useConversation"
import type { AnswerSource } from "../types"

export default function Home() {
  const [question, setQuestion] = useState("")
  const [answer, setAnswer] = useState("")
  const [sources, setSources] = useState<AnswerSource[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [modalSource, setModalSource] = useState<AnswerSource | null>(null)
  const { history, addEntry } = useConversation()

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
    <main className="page-shell">
      <section className="hero-panel">
        <div>
          <p className="eyebrow">Notes Q&A Assistant</p>
          <h1>Ask questions about your markdown notes.</h1>
          <p className="subtitle">
            Answers come from notes only. If the information is not found,
            the assistant replies with &ldquo;I don't know.&rdquo;
          </p>
        </div>
      </section>

      <section className="query-panel">
        <label htmlFor="question">Question</label>
        <textarea
          id="question"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          rows={4}
          placeholder="Enter a question about your notes"
        />
        <button type="button" onClick={handleSubmit} disabled={loading}>
          {loading ? "Asking…" : "Ask"}
        </button>
        {error && <p className="error">{error}</p>}
      </section>

      {answerSection.answer && (
        <AnswerCard
          answer={answerSection.answer}
          sources={answerSection.sources}
          onOpenSource={setModalSource}
        />
      )}

      {modalSource && (
        <dialog open className="modal">
          <div className="modal-content">
            <h2>Source</h2>
            <p>{`${modalSource.filename} · chunk ${modalSource.chunk_id}`}</p>
            {modalSource.chunk_text && (
              <pre className="chunk-preview">{modalSource.chunk_text}</pre>
            )}
            <button type="button" onClick={() => setModalSource(null)}>
              Close
            </button>
          </div>
        </dialog>
      )}

      {hasHistory && (
        <section className="history-panel">
          <h2>Recent questions</h2>
          <ul>
            {history.map((entry, index) => (
              <li key={`${entry.answer}-${index}`}>
                <strong>{entry.answer}</strong>
                <div>{entry.sources.map((source) => source.filename).join(", ")}</div>
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  )
}
