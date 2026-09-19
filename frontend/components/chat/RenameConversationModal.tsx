"use client";

import { useEffect, useRef, useState } from "react";

export function RenameConversationModal({
  open,
  initialTitle,
  onCancel,
  onConfirm,
  saving = false,
}: {
  open: boolean;
  initialTitle: string;
  onCancel: () => void;
  onConfirm: (newTitle: string) => void;
  saving?: boolean;
}) {
  const [title, setTitle] = useState(initialTitle);
  const inputRef = useRef<HTMLInputElement>(null);

  // Reset the input value when the modal opens with a new title
  useEffect(() => {
    if (open) {
      setTitle(initialTitle);
    }
  }, [open, initialTitle]);

  // Focus + select the input on open
  useEffect(() => {
    if (open) {
      // Slight delay so the browser paints first, otherwise focus can fail
      const id = window.setTimeout(() => {
        inputRef.current?.focus();
        inputRef.current?.select();
      }, 30);
      return () => window.clearTimeout(id);
    }
  }, [open]);

  // Global Escape handler
  useEffect(() => {
    if (!open) return;
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape" && !saving) onCancel();
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [open, saving, onCancel]);

  if (!open) return null;

  const trimmed = title.trim();
  const canSave = trimmed.length > 0 && trimmed !== initialTitle.trim();

  const handleConfirm = () => {
    if (!canSave || saving) return;
    onConfirm(trimmed);
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm"
      onClick={() => {
        if (!saving) onCancel();
      }}
    >
      <div
        className="w-full max-w-md rounded-2xl border border-neutral-800 bg-neutral-900 p-6 shadow-2xl shadow-black/60"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-modal="true"
        aria-labelledby="rename-title"
      >
        <h2
          id="rename-title"
          className="text-lg font-semibold text-white"
        >
          Rename conversation
        </h2>

        <p className="mt-1 text-sm text-neutral-400">
          Give this chat a title you'll recognize later.
        </p>

        <input
          ref={inputRef}
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              e.preventDefault();
              handleConfirm();
            }
          }}
          placeholder="Conversation title"
          maxLength={120}
          className="mt-5 w-full rounded-lg border border-neutral-700 bg-neutral-800 px-3.5 py-2.5 text-sm text-white placeholder:text-neutral-500 transition-colors focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/30"
        />

        <div className="mt-6 flex justify-end gap-3">
          <button
            onClick={onCancel}
            disabled={saving}
            className="rounded-lg border border-neutral-700 bg-neutral-800/60 px-4 py-2 text-sm font-medium text-neutral-300 transition-colors hover:border-neutral-600 hover:text-white disabled:cursor-not-allowed disabled:opacity-40"
          >
            Cancel
          </button>

          <button
            onClick={handleConfirm}
            disabled={!canSave || saving}
            className="rounded-lg bg-indigo-600 px-5 py-2 text-sm font-medium text-white shadow-sm transition-colors hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-40"
          >
            {saving ? "Saving…" : "Save"}
          </button>
        </div>
      </div>
    </div>
  );
}