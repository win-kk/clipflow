/** Desktop API routing. Web development continues to use Vite's /api proxy. */
const DESKTOP_API_BASE = "http://127.0.0.1:8765";
export function apiUrl(path: string): string {
  return path.startsWith("/api/") && "__TAURI_INTERNALS__" in window
    ? `${DESKTOP_API_BASE}${path}`
    : path;
}
