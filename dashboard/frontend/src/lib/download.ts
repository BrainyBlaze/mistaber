/**
 * Browser download utilities for exporting data from the dashboard.
 *
 * Provides:
 * - downloadJson: Serialize data to JSON and trigger browser download
 * - downloadFromApi: Fetch binary data from API and trigger download
 */

const API_BASE =
  import.meta.env.VITE_API_BASE || `${window.location.origin}/api`;

/**
 * Trigger a browser file download from an in-memory Blob.
 *
 * Creates a temporary object URL, triggers a click on a hidden anchor,
 * and cleans up immediately.
 *
 * @param blob - The Blob to download
 * @param filename - Suggested filename for the download
 */
function triggerDownload(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
  URL.revokeObjectURL(url);
}

/**
 * Serialize data to JSON and trigger a browser download.
 *
 * @param data - Any JSON-serializable value
 * @param filename - Suggested filename (should end in .json)
 */
export function downloadJson(data: unknown, filename: string): void {
  const jsonStr = JSON.stringify(data, null, 2);
  const blob = new Blob([jsonStr], { type: "application/json" });
  triggerDownload(blob, filename);
}

/**
 * Fetch a file from the API and trigger a browser download.
 *
 * Handles errors by throwing, and extracts the filename from the
 * Content-Disposition header when available.
 *
 * @param path - API path relative to API_BASE (e.g., "/export/session/abc/zip")
 * @param fallbackFilename - Filename to use if Content-Disposition is missing
 * @throws Error if the fetch fails or returns a non-OK status
 */
/** Download a Blob as a file (public API for other modules). */
export function downloadFile(blob: Blob, filename: string): void {
  triggerDownload(blob, filename);
}

export async function downloadFromApi(
  path: string,
  fallbackFilename: string,
): Promise<void> {
  const res = await fetch(`${API_BASE}${path}`);

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const body = await res.json();
      if (body.detail) {
        detail = body.detail;
      }
    } catch {
      // Response body not JSON
    }
    throw new Error(`Export failed: ${detail}`);
  }

  // Try to extract filename from Content-Disposition header
  let filename = fallbackFilename;
  const disposition = res.headers.get("Content-Disposition");
  if (disposition) {
    const match = disposition.match(/filename="?([^";\s]+)"?/);
    if (match?.[1]) {
      filename = match[1];
    }
  }

  const blob = await res.blob();
  triggerDownload(blob, filename);
}
