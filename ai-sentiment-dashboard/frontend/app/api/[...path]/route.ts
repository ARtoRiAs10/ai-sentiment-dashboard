import { NextRequest } from "next/server";

// Server-side API proxy: browser calls same-origin /api/* (see lib client),
// this handler forwards to BACKEND_URL and injects the backend API key
// from the server-only env (never exposed to the client bundle).
// Streaming responses (SSE /api/stream/live) pass through byte-for-byte.
export const runtime = "nodejs";
export const dynamic = "force-dynamic";

function backendUrl(): string {
  return (
    process.env.BACKEND_URL ||
    process.env.NEXT_PUBLIC_API_URL ||
    "http://localhost:8000"
  );
}

async function proxy(req: NextRequest, { params }: { params: Promise<{ path: string[] }> }) {
  const { path } = await params;
  const search = new URL(req.url).search;
  const target = `${backendUrl().replace(/\/$/, "")}/api/${path.join("/")}${search}`;
  const headers: Record<string, string> = {
    "content-type": req.headers.get("content-type") || "application/json",
  };
  if (process.env.API_KEY) headers["x-api-key"] = process.env.API_KEY;

  const init: RequestInit = { method: req.method, headers, redirect: "manual" };
  if (req.method !== "GET" && req.method !== "HEAD") {
    init.body = await req.arrayBuffer();
  }
  const upstream = await fetch(target, init);
  const responseHeaders: Record<string, string> = {
    "cache-control": "no-cache",
    "x-accel-buffering": "no",
  };
  const contentType = upstream.headers.get("content-type");
  if (contentType) responseHeaders["content-type"] = contentType;
  return new Response(upstream.body, {
    status: upstream.status,
    headers: responseHeaders,
  });
}

export const GET = proxy;
export const POST = proxy;
export const PUT = proxy;
export const PATCH = proxy;
export const DELETE = proxy;
