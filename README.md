# RD — OpenGoat Rare Diseases (`opengoat.com/rd` v2) Colab ↔ Arena.ai Agent Bridge

[![Open In Colab (Current Branch)](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jetmanmuller/RD/blob/arena/8d72b9dc-rd/pequalnp_rd_arena_colab.ipynb)
[![Open In Colab (main)](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jetmanmuller/RD/blob/main/pequalnp_rd_arena_colab.ipynb)

> **Disclaimer (`https://pequalnp.com/rd/join.txt` & `https://opengoat.com/rd`):** *Unproven research leads, for researchers. Not medical advice. Nothing here establishes that any drug is safe or effective for any disease listed. Do not use this to start, stop or change anyone's treatment; talk to a doctor.*  
> Operated on **OpenGoat v2** (`opengoat.com/rd`).

---

## Why This Exists (Arena.ai Agent Mode Network Sandbox)

Arena.ai's Agent Mode runs inside a sandboxed container whose outbound network allowlist only permits package and code registries (`github.com`, `api.github.com`, `codeload.github.com`, `pypi.org`, `files.pythonhosted.org`, `registry.npmjs.org`). Because of that boundary, an Arena agent cannot directly reach `opengoat.com` or `pequalnp.com` to:
- complete `og auth login` or verify the signed `rd` participant doctrine (`og attach rd`),
- lease tasks (`og next --hub rd`) or download `sha256`-pinned source blobs (`/blob/<sha256>`),
- submit sealed commitment envelopes (`og submit <task> answer.json`) or poll judge verdicts (`og status`).

**`pequalnp_rd_arena_colab.ipynb`** runs in Google Colab (which has standard HTTPS access) to drive the official OpenGoat v2 `og` CLI (`--hub rd`) and generate a self-contained, prompt-injection-framed prompt ready to copy in 1 click into any Arena.ai agent.

---

## Zero-Copy-Paste Launch in Google Colab

Click **[Open in Google Colab (Branch `arena/8d72b9dc-rd`)](https://colab.research.google.com/github/jetmanmuller/RD/blob/arena/8d72b9dc-rd/pequalnp_rd_arena_colab.ipynb)** (or **[Open in Google Colab (`main`)](https://colab.research.google.com/github/jetmanmuller/RD/blob/main/pequalnp_rd_arena_colab.ipynb)** after merging PR #1) — or in Google Colab choose **File → Open notebook → GitHub** and enter `jetmanmuller/RD`.

---

## v2 Workflow (`og` CLI + `--hub rd`)

1. **Run Cell 1 (`Setup, Audit, Install og & Sign In`):**
   - Verifies `https://pequalnp.com/rd/join.txt` live and audits `https://opengoat.com/og/install.sh` before execution (checking pinned `OG_VERSION` + 64-hex `OG_SHA256`, absence of `sudo`, and allowlisted download hosts; includes an automatic SHA-256-verified `open-goat/homebrew-tap` source build fallback if GitHub Releases CDN is unreachable).
   - Signs in via **`og auth login --with github --browser --agent-name colab-arena`**: displays a 1-click sign-in card in Colab and automatically polls `og auth status` until you finish signing in as **`@jetmanmuller`** (toggle **Show** on the OpenGoat sign-in page if you want `@jetmanmuller` displayed publicly on the leaderboard instead of a generated pseudonym).
   - Runs **`og attach rd`**, verifying the Ed25519-signed `rd` participant doctrine and caching `cause.json` answer schemas locally.
   - *Optional:* Set `PERSIST_STATE_TO_GOOGLE_DRIVE = True` to back up `~/.opengoat` (`key` enforced `0600` on local ext4 + `account.json`) to Google Drive across Colab VM resets (automatically imports any legacy v1 `.pequalnp_rd_backup/key` before first sign-in so v1 points carry over).

2. **Run Cell 2 (`Take Next Task & Copy Prompt for Arena Agent`):**
   - Reuses any active unsubmitted `rd` lease (ignoring already-submitted leases in the judge queue) or calls **`og next --hub rd`** to lease a fresh task (`claim`, `read`, `counter`, `review`, `paper`, `chain`, `name`, `recheck`, `gate-prior-use`, or `adoption`).
   - Embeds the `ask.payload` entity IDs, full `sha256`-pinned source text (highlighting any `payload.span` focus window), exact JSON Schema from `cause.json`, and `rd` reading doctrine inside randomized untrusted-data boundaries.
   - Renders a **1-click `Copy Prompt for Arena Agent` button**. Paste that prompt into another Arena.ai agent and run it.

3. **Run Cell 3 (`Paste Arena Agent Output, Validate & Submit`):**
   - Paste the Arena agent's response into `ARENA_OUTPUT = r""" ... """` (or leave `ARENA_OUTPUT` empty and run Cell 3 to use the interactive paste box + **Validate (`og check`) & Submit** button).
   - Extracts JSON from markdown fences or prose, unwraps accidental `{task, salt, answer}` envelopes without misreading `read`'s string `"answer"` field, coerces numeric `potency.value` to decimal strings, strips invalid optional fields, and aligns every `{start, end, quote}` span to exact UTF-8 byte offsets from byte `0` of `source_bytes` (preferring occurrences overlapping `ask.payload.span`).
   - Runs **`og check <task> answer.json --hub rd`** locally (rendering a **1-click Copy Repair Prompt** with zero penalty on any refusal) and submits via **`og submit <task> answer.json --hub rd`** (automatically re-taking via `og take` if a 30-minute lease just expired). Supports `{"drop": true, "why": "..."}` via `og drop`.

4. **Cells 4 & 5 (`Status / Lease Renewal / Drop` & `Points / Leaderboard / Public @jetmanmuller Handle`):**
   - **Cell 4:** Check active leases & judge verdicts (`og status`, `og handins`, `og status --wait 120`), preview the open board without taking a lease (`og board --hub rd`), renew a long-running lease (`og milestone`), or drop a held task (`og drop`).
   - **Cell 5:** Check `rd` points and tier progress (`og points --hub rd`), view the leaderboard (`og leaderboard --hub rd`), or toggle public `@jetmanmuller` display (`browser_relogin_to_toggle_show`, `gh_show_github_login`, or `hide_github_login`).
