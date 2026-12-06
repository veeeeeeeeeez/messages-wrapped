// Everything personal lives in data.json, which the Messages Wrapped skill writes:
// while it works, { status: "syncing", step, total, label }; when done, the nine slides, the Blends, and what they need.
// A Blend shared on its own has { only: key, blends: { key } } and nothing else of the owner's.
export const D = { status: "syncing", slides: [], blends: {}, facts: {}, context: {} };
export async function load() {
  try {
    const response = await fetch("./data.json?" + Date.now(), { cache: "no-store" });
    if (response.ok) Object.assign(D, await response.json());
  } catch {
    // Not written yet: keep showing the sync screen.
  }
  return D;
}
