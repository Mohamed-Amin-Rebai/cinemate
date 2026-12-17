import { afterEach, describe, expect, it, vi } from "vitest";
import { streamChatMessage } from "../chat";

function makeStreamResponse(chunks: string[]) {
  const encoder = new TextEncoder();
  const stream = new ReadableStream({
    start(controller) {
      for (const chunk of chunks) {
        controller.enqueue(encoder.encode(chunk));
      }
      controller.close();
    },
  });
  return new Response(stream, {
    status: 200,
    headers: { "Content-Type": "text/event-stream" },
  });
}

describe("streamChatMessage", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("handles CRLF SSE framing and done event", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        makeStreamResponse([
          'data: {"type":"chunk","content":"Hello "}\r\n\r\n',
          'data: {"type":"chunk","content":"world"}\r\n\r\n',
          'data: {"type":"done","response":"Hello world"}\r\n\r\n',
        ]),
      ),
    );

    const chunks: string[] = [];
    let doneText = "";
    let err: Error | null = null;

    await streamChatMessage(
      async () => "tok",
      { conversation_id: "c1", message: "hi" },
      (c) => chunks.push(c),
      (full) => {
        doneText = full;
      },
      (e) => {
        err = e;
      },
    );

    expect(err).toBeNull();
    expect(chunks).toEqual(["Hello ", "Hello world"]);
    expect(doneText).toBe("Hello world");
  });

  it("propagates custom backend error detail to onError", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        makeStreamResponse([
          'data: {"type":"error","detail":"AI service temporarily unavailable."}\n\n',
        ]),
      ),
    );

    let err: Error | null = null;
    await streamChatMessage(
      async () => "tok",
      { conversation_id: "c1", message: "hi" },
      () => {},
      () => {},
      (e) => {
        err = e;
      },
    );

    expect(err).not.toBeNull();
    expect(err!.message).toBe("AI service temporarily unavailable.");
  });
});
