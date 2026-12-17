"use client";

import { useEffect, useRef, useState } from "react";
import { useAuth } from "@clerk/nextjs";
import { toast } from "sonner";
import {
  Bookmark,
  CheckCircle2,
  Film,
  PanelLeft,
  Sparkles,
  Star,
  X,
} from "lucide-react";

import { streamChatMessage } from "@/lib/chat";
import {
  getConversations,
  createConversation,
  getConversationMessages,
  renameConversation,
  deleteConversation,
  type Conversation,
  type ConversationMessage,
} from "@/lib/conversations";

import { ConversationSidebar } from "@/components/chat/ConversationSidebar";
import { ChatMessage } from "@/components/chat/ChatMessage";
import { ChatComposer } from "@/components/chat/ChatComposer";
import { RenameConversationModal } from "@/components/chat/RenameConversationModal";

const STARTER_PROMPTS = [
  {
    icon: Sparkles,
    label: "Get a recommendation",
    prompt: "Recommend 3 sci-fi thrillers based on my taste profile.",
  },
  {
    icon: Star,
    label: "Compare two films",
    prompt: "Compare Dune: Part Two vs Blade Runner 2049.",
  },
  {
    icon: Bookmark,
    label: "Manage watchlist",
    prompt: "Show my current watchlist.",
  },
  {
    icon: CheckCircle2,
    label: "Review watched history",
    prompt: "What movies have I watched so far?",
  },
];

