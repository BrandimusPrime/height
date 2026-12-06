# height

The current Bitcoin block height, and a one-line Nostr note when that height moves.

BIP-360, Pay-to-Merkle-Root, is still a draft. The specification names no activation height, so this tool always reports `activation_height: none`. It does not say the chain is quantum resistant. It does not publish. A key in the environment is ignored.

```bash
python3 height.py
```

```
height: 978959
previous: none
moved: yes
bip360: draft
activation_height: none

Bitcoin is at block 978959. BIP-360, Pay-to-Merkle-Root, is a draft and names no activation height.
```

That sample is from the public tip on 2026-12-05. The next run reads [mempool.space](https://mempool.space/api/blocks/tip/height) again. The last height is stored in `$XDG_STATE_HOME/height/tip` (or `~/.local/state/height/tip`). A later run prints a note only when the tip has changed. `--dry-run` prints without recording. `--json` prints one object. `--height N` skips the network.

`.grok/workflows/height-note.js` is the Grok workflow. It runs this script and, when the height has moved, drafts the same note. Run it with `/height-note`.

```bash
python3 -m unittest test_height.py
```
