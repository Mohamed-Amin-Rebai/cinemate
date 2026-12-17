import { apiFetch, type GetToken } from "./api";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ??
  "http://localhost:8000";

export interface ChatRequest {
  conversation_id: string;
  message: string;
}

export interface ChatResponse {
  response: string;
}

export async function sendMessage(
  getToken: GetToken,
  data: ChatRequest,
) {
  return apiFetch<ChatResponse>(
    "/chat/",
    {
      method: "POST",
      body: JSON.stringify(data),
      getToken,
    },
  );
}

export async function streamChatMessage(
  getToken: GetToken,
  data: ChatRequest,
  onChunk: (chunk: string) => void,
  onDone: (fullText: string) => void,
  onError: (error: Error) => void,
) {
  try {
    const token = await getToken();
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
    };
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_URL}/chat/stream`, {
      method: "POST",
      headers,
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      const errText = await response.text();
      throw new Error(errText || "Streaming request failed");
    }

    if (!response.body) {
      throw new Error("No response body received for stream");
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let accumulated = "";
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, "\n");
      const lines = buffer.split("\n\n");
      buffer = lines.pop() ?? "";

      for (const line of lines) {
        const trimmed = line.trim();
        if (!trimmed.startsWith("data:")) continue;

        const jsonStr = trimmed.replace(/^data:\s*/, "");
        if (!jsonStr) continue;

        let parsed: any;
        try {
          parsed = JSON.parse(jsonStr);
        } catch {
          continue;
        }

        if (parsed.type === "chunk" && parsed.content) {
          accumulated += parsed.content;
          onChunk(accumulated);
        } else if (parsed.type === "done") {
          const final = parsed.response || accumulated;
          onDone(final);
          return;
        } else if (parsed.type === "error") {
          throw new Error(parsed.detail || "Stream error occurred");
        }
      }
    }

    onDone(accumulated);
  } catch (error: any) {
    onError(error instanceof Error ? error : new Error(String(error)));
  }
}