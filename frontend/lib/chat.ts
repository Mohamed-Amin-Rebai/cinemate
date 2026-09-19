import { apiFetch, type GetToken } from "./api";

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