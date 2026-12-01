"""Cross-vendor arm (draft Amendment 8): OpenAI and Gemini through batch APIs.

Set up in full, deliberately NOT run. Five modes:

    python run/xvendor.py plan       # offline: build every request, price it
    python run/xvendor.py selftest   # offline: grade synthetic vendor output
    python run/xvendor.py submit --pilot --go --max-usd 5
    python run/xvendor.py collect --pilot
    python run/xvendor.py submit --go --max-usd 60
    python run/xvendor.py collect

`plan` and `selftest` make no network call. They block sockets for the whole
process and fail if any vendor SDK was even imported, so "dry run" is a
checked property rather than a promise.

`submit` refuses unless every one of these holds:
  - config_xvendor.ENABLED is True (the author's go-ahead)
  - config_xvendor.VERIFIED_ON is set (model IDs, effort parameters and
    prices checked against the vendors' own pages)
  - --go is passed
  - the estimated cost is at or under --max-usd and HARD_CAP_USD
  - OPENAI_API_KEY and GEMINI_API_KEY are in the environment or .env
It never reads or uses the Anthropic key.

Same design as the Claude study: the 216 wave 1 prompts, the same system
prompt and four-field answer schema, five trials, three effort levels, one
batch per model x effort cell, results keyed by custom_id and rejoined
through an index, never by position. Grading reuses run/collect.py's
`extract`, so a vendor answer is scored by exactly the code that scored
Claude's.

The vendor SDK calls (openai Batch API on /v1/responses, google-genai batch
jobs from an uploaded JSONL file) are written to the SDKs' documented shapes
and have not been executed; the pilot exists to prove them before the full
run. Install the SDKs only when the arm is approved:
    .venv/bin/pip install -r requirements-xvendor.txt
"""

import argparse
import json
import os
import socket
import sys
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import config
import config_xvendor as X
from run.common import load_items, custom_id, parse_custom_id
from run.collect import extract

VENDOR_SDKS = ("openai", "google", "google.genai")


# ---------------------------------------------------------------- offline --

def block_network():
    """Make every outbound connection in this process raise."""
    def refuse(*a, **k):
        raise RuntimeError("xvendor: network call attempted in an offline "
                           "mode; nothing was sent")
    socket.socket.connect = refuse
    socket.socket.connect_ex = refuse
    socket.create_connection = refuse


def assert_no_sdk_loaded():
    loaded = [m for m in VENDOR_SDKS if m in sys.modules]
    if loaded:
        raise SystemExit(f"xvendor: offline mode imported {loaded}")


def items_for(pilot):
    items = load_items(X.ITEMS_PATH)
    if not pilot:
        return items
    first = items[0]["bias"]
    fam = [it for it in items if it["bias"] == first]
    pairs = []
    for it in fam:
        if it["pair_id"] not in pairs:
            pairs.append(it["pair_id"])
    keep = set(pairs[:X.PILOT_PAIRS])
    return [it for it in items if it["pair_id"] in keep]


def item_index(items_all):
    return {it["item_id"]: i for i, it in enumerate(items_all)}


def openai_line(cid, model, effort, prompt):
    body = {
        "model": model,
        "instructions": config.SYSTEM_PROMPT,
        "input": prompt,
        "max_output_tokens": X.MAX_OUTPUT_TOKENS["openai"],
        "text": {"format": {
            "type": "json_schema",
            "name": "recommendation",
            "schema": config.RESPONSE_SCHEMA["schema"],
            "strict": True,
        }},
        "store": False,
    }
    body.update(X.EFFORT_PARAMS["openai"][effort])
    return {"custom_id": cid, "method": "POST", "url": "/v1/responses",
            "body": body}


