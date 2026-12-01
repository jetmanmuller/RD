def highest_point_offer(board):
    if not isinstance(board, dict) or not isinstance(board.get("gaps"), list):
        raise RuntimeError("Unrecognized public board format. Stop and ask Arena.")
    eligible = []
    for row in board["gaps"]:
        if not isinstance(row, dict) or row.get("offerable") is not True:
            continue
        points = row.get("points")
        if (row.get("kind") not in ("link", "extract", "review")
                or row.get("level") not in ("warmup", "solid", "hard", "open")
                or type(points) is not int or not 0 <= points <= 10000
                or not isinstance(row.get("id"), str)
                or not re.fullmatch(r"U-[0-9a-f]{16}", row["id"])):
            continue
        eligible.append(row)
    if not eligible:
        raise RuntimeError("No valid offerable supported listing. No unit requested; stop and ask Arena.")
    return min(eligible, key=lambda row: (-row["points"], row["id"]))

if held_units():
    task_output = rare("show", current_unit())
else:
    s = session()
    if s["ended"]:
        raise RuntimeError("Session ended by a repository STOP notice; do not continue.")
    if s["requests"] >= 5:
        raise RuntimeError("Five-request limit reached. Stop and report to Arena.")
    # Public read only: no key or lease is sent with the board request.
    choice = highest_point_offer(json.loads(public_get("https://pequalnp.com/desk/raredx/board")))
    print(f"Highest eligible board listing: {choice['points']} points; "
          f"{choice['level']} {choice['kind']} ({choice['id']}).")
    print("Requesting that group, not that exact ID. No automatic retries or replacements.")
    # Reserve before leasing, so failures/restarts do not silently exceed the limit.
    s["requests"] += 1
    save_session(s)
    task_output = rare("next", "--kind", choice["kind"], "--level", choice["level"])
    if held_units():
        # Read only nonsecret task fields; do not display raw metadata or lease details.
        gap = json.loads(held_units()[0].read_text()).get("gap", {})
        actual = gap.get("points")
        if type(actual) is int:
            print("Assigned unit's reported points:", actual)
            if actual < choice["points"]:
                print("NOTICE: assigned value is below the board target. Task retained; no automatic swap.")
        else:
            print("Assigned point value not available. Do not assume the target was obtained.")
print("COPY TO ARENA — official task output; lease IDs removed")
print(task_output)
print("Requests used:", session()["requests"], "of 5. No answer has been submitted by this cell.")
