import { afterEach, describe, expect, it, vi } from "vitest";
import { GET, POST } from "./[...path]/route";

const ctx = { params: Promise.resolve({ path: ["sentiment", "analyze"] }) };

function mockUpstream(status = 200, body: Record<string, unknown> = { ok: true }) {
  global.fetch = vi.fn().mockResolvedValue({
    status,
    headers: new Headers({ "content-type": "application/json" }),
    body: JSON.stringify(body),
  });
}

afterEach(() => {
  vi.restoreAllMocks();
  delete process.env.BACKEND_URL;
  delete process.env.API_KEY;
});

describe("server-side api proxy", () => {
  it("forwards POST body to BACKEND_URL and injects x-api-key server-side", async () => {
    process.env.BACKEND_URL = "https://api.example.com/";
    process.env.API_KEY = "server-secret";
    mockUpstream(200, { sentiment: "positive" });
    const req = new Request("http://localhost/api/sentiment/analyze", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ text: "love it" }),
    });
    const res = await POST(req as never, ctx as never);
    expect(res.status).toBe(200);
    const [url, init] = (global.fetch as ReturnType<typeof vi.fn>).mock.calls[0];
    expect(url).toBe("https://api.example.com/api/sentiment/analyze");
    expect((init.headers as Record<string, string>)["x-api-key"]).toBe("server-secret");
    expect(JSON.parse(await new Response(init.body).text())).toEqual({ text: "love it" });
  });

  it("passes upstream status and content-type through (SSE-safe)", async () => {
    mockUpstream(401, { detail: "nope" });
    const req = new Request("http://localhost/api/stream/live", { method: "GET" });
    const res = await GET(req as never, { params: Promise.resolve({ path: ["stream", "live"] }) } as never);
    expect(res.status).toBe(401);
    expect(res.headers.get("content-type")).toContain("application/json");
  });
});
