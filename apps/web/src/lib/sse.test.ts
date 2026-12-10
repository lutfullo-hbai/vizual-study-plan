import { describe, expect, it } from "vitest";
import { parseSseBuffer } from "./sse";

describe("parseSseBuffer", () => {
  it("parses complete events and keeps the incomplete tail", () => {
    const { events, rest } = parseSseBuffer(
      'event: delta\ndata: {"text":"Salom"}\n\nevent: do',
    );

    expect(events).toEqual([{ event: "delta", data: '{"text":"Salom"}' }]);
    expect(rest).toBe("event: do");
  });

  it("joins multi-line data and defaults the event name", () => {
    const { events } = parseSseBuffer("data: line1\ndata: line2\n\n");

    expect(events).toEqual([{ event: "message", data: "line1\nline2" }]);
  });

  it("normalizes CRLF endings", () => {
    const { events, rest } = parseSseBuffer("event: done\r\ndata: {}\r\n\r\n");

    expect(events).toEqual([{ event: "done", data: "{}" }]);
    expect(rest).toBe("");
  });
});
