/**
 * HTTP request handler for STR4T0TT0
 *
 * - Restrict HTTP methods to GET and HEAD.
 * - Select plain text or HTML representations.
 * - Serve the shared 404 in the requested format.
 * - Set response headers and cache policy.
 *
 * The filename _middleware.js is required
 * by Cloudflare Pages routing conventions.
 */

// Forced representation  without inspecting the browser or the language.
function chooseFormat(accept) {
  return accept?.includes("text/html")
    ? "html"
    : "plain";
}

export async function onRequest({ request, env, next }) {
  const { method } = request;

  // Always reject unsupported methods.
  if (method !== "GET" && method !== "HEAD") {
    return new Response("405 Method Not Allowed. Use GET or HEAD.\n", {
      status: 405,
      headers: {
        "Allow": "GET, HEAD",
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
      },
    });
  }

  // Pages already serves HTML at directory URLs.
  const url = new URL(request.url);
  const page = url.pathname.endsWith("/");
  const plain = chooseFormat(request.headers.get("Accept")) === "plain";
  if (page && plain) url.pathname += "index.txt";

  const asset = page && plain
    ? await env.ASSETS.fetch(new Request(url, { method }))
    : await next();


  // Pages provides the HTML fallback while preserving the 404 status for plain text.
  const missing = asset.status === 404;
  let response;
  if (missing && plain) {
    const file = new URL("/404.txt", url);
    const error = await env.ASSETS.fetch(new Request(file, { method }));
    const body = method === "HEAD" || !error.ok ? null : error.body;
    response = new Response(body, { status: 404 });
  } else {
    response = new Response(method === "HEAD" ? null : asset.body, asset);
  }
  const headers = response.headers;
  headers.set("Cache-Control", "no-store");
  headers.set("X-Content-Type-Options", "nosniff");

  if (missing || (page && asset.status === 200)) {
    const type = plain ? "text/plain" : "text/html";
    headers.set("Content-Type", type + "; charset=utf-8");
    headers.append("Vary", "Accept");
  }

  return response;
}