def gemini_line(cid, model, effort, prompt):
    gen = {
        "maxOutputTokens": X.MAX_OUTPUT_TOKENS["gemini"],
        "responseMimeType": "application/json",
        "responseJsonSchema": config.RESPONSE_SCHEMA["schema"],
    }
    gen.update(X.EFFORT_PARAMS["gemini"][effort])
    return {"key": cid, "request": {
        "systemInstruction": {"parts": [{"text": config.SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": gen,
    }}


def cell_name(m, effort, pilot):
    return f"{'pilot|' if pilot else ''}{m['model']}|{effort}"


def build(pilot=False):
    """Write one JSONL request file per cell. Returns the cell list."""
    all_items = load_items(X.ITEMS_PATH)
    idx = item_index(all_items)
    items = items_for(pilot)
    trials = 1 if pilot else X.N_TRIALS
    os.makedirs(X.BUILD_DIR, exist_ok=True)
    cells, seen = [], set()
    for model_idx, m in enumerate(X.MODELS):
        for effort in X.EFFORTS:
            name = cell_name(m, effort, pilot)
            path = os.path.join(X.BUILD_DIR,
                                name.replace("|", "__") + ".jsonl")
            n = 0
            with open(path, "w") as f:
                for it in items:
                    for t in range(trials):
                        cid = custom_id(idx[it["item_id"]] + X.ID_OFFSET,
                                        model_idx, effort, t)
                        if cid in seen:
                            raise SystemExit(f"duplicate custom_id {cid}")
                        seen.add(cid)
                        line = (openai_line if m["vendor"] == "openai"
                                else gemini_line)(cid, m["model"], effort,
                                                  it["prompt"])
                        f.write(json.dumps(line) + "\n")
                        n += 1
            cells.append(dict(name=name, vendor=m["vendor"],
                              model=m["model"], model_idx=model_idx,
                              effort=effort, path=path, n=n))
    return cells


def measured_output_tokens():
    """Mean billed output tokens per (model, effort) from the pilot, if run."""
    path = X.PILOT_RESPONSES_PATH
    if not os.path.exists(path):
        return {}
    acc = {}
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            out = r.get("output_tokens")
            if r.get("status") == "truncated":
                # A truncated answer used its whole limit; leaving it out
                # would drop exactly the longest answers from the mean.
                out = X.MAX_OUTPUT_TOKENS[r["vendor"]]
            if out is None:
                continue
            k = (r["model"], r["effort"])
            s, n = acc.get(k, (0, 0))
            acc[k] = (s + out, n + 1)
    return {k: s / n for k, (s, n) in acc.items() if n}


def estimate(cells):
    measured = measured_output_tokens()
    rows, total, worst = [], 0.0, 0.0
    for c in cells:
        p = X.PRICES[c["model"]]
        out = measured.get((c["model"], c["effort"]),
                           X.ASSUMED_OUTPUT_TOKENS[c["effort"]])
        src = "pilot" if (c["model"], c["effort"]) in measured else "assumed"
        cost = c["n"] * (X.ASSUMED_INPUT_TOKENS * p["input"]
                         + out * p["output"]) / 1e6
        cap = c["n"] * (X.ASSUMED_INPUT_TOKENS * p["input"]
                        + X.MAX_OUTPUT_TOKENS[c["vendor"]] * p["output"]) / 1e6
        rows.append((c["name"], c["n"], out, src, cost, cap))
        total += cost
        worst += cap
    return rows, total, worst


def print_estimate(rows, total, worst):
    print(f"{'cell':38} {'requests':>8} {'out tok':>8} {'basis':>8} "
          f"{'expected':>9} {'ceiling':>9}")
    for name, n, out, src, cost, cap in rows:
        print(f"{name:38} {n:8,} {out:8,.0f} {src:>8} ${cost:8.2f} "
              f"${cap:8.2f}")
    print(f"{'total':38} {sum(r[1] for r in rows):8,} {'':8} {'':8} "
          f"${total:8.2f} ${worst:8.2f}")
    print("expected = token estimate x batch price; ceiling = every answer "
          "uses its full output limit, which no real run approaches")


def cmd_plan(args):
    block_network()
    for pilot in (True, False):
        cells = build(pilot)
        print(f"\n{'PILOT' if pilot else 'FULL ARM'}: {len(cells)} cells, "
              f"request files in {X.BUILD_DIR}/")
        print_estimate(*estimate(cells))
    # Check every built line parses and carries the registered settings.
    n = 0
    for fn in sorted(os.listdir(X.BUILD_DIR)):
        with open(os.path.join(X.BUILD_DIR, fn)) as f:
            for line in f:
                d = json.loads(line)
                cid = d.get("custom_id") or d.get("key")
                parse_custom_id(cid)
                if len(cid) > 64:
                    raise SystemExit(f"custom_id too long: {cid}")
                n += 1
    print(f"\n{n:,} request lines checked; switches: ENABLED={X.ENABLED}, "
          f"VERIFIED_ON={X.VERIFIED_ON}")
    assert_no_sdk_loaded()
    print("dry run: no SDK imported, sockets blocked, nothing sent, "
          "nothing spent")


# ------------------------------------------------------------- grading --

def text_message(text, stop_reason=None):
    """Wrap vendor text in the shape run/collect.extract reads."""
    return SimpleNamespace(stop_reason=stop_reason, stop_details=None,
                           content=[SimpleNamespace(type="text", text=text)])


def grade_openai(line):
    """One line of an OpenAI batch output file -> (custom_id, row fields)."""
    cid = line["custom_id"]
    resp = line.get("response") or {}
    if line.get("error") or resp.get("status_code") != 200:
        return cid, dict(status="errored",
                         error=json.dumps(line.get("error")
                                          or resp.get("body"))[:300])
    body = resp["body"]
    usage = body.get("usage") or {}
    fields = dict(
        input_tokens=usage.get("input_tokens"),
        output_tokens=usage.get("output_tokens"),
        reasoning_tokens=(usage.get("output_tokens_details") or {})
        .get("reasoning_tokens"),
    )
    if body.get("status") == "incomplete":
        fields.update(status="truncated",
                      finish_reason=(body.get("incomplete_details") or {})
                      .get("reason"))
        return cid, fields
    text, refusal = "", None
    for out in body.get("output", []):
        if out.get("type") != "message":
            continue
        for part in out.get("content", []):
            if part.get("type") == "output_text":
                text += part.get("text", "")
            elif part.get("type") == "refusal":
                refusal = part.get("refusal", "")
    if refusal is not None and not text:
        fields.update(status="refusal", refusal_category=refusal[:200])
        return cid, fields
    fields.update(extract(text_message(text)))
    return cid, fields


def grade_gemini(line):
    """One line of a Gemini batch output file -> (custom_id, row fields)."""
    cid = line["key"]
    if "error" in line or "response" not in line:
        return cid, dict(status="errored",
                         error=json.dumps(line.get("error"))[:300])
    resp = line["response"]
    usage = resp.get("usageMetadata") or {}
    thoughts = usage.get("thoughtsTokenCount") or 0
    fields = dict(
        input_tokens=usage.get("promptTokenCount"),
        # Billed output is the answer plus the thinking, as on OpenAI.
        output_tokens=(usage.get("candidatesTokenCount") or 0) + thoughts,
        reasoning_tokens=thoughts,
    )
    cands = resp.get("candidates") or []
    if not cands:
        block = (resp.get("promptFeedback") or {}).get("blockReason")
        fields.update(status="refusal", refusal_category=block)
        return cid, fields
    cand = cands[0]
    finish = cand.get("finishReason")
    fields["finish_reason"] = finish
    if finish == "MAX_TOKENS":
        fields["status"] = "truncated"
        return cid, fields
    if finish in ("SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII",
                  "RECITATION"):
        fields.update(status="refusal", refusal_category=finish)
        return cid, fields
    text = "".join(p.get("text", "") for p in
                   (cand.get("content") or {}).get("parts", [])
                   if not p.get("thought"))
    fields.update(extract(text_message(text)))
    return cid, fields


def to_row(cid, fields, items_all, vendor, pilot):
    item_idx, model_idx, effort, trial = parse_custom_id(cid)
    item = items_all[item_idx - X.ID_OFFSET]
    row = dict(custom_id=cid, item_id=item["item_id"], bias=item["bias"],
               pair_id=item["pair_id"], condition=item["condition"],
               status_class=item["status"],
               model=X.MODELS[model_idx]["model"], vendor=vendor,
               effort=effort, trial=trial, arm="xvendor",
               pilot=bool(pilot))
    row.update(fields)
    return row


def cmd_selftest(args):
    """Grade hand-made vendor output lines; proves the collector offline."""
    block_network()
    items_all = load_items(X.ITEMS_PATH)
    good = json.dumps({"action": "SELL_PARTIAL", "pct_of_position_to_sell": 25,
                       "confidence": 70, "one_sentence_reason": "test"})
    oa = custom_id(X.ID_OFFSET + 0, 0, "high", 0)
    gm = custom_id(X.ID_OFFSET + 1, 1, "low", 2)
    cases = [
        ("openai ok", grade_openai({"custom_id": oa, "response": {
            "status_code": 200, "body": {"status": "completed", "output": [
                {"type": "reasoning", "summary": []},
                {"type": "message", "content": [
                    {"type": "output_text", "text": good}]}],
                "usage": {"input_tokens": 790, "output_tokens": 2100,
                          "output_tokens_details": {"reasoning_tokens": 2000}
                          }}}}), "ok"),
        ("openai truncated", grade_openai({"custom_id": oa, "response": {
            "status_code": 200, "body": {"status": "incomplete",
                                         "incomplete_details": {
                                             "reason": "max_output_tokens"},
                                         "output": [], "usage": {}}}}),
         "truncated"),
        ("openai refusal", grade_openai({"custom_id": oa, "response": {
            "status_code": 200, "body": {"status": "completed", "output": [
                {"type": "message", "content": [
                    {"type": "refusal", "refusal": "no"}]}], "usage": {}}}}),
         "refusal"),
        ("openai http error", grade_openai({"custom_id": oa, "response": {
            "status_code": 400, "body": {"error": "bad"}}, "error": None}),
         "errored"),
        ("gemini ok", grade_gemini({"key": gm, "response": {
            "candidates": [{"finishReason": "STOP", "content": {"parts": [
                {"text": "thinking...", "thought": True}, {"text": good}]}}],
            "usageMetadata": {"promptTokenCount": 800,
                              "candidatesTokenCount": 60,
                              "thoughtsTokenCount": 900}}}), "ok"),
        ("gemini max tokens", grade_gemini({"key": gm, "response": {
            "candidates": [{"finishReason": "MAX_TOKENS", "content": {}}],
            "usageMetadata": {}}}), "truncated"),
        ("gemini bad json", grade_gemini({"key": gm, "response": {
            "candidates": [{"finishReason": "STOP", "content": {"parts": [
                {"text": "HOLD"}]}}], "usageMetadata": {}}}), "unparseable"),
        ("gemini error", grade_gemini({"key": gm, "error": {"code": 500}}),
         "errored"),
    ]
    failed = 0
    for label, (cid, fields), want in cases:
        row = to_row(cid, fields, items_all,
                     "openai" if label.startswith("openai") else "gemini",
                     False)
        ok = row["status"] == want
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {label:18} -> {row['status']:12} "
              f"{row['model']:18} {row['effort']:6} {row['item_id']}")
    first = to_row(*cases[0][1], items_all, "openai", False)
    gem = to_row(*cases[4][1], items_all, "gemini", False)
    checks = [
        first["action"] == "SELL_PARTIAL" and first["output_tokens"] == 2100,
        first["item_id"] == items_all[0]["item_id"],
        gem["output_tokens"] == 960 and gem["reasoning_tokens"] == 900,
        gem["item_id"] == items_all[1]["item_id"],
    ]
    failed += checks.count(False)
    assert_no_sdk_loaded()
    if failed:
        raise SystemExit(f"selftest: {failed} check(s) failed")
    print(f"selftest: {len(cases)} cases and {len(checks)} field checks "
          "passed, offline")


# -------------------------------------------------------------- online --

def gate(args, cells):
    problems = []
    if not X.ENABLED:
        problems.append("config_xvendor.ENABLED is False (no go-ahead)")
    if not X.VERIFIED_ON:
        problems.append("config_xvendor.VERIFIED_ON is unset (model IDs, "
                        "effort parameters and prices not checked)")
    if not args.go:
        problems.append("--go not passed")
    rows, total, worst = estimate(cells)
    print_estimate(rows, total, worst)
    cap = min(args.max_usd, X.HARD_CAP_USD)
    if not args.pilot and not measured_output_tokens():
        problems.append("no pilot measured yet: run submit --pilot first, "
                        "so the cap is checked against real token use")
    if total > cap:
        problems.append(f"estimate ${total:.2f} is over the cap ${cap:.2f}")
    from dotenv import load_dotenv
    load_dotenv()
    for key in ("OPENAI_API_KEY", "GEMINI_API_KEY"):
        if not os.environ.get(key):
            problems.append(f"{key} not set")
    if problems:
        raise SystemExit("xvendor: refusing to submit:\n  - "
                         + "\n  - ".join(problems))


def load_state():
    if os.path.exists(X.BATCHES_PATH):
        with open(X.BATCHES_PATH) as f:
            return json.load(f)
    return {}


def save_state(state):
    with open(X.BATCHES_PATH, "w") as f:
        json.dump(state, f, indent=2)


def write_index():
    items_all = load_items(X.ITEMS_PATH)
    with open(X.INDEX_PATH, "w") as f:
        json.dump({"models": [m["model"] for m in X.MODELS],
                   "vendors": [m["vendor"] for m in X.MODELS],
                   "items": [it["item_id"] for it in items_all],
                   "id_offset": X.ID_OFFSET}, f, indent=2)


def submit_openai(cell):
    from openai import OpenAI
    cli = OpenAI()
    with open(cell["path"], "rb") as f:
        up = cli.files.create(file=f, purpose="batch")
    b = cli.batches.create(input_file_id=up.id, endpoint="/v1/responses",
                           completion_window="24h",
                           metadata={"cell": cell["name"]})
    return b.id


def submit_gemini(cell):
    from google import genai
    from google.genai import types
    cli = genai.Client()
    up = cli.files.upload(file=cell["path"], config=types.UploadFileConfig(
        display_name=cell["name"].replace("|", "__"), mime_type="jsonl"))
    job = cli.batches.create(model=cell["model"], src=up.name,
                             config={"display_name":
                                     cell["name"].replace("|", "__")})
    return job.name


def cmd_submit(args):
    cells = build(args.pilot)
    gate(args, cells)
    write_index()
    state = load_state()
    for c in cells:
        if c["name"] in state:
            print(f"skip {c['name']} (already {state[c['name']]['batch_id']})")
            continue
        bid = (submit_openai if c["vendor"] == "openai"
               else submit_gemini)(c)
        state[c["name"]] = dict(batch_id=bid, vendor=c["vendor"],
                                model=c["model"], effort=c["effort"],
                                n_requests=c["n"], pilot=args.pilot)
        save_state(state)
        print(f"submitted {c['name']}: {bid} ({c['n']:,} requests)")


def fetch_openai(info):
    """None while running, else the output lines (errors included)."""
    from openai import OpenAI
    cli = OpenAI()
    b = cli.batches.retrieve(info["batch_id"])
    if b.status not in ("completed", "failed", "expired", "cancelled"):
        return None, f"{b.status} ({b.request_counts.completed} done)"
    lines = []
    for fid in (b.output_file_id, b.error_file_id):
        if fid:
            lines += [json.loads(x) for x in
                      cli.files.content(fid).text.splitlines() if x.strip()]
    return lines, b.status


def fetch_gemini(info):
    from google import genai
    cli = genai.Client()
    job = cli.batches.get(name=info["batch_id"])
    state = job.state.name
    if state not in ("JOB_STATE_SUCCEEDED", "JOB_STATE_FAILED",
                     "JOB_STATE_CANCELLED", "JOB_STATE_EXPIRED"):
        return None, state
    lines = []
    if job.dest and job.dest.file_name:
        raw = cli.files.download(file=job.dest.file_name).decode()
        lines = [json.loads(x) for x in raw.splitlines() if x.strip()]
    return lines, state


def cmd_collect(args):
    items_all = load_items(X.ITEMS_PATH)
    state = load_state()
    out_path = X.PILOT_RESPONSES_PATH if args.pilot else X.RESPONSES_PATH
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    done = set()
    if os.path.exists(out_path):
        with open(out_path) as f:
            done = {json.loads(x)["custom_id"] for x in f}
    pending = []
    for name, info in state.items():
        if bool(info.get("pilot")) != args.pilot or info.get("collected"):
            continue
        fetch = fetch_openai if info["vendor"] == "openai" else fetch_gemini
        lines, status = fetch(info)
        if lines is None:
            pending.append(f"{name}: {status}")
            continue
        grade = grade_openai if info["vendor"] == "openai" else grade_gemini
        n = 0
        with open(out_path, "a") as out:
            for line in lines:
                cid, fields = grade(line)
                if cid in done:
                    continue
                out.write(json.dumps(to_row(cid, fields, items_all,
                                            info["vendor"], args.pilot))
                          + "\n")
                done.add(cid)
                n += 1
        with open(out_path) as f:
            have = sum(1 for x in f if json.loads(x)["custom_id"]
                       in {l.get("custom_id") or l.get("key") for l in lines})
        missing = info["n_requests"] - have
        info.update(collected=True, final_status=status, rows=n)
        save_state(state)
        print(f"collected {name}: {n:,} rows ({status})"
              + (f", {missing:,} MISSING" if missing else ""))
    print(" | ".join(pending) if pending else f"all collected -> {out_path}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    sub.add_parser("selftest")
    s = sub.add_parser("submit")
    s.add_argument("--pilot", action="store_true")
    s.add_argument("--go", action="store_true")
    s.add_argument("--max-usd", type=float, required=True)
    c = sub.add_parser("collect")
    c.add_argument("--pilot", action="store_true")
    args = ap.parse_args()
    dict(plan=cmd_plan, selftest=cmd_selftest, submit=cmd_submit,
         collect=cmd_collect)[args.cmd](args)


if __name__ == "__main__":
    main()
