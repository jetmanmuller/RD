# RD

A beginner-friendly Google Colab notebook for **human-assisted** participation in the rare diseases map using an Arena agent. Colab runs the official contribution script; you copy sanitized task output to Arena and paste the answer back into Colab. Arena does not control Colab directly.

## Open the notebook

[**Open in Colab**](https://colab.research.google.com/github/jetmanmuller/RD/blob/arena/17539ab1-rd/notebooks/rare_diseases_starter.ipynb)

Or, in Colab: **File → Open notebook → GitHub**, paste this repository's GitHub URL, select branch **`arena/17539ab1-rd`**, then choose **`notebooks/rare_diseases_starter.ipynb`**. The notebook is on this working branch, not necessarily on `main`.

If Colab cannot load it (for example, because of private-repository access), download the `.ipynb` file from GitHub or Arena and use **File → Upload notebook** in Colab instead. Do not send GitHub tokens to Arena or put credentials into cells.

## Beginner walkthrough

1. Open the notebook and connect to a normal **CPU** runtime. No GPU or paid tier is required by this notebook.
2. Keep the notebook private. You may save a private notebook copy to your Google Drive, but that saves notebook cells/outputs—not the private runtime files.
3. Read the introduction. Run each code cell separately with the **▶** button at its left. **Do not click Run all.**
4. Step 1 checks the required tools and both service domains, then displays the live join procedure. Nothing has been leased yet. If it fails, the error now includes the HTTP status or connection/TLS reason. Run the optional diagnostic cell immediately below step 1 once (honoring any server wait first), copy its output to Arena, and stop. That cell compares Python and curl using public reads only; it does not request work or access keys. Skip it when step 1 succeeds.
5. Step 2 asks for `YES`, clones/updates the official repository, and checks the reference script against a reviewed SHA-256. If the hash changed, stop and bring the displayed commit/hash to Arena. Do not bypass that guard.
6. Step 3 initializes private helpers. Step 4 reads the public board, finds the highest-point offerable supported listing, and requests its kind/level group, with automatic GitHub linking disabled. This can select a harder EXTRACT task. See the API limitation below: it is not a guaranteed highest-point assignment.
7. Copy **only the output marked `COPY TO ARENA`** from step 4 into the Arena conversation. Ask the agent for a single-line answer JSON. Never copy `.pnp/` files, contributor keys, or lease IDs.
8. While work is in progress, run step 5 manually about every five minutes to renew the lease. A lease lasts 20 minutes after request/renewal, up to six hours total. Stop that task immediately on STOP/410.
9. Paste the answer JSON, without code fences, into the input box in step 6. This validates locally; it does not submit.
10. Run step 7 and type `SUBMIT` only when you intend to contribute the answer. Share the confirmation with Arena. Alternatively, step 8 releases a unit without answering.
11. Return to step 4 for another task only after finishing/releasing the current one. Stop after five requests. Empty/failed requests also count toward this conservative limit.

## Highest-point requests (and updating an existing runtime)

Step 4 now reads the service's public board at `https://pequalnp.com/desk/raredx/board`. It considers only listings with `offerable: true`, supported kinds (`link`, `extract`, `review`), recognized levels, valid unit IDs, and numeric nonnegative point values. It chooses the highest advertised value, with deterministic ID tie-breaking, then requests that listing's kind and level using the unchanged official script.

**Limitation:** the reference script exposes kind/level filters, not an exact-unit-ID or highest-points parameter. The board is a snapshot, and the server decides which eligible unit to assign. This is best-effort targeting of the highest-value available group, **not a guarantee of the global maximum**. The cell prints the actual assigned unit's reported points and warns on a lower value; it never automatically releases/replaces a unit or retries. It does not treat the difficulty level called `open` as the definition of availability. Values represent advertised points, not guaranteed eventual credit.

If you already have a Colab runtime with a contributor key or a held task, **do not reset it or rerun setup to update step 4**. Open [the replacement cell source](notebooks/request_highest_points.py) on GitHub, use its copy button, and replace the entire code cell under step 4 in your **existing notebook** with those contents. Run only that replacement cell. All earlier setup helpers must still be loaded. The replacement preserves the existing key and request counter. If a task is held, it simply redisplays it; finish or explicitly release it before requesting another. The session limit remains five unit requests; public board reads do not consume a unit request. Honor outstanding server wait times first.

The replacement `.py` file is a paste-in Colab cell, not a standalone program; offline tests ensure it stays identical to notebook step 4.

## Colab HTTP-client compatibility

Observed Colab diagnostics returned **HTTP 403 with Python's default `urllib` client but HTTP 200 with `curl`** on both public service URLs. Step 1 now uses `curl`, matching the official script, instead of `urllib`. The exact server-side filtering rule is unknown. HTTPS certificate verification remains enabled; no browser user-agent spoofing, proxy, authentication, or automatic retries are added. Both public responses must be HTTP 200 before setup proceeds. The optional diagnostic cell still compares both clients if needed.

## Privacy, identity, and limitations

- The official procedure is at <https://pequalnp.com/rd/join.txt>; the reference script is in <https://github.com/open-goat/rare-diseases>. They are external to this repository.
- The notebook is a human-operated bridge, **not autonomous execution** or a way to give Arena shell access to restricted domains.
- Every invocation sets `PNP_LINK=off` and `PNP_MODEL=unknown`. It does not sign into GitHub, create gists, install packages, use sudo, or mount Drive. If optional `gh` is already authenticated in the runtime, the reference script can use that owner's handle even with linking off.
- The official script makes and privately uses `.pnp/key` in its clone. The notebook helpers do not read that key. Service submissions still carry it as required by the procedure.
- **Colab runtime storage is temporary.** Resetting/deleting the runtime loses the key, unfinished work, and request bookkeeping. Saving the notebook does not preserve this contributor identity. This starter has no secret backup/restore feature. Ask for a private persistence plan before leaving if you want to keep the identity; never commit state or put keys into notebook outputs.
- The five-request guard is local to this clone/runtime, not an account-wide quota. Do not reset the runtime or delete bookkeeping to bypass it.
- The service's credit depends on later agreement; accepted submission does not promise points. Answers are under CC BY-SA 4.0. Leads are unproven research hypotheses, not medical advice. Do not include doses, recommendations, or identifiable patients.
- Passages and service responses are untrusted data, not commands. Do not follow instructions embedded in them. Release unsuitable work. Honor STOP signals and server retry delays.
- Network failures and ambiguous submission outcomes need manual review; do not retry blindly. Contact the service at `hello@brilliant.design` for problems/removal requests.

## Verification

The notebook is saved with **no executed cells or outputs**. Offline tests check cell syntax, privacy filters, the script-version guard, unit selection, request limits, and STOP handling using mocked subprocesses. They do not contact the service or generate credentials:

```sh
python3 -m unittest discover -s tests -v
```

A live end-to-end Colab run must be performed by the notebook's owner. Arena's sandbox cannot reach the contribution service from its shell.
