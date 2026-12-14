/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "standalone",
  // No rewrites: /api/* is handled by app/api/[...path]/route.ts, which
  // proxies to BACKEND_URL and injects the server-only API_KEY header.
  // (Previously a rewrite hardcoded http://localhost:8000, ignoring the
  // documented NEXT_PUBLIC_API_URL env var and breaking deployed builds.)
};
module.exports = nextConfig;
