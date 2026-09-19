"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { toast } from "sonner";

import { sendMessage } from "@/lib/chat";
import {
  getConversations,
  createConversation,
  getConversationMessages,
  renameConversation,
  type Conversation,
  type ConversationMessage,
} from "@/lib/conversations";

import { ConversationSidebar } from "@/components/chat/ConversationSidebar";
import { ChatMessage } from "@/components/chat/ChatMessage";
import { ChatComposer } from "@/components/chat/ChatComposer";
import { RenameConversationModal } from "@/components/chat/RenameConversationModal";

export default function HomePage() {
  const { getToken, isLoaded, isSignedIn } = useAuth();

  const [loading, setLoading] = useState(false);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ConversationMessage[]>([]);
  const [loadingConversations, setLoadingConversations] = useState(true);

  const [renameTarget, setRenameTarget] = useState<{
    id: string;
    title: string;
  } | null>(null);
  const [renaming, setRenaming] = useState(false);

  useEffect(() => {
    const conversationId =
      sessionStorage.getItem(
        "cinemate-current-conversation",
      );

    if (conversationId) {
      setCurrentConversationId(conversationId);
    }
  }, []);

  useEffect(() => {
    if (!isLoaded || !isSignedIn) {
      return;
    }

    const loadConversations = async () => {
      setLoadingConversations(true);
      try {
        const data = await getConversations(getToken);
        const conversations = data.conversations ?? [];

        setConversations(conversations);

        if (conversations.length === 0) {
          const result = await createConversation(getToken);
          setCurrentConversationId(result.conversation_id);
          sessionStorage.setItem(
            "cinemate-current-conversation",
            result.conversation_id,
          );
        }
      } catch (error) {
        console.error(error);
        toast.error("Failed to load conversations");
      } finally {
        setLoadingConversations(false);
      }
    };

    void loadConversations();
  }, [isLoaded, isSignedIn]);

  useEffect(() => {
    if (!currentConversationId) {
      return;
    }

    const loadMessages = async () => {
      const data = await getConversationMessages(
        getToken,
        currentConversationId,
      );

      setMessages(data);
    };

    void loadMessages();
  }, [currentConversationId]);

  const handleNewChat = async () => {
    const result = await createConversation(getToken);

    setCurrentConversationId(result.conversation_id);
    setMessages([]);
    sessionStorage.setItem(
      "cinemate-current-conversation",
      result.conversation_id,
    );

    const data = await getConversations(getToken);
    setConversations(data.conversations);
    toast.success("New conversation started");
  };

  const openRenameModal = (conversationId: string, currentTitle: string) => {
    setRenameTarget({ id: conversationId, title: currentTitle });
  };

  const closeRenameModal = () => {
    if (renaming) return;
    setRenameTarget(null);
  };

  const confirmRename = async (newTitle: string) => {
    if (!renameTarget) return;
    setRenaming(true);
    try {
      await renameConversation(getToken, renameTarget.id, newTitle);
      const data = await getConversations(getToken);
      setConversations(data.conversations);
      toast.success("Conversation renamed");
      setRenameTarget(null);
    } catch (error) {
      console.error(error);
      toast.error("Failed to rename conversation");
    } finally {
      setRenaming(false);
    }
  };

  const handleSend = async (text: string) => {
    if (!currentConversationId || !text.trim()) {
      return;
    }

    const userMessage = text.trim();

    setMessages((prev) => [
      ...prev,
      { role: "user", content: userMessage },
    ]);

    setLoading(true);

    try {
      const response = await sendMessage(
        getToken,
        {
          conversation_id: currentConversationId,
          message: userMessage,
        },
      );

      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: response.response },
      ]);
    } catch (error) {
      console.error(error);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Something went wrong. Please try again.",
        },
      ]);

      const updated = await getConversations(getToken);
      setConversations(updated.conversations);
      toast.error("Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleSelectConversation = (conversationId: string) => {
    setCurrentConversationId(conversationId);
    sessionStorage.setItem(
      "cinemate-current-conversation",
      conversationId,
    );
  };

  return (
    <div className="flex h-[calc(100vh-64px)] w-full flex-col">
      <div className="flex min-h-0 flex-1 overflow-hidden">
        <ConversationSidebar
          conversations={conversations}
          currentConversationId={currentConversationId}
          onSelect={handleSelectConversation}
          onRename={openRenameModal}
          onNewChat={() => void handleNewChat()}
        />

        <section className="flex min-w-0 flex-1 flex-col">
          <div className="flex-1 overflow-y-auto p-6">
            {loadingConversations ? (
              <div className="mx-auto flex h-full max-w-3xl flex-col justify-center space-y-4">
                <div className="h-16 w-2/3 animate-pulse rounded-2xl bg-neutral-900/80" />
                <div className="ml-auto h-12 w-1/2 animate-pulse rounded-2xl bg-neutral-900/80" />
                <div className="h-16 w-2/3 animate-pulse rounded-2xl bg-neutral-900/80" />
              </div>
            ) : messages.length === 0 ? (
              <div className="flex h-full flex-col items-center justify-center text-center">
                <div className="mb-3 text-3xl">🎬</div>
                <p className="max-w-md text-sm text-neutral-400">
                  Ask me about movies, recommendations,
                  watchlists, or reviews.
                </p>
              </div>
            ) : null}

            <div className="mx-auto max-w-3xl space-y-5">
              {messages.map((msg, index) => (
                <ChatMessage key={index} msg={msg} />
              ))}

              {loading && (
                <div className="flex justify-start">
                  <div className="flex items-center gap-2 rounded-2xl border border-neutral-800 bg-neutral-900/80 px-4 py-2.5 text-sm text-neutral-400">
                    <span className="flex gap-1">
                      <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-indigo-400 [animation-delay:-0.3s]" />
                      <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-indigo-400 [animation-delay:-0.15s]" />
                      <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-indigo-400" />
                    </span>
                    <span>CineMate is thinking…</span>
                  </div>
                </div>
              )}
            </div>
          </div>

          <ChatComposer
            onSend={(text) => void handleSend(text)}
            disabled={loading || !isLoaded || !isSignedIn || loadingConversations}
            placeholder={
              isLoaded && isSignedIn && !loadingConversations
                ? "Ask CineMate..."
                : "Loading account..."
            }
          />
        </section>
      </div>
      <RenameConversationModal
          open={renameTarget !== null}
          initialTitle={renameTarget?.title ?? ""}
          onCancel={closeRenameModal}
          onConfirm={(title) => void confirmRename(title)}
          saving={renaming}
      />
    </div>
  );
}