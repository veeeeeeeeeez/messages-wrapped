// Everything personal lives in data.json, which the Messages Wrapped skill writes:
// while it works, { status: "syncing", step, total, label }; when done, the cards and what they need.
export const D = { status: "syncing", cards: [], pairs: [], facts: {}, handles: {}, context: {} };
export async function load() {
  try {
    const response = await fetch("./data.json?" + Date.now(), { cache: "no-store" });
    if (response.ok) Object.assign(D, await response.json());
  } catch {
    // Not written yet: keep showing the sync screen.
  }
  return D;
}
