import { afterEach, describe, expect, it, vi } from "vitest";
import { analyzeSingle, getOverview } from "./client";

afterEach(() => vi.restoreAllMocks());

describe("api client", () => {
  it("analyzeSingle POSTs JSON to /api/sentiment/analyze", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: true, status: 200,
      json: async () => ({ id: 1, sentiment: "positive" }),
    });
    const out = await analyzeSingle({ text: "great love it", source: "custom" } as never);
    expect(out.sentiment).toBe("positive");
    const [url, opts] = (global.fetch as ReturnType<typeof vi.fn>).mock.calls[0];
    expect(url).toBe("/api/sentiment/analyze");
    expect((opts as RequestInit).method).toBe("POST");
  });

  it("throws with the status on non-ok responses", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false, status: 500, text: async () => "boom",
    });
    await expect(getOverview()).rejects.toThrow("API error 500");
  });
});
