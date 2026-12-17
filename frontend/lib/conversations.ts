import { apiFetch, type GetToken } from "./api";

export type Conversation = {
  conversation_id: string;
  title: string;
  updated_at?: string;
};

export type CreateConversationResponse = {
  conversation_id: string;
};

export type GetConversationsResponse = {
  count: number;
  conversations: Conversation[];
};

export type ConversationMessage = {
  role: "user" | "assistant";
  content: string;
};

export function createConversation(
  getToken: GetToken,
) {
  return apiFetch<CreateConversationResponse>(
    "/conversations/",
    {
      method: "POST",
      getToken,
    },
  );
}

export function getConversations(
  getToken: GetToken,
) {
  return apiFetch<GetConversationsResponse>(
    "/conversations/user",
    {
      method: "GET",
      getToken,
    },
  );
}

export function getConversationMessages(
  getToken: GetToken,
  conversation_id: string,
) {
  return apiFetch<ConversationMessage[]>(
    `/conversations/${conversation_id}/messages`,
    {
      method: "GET",
      getToken,
    },
  );
}

export function renameConversation(
  getToken: GetToken,
  conversation_id: string,
  title: string,
) {
  return apiFetch(
    `/conversations/${conversation_id}`,
    {
      method: "PATCH",
      body: JSON.stringify({ title }),
      getToken,
    },
  );
}

export function deleteConversation(
  getToken: GetToken,
  conversation_id: string,
) {
  return apiFetch(
    `/conversations/${conversation_id}`,
    {
      method: "DELETE",
      getToken,
    },
  );
}