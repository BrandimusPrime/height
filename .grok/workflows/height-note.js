/**
 * ---
 * name: height-note
 * description: Read the Bitcoin block height and, when it has moved, draft a Nostr note
 * when_to_use: When the user wants a Nostr note draft for the current Bitcoin block height
 * phase: Draft -- Write the note when the height has moved
 * ---
 */

function scriptCommand() {
  const paths = ['"$PWD/height.py"', '"$PWD/height/height.py"'];
  if (String(import.meta.url).startsWith("file:")) {
    paths.unshift(JSON.stringify(new URL("../../height.py", import.meta.url).pathname));
  }
  return `for f in ${paths.join(" ")}; do if [ -f "$f" ]; then python3 "$f" --json; exit $?; fi; done; echo "height.py was not found" >&2; exit 1`;
}

export default async function heightNote() {
  const run = await host.run(scriptCommand()).wait();
  const raw = (run.text || "").trim();
  const code = run.exit && typeof run.exit === "object" ? run.exit.code : run.exit;
  if (code !== 0) {
    return `The height read failed.\n${raw || "(no output)"}`;
  }
  let facts;
  try {
    const start = raw.indexOf("{");
    const end = raw.lastIndexOf("}");
    facts = JSON.parse(raw.slice(start, end + 1));
  } catch {
    return `The height read did not return JSON.\n${raw}`;
  }
  const tip = Number(facts.height);
  if (!Number.isInteger(tip) || tip < 0) {
    return `The height read returned no block height.\n${raw}`;
  }
  if (!facts.moved) {
    return `Bitcoin is still at block ${tip}. BIP-360 is a draft and names no activation height. No new note.`;
  }
  const drafted = await host
    .agent(
      [
        "Write one Nostr note as plain text.",
        `The Bitcoin block height is ${tip}.`,
        "BIP-360, Pay-to-Merkle-Root, is a draft and names no activation height.",
        "Say those two facts and nothing else.",
        "Do not say Bitcoin is quantum resistant.",
        "Do not add a greeting, a hashtag, or a signature.",
        "Return only the note.",
      ].join(" "),
      { label: "Draft/note", readonly: true },
    )
    .wait();
  if (drafted.status !== "completed" || !drafted.text.trim()) {
    return `The drafter ${drafted.status}: ${drafted.text || "no note"}\n\nFallback:\n${facts.note || ""}`.trim();
  }
  return drafted.text.trim();
}
