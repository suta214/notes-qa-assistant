export interface AnswerSource {
  filename: string
  chunk_id: number
  chunk_text?: string
}

export interface QueryResponse {
  answer: string
  sources: AnswerSource[]
}
