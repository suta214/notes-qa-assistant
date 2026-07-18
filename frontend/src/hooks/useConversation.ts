import { useState } from "react"
import type { QueryResponse } from "../types"

export function useConversation() {
  const [history, setHistory] = useState<QueryResponse[]>([])

  function addEntry(entry: QueryResponse) {
    setHistory((current) => [entry, ...current].slice(0, 10))
  }

  return { history, addEntry }
}
