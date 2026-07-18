import { BookOpen, ExternalLink } from "lucide-react"
import type { AnswerSource } from "../types"

interface Props {
  answer: string
  sources: AnswerSource[]
  onOpenSource: (source: AnswerSource) => void
}

export function AnswerCard({ answer, sources, onOpenSource }: Props) {
  return (
    <section className="answer-card">
      <div className="answer-card-header">
        <div>
          <p className="panel-eyebrow">AI answer</p>
          <h2>Response</h2>
        </div>
        <div className="answer-icon">
          <BookOpen size={20} />
        </div>
      </div>

      <div className="answer-body">
        <p>{answer}</p>
      </div>

      {sources.length > 0 && (
        <div className="sources">
          <div className="sources-title">
            <p className="panel-eyebrow">Sources</p>
            <ExternalLink size={16} />
          </div>
          <div className="source-grid">
            {sources.map((source) => (
              <button
                key={`${source.filename}-${source.chunk_id}`}
                type="button"
                className="source-badge"
                onClick={() => onOpenSource(source)}
              >
                <span>{source.filename}</span>
                <small>Chunk {source.chunk_id}</small>
              </button>
            ))}
          </div>
        </div>
      )}
    </section>
  )
}
