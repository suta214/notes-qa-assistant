import type { QueryResponse } from "../types"

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000"

export async function queryNotes(question: string): Promise<QueryResponse> {
  const response = await fetch(`${API_URL}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  })

  if (!response.ok) {
    const errorMessage = await response.text()
    throw new Error(errorMessage || "Failed to fetch answer")
  }

  return response.json()
}
