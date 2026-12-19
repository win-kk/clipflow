/**
 * Desktop runtime helpers.
 *
 * The desktop app uses a local API started by the Tauri sidecar. In browser
 * development, Vite continues to proxy /api to the local FastAPI server.
 */
const DESKTOP_API_BASE = "http://127.0.0.1:8765";

export function apiUrl(path: string): string {
  if (path.startsWith("/api/") && "__TAURI_INTERNALS__" in window) {
    return `${DESKTOP_API_BASE}${path}`;
  }
  return path;
}

export function isDesktopRuntime(): boolean {
  return "__TAURI_INTERNALS__" in window;
}
