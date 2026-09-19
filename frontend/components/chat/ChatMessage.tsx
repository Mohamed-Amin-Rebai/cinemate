"use client";

import ReactMarkdown from "react-markdown";
import type { ConversationMessage } from "@/lib/conversations";

export function ChatMessage({
  msg,
}: {
  msg: ConversationMessage;
}) {
  const isUser = msg.role === "user";

  return (
    <div
      className={`flex ${
        isUser ? "justify-end" : "justify-start"
      }`}
    >
      <div
        className={`flex max-w-[80%] flex-col gap-1 ${
          isUser ? "items-end" : "items-start"
        }`}
      >
        <span className="px-1 text-xs font-medium uppercase tracking-wide text-neutral-500">
          {isUser ? "You" : "CineMate"}
        </span>

        <div
          className={`rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
            isUser
              ? "bg-indigo-600 text-white shadow-sm shadow-indigo-600/20"
              : "border border-neutral-800 bg-neutral-900/80 text-neutral-200"
          }`}
        >
          <ReactMarkdown>{msg.content}</ReactMarkdown>
        </div>
      </div>
    </div>
  );
}