export default function HomePage() {
  const { getToken, isLoaded, isSignedIn } = useAuth();

  const [loading, setLoading] = useState(false);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ConversationMessage[]>([]);
  const [loadingConversations, setLoadingConversations] = useState(true);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);

  const [renameTarget, setRenameTarget] = useState<{
    id: string;
    title: string;
  } | null>(null);
  const [renaming, setRenaming] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const conversationId = sessionStorage.getItem("cinemate-current-conversation");
    if (conversationId) {
      setCurrentConversationId(conversationId);
    }
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const refreshConversationsList = async () => {
    try {
      const data = await getConversations(getToken);
      setConversations(data.conversations ?? []);
      return data.conversations ?? [];
    } catch (e) {
      console.error("Failed to refresh conversations", e);
      return [];
    }
  };

  useEffect(() => {
    if (!isLoaded || !isSignedIn) {
      return;
    }

    const loadConversations = async () => {
      setLoadingConversations(true);
      try {
        const convs = await refreshConversationsList();

        if (convs.length === 0) {
          const result = await createConversation(getToken);
          setCurrentConversationId(result.conversation_id);
          sessionStorage.setItem(
            "cinemate-current-conversation",
            result.conversation_id,
          );
          await refreshConversationsList();
        } else if (!currentConversationId && convs[0]) {
          setCurrentConversationId(convs[0].conversation_id);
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
    if (!currentConversationId || !isSignedIn) {
      return;
    }

    const loadMessages = async () => {
      try {
        const data = await getConversationMessages(
          getToken,
          currentConversationId,
        );
        setMessages(data);
      } catch (e) {
        console.error(e);
      }
    };

    void loadMessages();
  }, [currentConversationId, isSignedIn]);

  const handleNewChat = async () => {
    try {
      const result = await createConversation(getToken);
      setCurrentConversationId(result.conversation_id);
      setMessages([]);
      setMobileSidebarOpen(false);
      sessionStorage.setItem(
        "cinemate-current-conversation",
        result.conversation_id,
      );

      await refreshConversationsList();
      toast.success("New conversation started");
    } catch (e) {
      console.error(e);
      toast.error("Failed to start new chat");
    }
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
      await refreshConversationsList();
      toast.success("Conversation renamed");
      setRenameTarget(null);
    } catch (error) {
      console.error(error);
      toast.error("Failed to rename conversation");
    } finally {
      setRenaming(false);
    }
  };

  const handleDeleteConversation = async (conversationId: string) => {
    try {
      await deleteConversation(getToken, conversationId);
      toast.success("Conversation deleted");

      const remaining = await refreshConversationsList();
      if (currentConversationId === conversationId) {
        if (remaining.length > 0) {
          setCurrentConversationId(remaining[0].conversation_id);
          sessionStorage.setItem(
            "cinemate-current-conversation",
            remaining[0].conversation_id,
          );
        } else {
          void handleNewChat();
        }
      }
    } catch (error) {
      console.error(error);
      toast.error("Failed to delete conversation");
    }
  };

  const handleSend = async (text: string) => {
    if (!currentConversationId || !text.trim() || loading) {
      return;
    }

    const userMessage = text.trim();

    setMessages((prev) => [
      ...prev,
      { role: "user", content: userMessage },
      { role: "assistant", content: "" },
    ]);

    setLoading(true);

    await streamChatMessage(
      getToken,
      {
        conversation_id: currentConversationId,
        message: userMessage,
      },
      (chunkText) => {
        setMessages((prev) => {
          const updated = [...prev];
          if (updated.length > 0) {
            updated[updated.length - 1] = {
              role: "assistant",
              content: chunkText,
            };
          }
          return updated;
        });
      },
      async (finalText) => {
        setMessages((prev) => {
          const updated = [...prev];
          if (updated.length > 0) {
            updated[updated.length - 1] = {
              role: "assistant",
              content: finalText,
            };
          }
          return updated;
        });
        setLoading(false);
        await refreshConversationsList();
      },
      async (error) => {
        console.error(error);
        setMessages((prev) => {
          const updated = [...prev];
          if (updated.length > 0) {
            updated[updated.length - 1] = {
              role: "assistant",
              content: "Something went wrong. Please try again.",
            };
          }
          return updated;
        });
        setLoading(false);
        await refreshConversationsList();
        toast.error("Something went wrong. Please try again.");
      },
    );
  };

  const handleSelectConversation = (conversationId: string) => {
    setCurrentConversationId(conversationId);
    setMobileSidebarOpen(false);
    sessionStorage.setItem("cinemate-current-conversation", conversationId);
  };

  const activeConversation = conversations.find(
    (c) => c.conversation_id === currentConversationId,
  );

  return (
    <div className="relative flex h-[calc(100vh-8.5rem)] w-full overflow-hidden rounded-2xl border border-neutral-800/90 bg-neutral-950/70 shadow-2xl">
      {/* Desktop sidebar */}
      <div className="hidden md:flex">
        <ConversationSidebar
          conversations={conversations}
          currentConversationId={currentConversationId}
          onSelect={handleSelectConversation}
          onRename={openRenameModal}
          onDelete={handleDeleteConversation}
          onNewChat={() => void handleNewChat()}
        />
      </div>

      {/* Mobile sidebar drawer */}
      {mobileSidebarOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          <div
            className="fixed inset-0 bg-black/60 backdrop-blur-xs"
            onClick={() => setMobileSidebarOpen(false)}
          />
          <div className="relative z-10 flex h-full bg-neutral-950">
            <ConversationSidebar
              conversations={conversations}
              currentConversationId={currentConversationId}
              onSelect={handleSelectConversation}
              onRename={openRenameModal}
              onDelete={handleDeleteConversation}
              onNewChat={() => void handleNewChat()}
            />
            <button
              onClick={() => setMobileSidebarOpen(false)}
              aria-label="Close sidebar"
              className="absolute right-2 top-2 rounded-lg p-1.5 text-neutral-400 hover:bg-neutral-800 hover:text-white"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}

      {/* Main chat pane */}
      <section className="flex min-w-0 flex-1 flex-col">
        {/* Chat subheader */}
        <div className="flex items-center justify-between border-b border-neutral-800/80 bg-neutral-900/40 px-4 py-3">
          <div className="flex min-w-0 items-center gap-2.5">
            <button
              onClick={() => setMobileSidebarOpen(true)}
              className="rounded-lg p-1.5 text-neutral-400 hover:bg-neutral-800 hover:text-white md:hidden"
              aria-label="Open conversations"
            >
              <PanelLeft className="h-4 w-4" />
            </button>
            <Film className="hidden h-4 w-4 shrink-0 text-indigo-400 sm:block" />
            <h1 className="truncate text-sm font-medium text-neutral-200">
              {activeConversation?.title || "New Chat"}
            </h1>
          </div>
        </div>

        {/* Messages area */}
        <div className="flex-1 overflow-y-auto px-4 py-6 sm:px-6">
          {loadingConversations ? (
            <div className="mx-auto flex h-full max-w-3xl flex-col justify-center space-y-4">
              <div className="h-16 w-2/3 animate-pulse rounded-2xl bg-neutral-900/80" />
              <div className="ml-auto h-12 w-1/2 animate-pulse rounded-2xl bg-neutral-900/80" />
              <div className="h-16 w-2/3 animate-pulse rounded-2xl bg-neutral-900/80" />
            </div>
          ) : messages.length === 0 ? (
            <div className="mx-auto flex h-full max-w-2xl flex-col items-center justify-center text-center">
              <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl border border-indigo-500/30 bg-indigo-500/10 text-indigo-400">
                <Sparkles className="h-5 w-5" />
              </div>
              <h2 className="mb-1.5 text-lg font-semibold text-white">
                What are we watching tonight?
              </h2>
              <p className="mb-6 max-w-md text-sm text-neutral-400">
                Ask for personalized recommendations, verified TMDb reviews,
                comparisons, or updates to your watchlist.
              </p>

              <div className="grid w-full grid-cols-1 gap-2.5 text-left sm:grid-cols-2">
                {STARTER_PROMPTS.map(({ icon: Icon, label, prompt }) => (
                  <button
                    key={label}
                    onClick={() => void handleSend(prompt)}
                    disabled={loading || !isLoaded || !isSignedIn}
                    className="group flex items-start gap-3 rounded-xl border border-neutral-800 bg-neutral-900/50 p-3.5 transition-colors hover:border-indigo-500/40 hover:bg-neutral-900 disabled:opacity-50"
                  >
                    <Icon className="mt-0.5 h-4 w-4 shrink-0 text-indigo-400" />
                    <div>
                      <div className="text-xs font-medium text-white group-hover:text-indigo-300">
                        {label}
                      </div>
                      <div className="mt-0.5 text-xs text-neutral-400">
                        {prompt}
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="mx-auto max-w-3xl space-y-5">
              {messages.map((msg, index) => (
                <ChatMessage key={index} msg={msg} />
              ))}

              {loading && messages[messages.length - 1]?.content === "" && (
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
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        <ChatComposer
          onSend={(text) => void handleSend(text)}
          disabled={loading || !isLoaded || !isSignedIn || loadingConversations}
          placeholder={
            isLoaded && isSignedIn && !loadingConversations
              ? "Ask CineMate about movies, reviews, or your lists..."
              : "Loading account..."
          }
        />
      </section>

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
