"use client";

import type { Conversation } from "@/lib/conversations";

export function ConversationSidebar({
  conversations,
  currentConversationId,
  onSelect,
  onRename,
  onNewChat,
}: {
  conversations: Conversation[];
  currentConversationId: string | null;
  onSelect: (conversationId: string) => void;
  onRename: (
    conversationId: string,
    currentTitle: string,
  ) => void;
  onNewChat: () => void;
}) {
  return (
    <aside className="flex w-64 shrink-0 flex-col gap-3 border-r border-neutral-800 bg-neutral-900/40 p-3">
      <button
        onClick={onNewChat}
        className="flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-3 py-2 text-sm font-medium text-white shadow-sm transition-colors hover:bg-indigo-500"
      >
        <span className="text-base leading-none">+</span>
        New Chat
      </button>

      <div className="flex flex-1 flex-col gap-1 overflow-y-auto">
        {conversations.map((conversation) => {
          const isActive =
            currentConversationId ===
            conversation.conversation_id;

          return (
            <div
              key={conversation.conversation_id}
              className={`group flex items-center justify-between gap-1 rounded-lg border p-2 transition-colors ${
                isActive
                  ? "border-indigo-500/40 bg-indigo-500/10"
                  : "border-transparent hover:border-neutral-700 hover:bg-neutral-800/60"
              }`}
            >
              <button
                onClick={() =>
                  onSelect(
                    conversation.conversation_id,
                  )
                }
                className={`flex-1 truncate text-left text-sm transition-colors ${
                  isActive
                    ? "font-medium text-white"
                    : "text-neutral-300 group-hover:text-white"
                }`}
              >
                {conversation.title}
              </button>

              <button
                onClick={() => onRename(conversation.conversation_id, conversation.title)}
                className="rounded p-1 text-neutral-500 opacity-0 transition-all hover:bg-neutral-700 hover:text-white group-hover:opacity-100"
                aria-label="Rename conversation"
              >
                <svg
                  width="14"
                  height="14"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M12 20h9" />
                  <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4Z" />
                </svg>
              </button>
            </div>
          );
        })}
      </div>
    </aside>
  );
}