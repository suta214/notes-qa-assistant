import type { AnswerSource } from "../types"

interface Props {
  answer: string
  sources: AnswerSource[]
  onOpenSource: (source: AnswerSource) => void
}

export function AnswerCard({ answer, sources, onOpenSource }: Props) {
  return (
    <section className="answer-card">
      <h2>Answer</h2>
      <p>{answer}</p>
      {sources.length > 0 && (
        <div className="sources">
          <h3>Sources</h3>
          <ul>
            {sources.map((source) => (
              <li key={`${source.filename}-${source.chunk_id}`}>
                <button type="button" onClick={() => onOpenSource(source)}>
                  {source.filename} (chunk {source.chunk_id})
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  )
}
