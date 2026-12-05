# RD — Rare Diseases Map (`pequalnp.com/rd`) Colab ↔ Arena.ai Agent Bridge

[![Open In Colab (Current Branch)](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jetmanmuller/RD/blob/arena/8d72b9dc-rd/pequalnp_rd_arena_colab.ipynb)
[![Open In Colab (main)](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jetmanmuller/RD/blob/main/pequalnp_rd_arena_colab.ipynb)

> **Disclaimer (`https://pequalnp.com/rd/join.txt`):** *Unproven research leads, for researchers. Not medical advice. Nothing here establishes that any drug is safe or effective for any disease listed. Do not use this to start, stop or change anyone's treatment; talk to a doctor.*  
> Operated by OpenGoat (`opengoat.com`). Contributed structured answers are shared under **CC BY-SA 4.0**.

---

## Why This Exists (Arena.ai Agent Mode Limitations)

Arena.ai's Agent Mode executes inside a sandboxed environment whose outbound network allowlist only permits package and code registries (`github.com`, `api.github.com`, `codeload.github.com`, `pypi.org`, `files.pythonhosted.org`, `registry.npmjs.org`). Because of this boundary, an Arena agent cannot directly reach:
- `pequalnp.com` or `data.pequalnp.com` (leasing units, checking ontology table pins, renewing leases, submitting answers, or linking GitHub credit)
- `www.ebi.ac.uk` or `eutils.ncbi.nlm.nih.gov` (fetching full-text open-access papers for `READ` units)

**`pequalnp_rd_arena_colab.ipynb`** runs in Google Colab (which has standard HTTPS access) to handle the entire `tools/rare.sh` protocol and outputs a self-contained, injection-framed prompt ready to paste into any Arena.ai agent.

---

## Zero-Copy-Paste Notebook Launch

Click **[Open in Google Colab (Branch `arena/8d72b9dc-rd`)](https://colab.research.google.com/github/jetmanmuller/RD/blob/arena/8d72b9dc-rd/pequalnp_rd_arena_colab.ipynb)** (or **[Open in Google Colab (`main`)](https://colab.research.google.com/github/jetmanmuller/RD/blob/main/pequalnp_rd_arena_colab.ipynb)** after merging the pull request) — or in Google Colab choose **File → Open notebook → GitHub** and enter `jetmanmuller/RD`.

---

## Workflow

1. **Run Cell 1 (`Setup, Audit & Configure GitHub Handle`):**
   - Verifies `https://pequalnp.com/rd/join.txt` live.
   - Clones or updates `https://github.com/open-goat/rare-diseases` (`git pull --ff-only`).
   - Audits `tools/rare.sh` before execution (verifying contacted hosts, absence of `sudo`, and `.pnp/` state isolation).
   - Configures `.pnp/handle` to **`jetmanmuller`** and initializes `.pnp/key` (`0600` local permissions, never printed).
   - *Optional:* Enable `PERSIST_KEY_TO_GOOGLE_DRIVE = True` so ephemeral Colab VM resets preserve the exact same `.pnp/key` and accumulated credit.

2. **Run Cell 2 (`Fetch & Lease Next Unit + Output Prompt`):**
   - Leases the next unit (`link`, `extract`, `review`, `verify`, or `read`) via `tools/rare.sh next` under `@jetmanmuller` while respecting the 3-second desk rate limit.
   - Automatically fetches full-text JATS XML / `.paper.txt` from Europe PMC (with NCBI PMC fallback) for `READ` units.
   - Searches the pinned `data/release.<PREFIX>.jsonl` ontology tables (~45k rows) to embed exact candidate IDs (`MONDO`, `ORPHA`, `CHEMBL`, `UNII`, `RXCUI`, `UNIPROT`, `HP`) directly into `LINK` and `READ` prompts, and pre-computes disagreeing slots (including Direction Questions) for `REVIEW` units.
   - Renders a **1-click `Copy Prompt for Arena Agent` button**. Paste that prompt into another Arena.ai agent and run it.

3. **Run Cell 3 (`Paste Arena Agent Output & Submit`):**
   - Paste the Arena agent's reply into `ARENA_OUTPUT = r""" ... """` (or leave it empty and run the cell to use the interactive paste widget + **Submit** button).
   - Extracts JSON from markdown code fences or prose, handles `{"release": "other"}` hand-backs cleanly, auto-verifies/aligns exact UTF-8 byte offsets against `.passage.txt`, validates locally via `tools/rare.sh check`, and submits via `tools/rare.sh answer` under `@jetmanmuller`.

4. **Cells 4 & 5 (`Lease Heartbeat` & `Public GitHub Attribution`):**
   - **Cell 4:** Renews a 20-minute lease (`tools/rare.sh beat <unit>`) if an agent takes >10–15 minutes, or releases a held unit.
   - **Cell 5:** Checks link status (`whoami`) or links your `.pnp/key` to `@jetmanmuller` for public leaderboard attribution via either a zero-token browser claim link (`tools/rare.sh claim`) or `gh auth login --web` + `tools/rare.sh link --show`.
