const baseUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchJson(path: string) {
  return fetch(`${baseUrl}${path}`).then((response) => response.json());
}
