"""Method 3: LLM prompting. A large language model (LLM) reads the diagram as text and judges every relationship.

PLAIN-LANGUAGE IDEA
  We write the diagram out as plain text (tables, columns, keys, foreign keys, a few sample rows), add instructions that
  define the 7 error types, and ask the model to fill in a fixed answer form: for each relationship, is it correct, and
  if not, which error and what fix. No training: the model only sees the instructions (zero-shot) or the instructions
  plus 3 worked examples (few-shot). Design: docs/METHODS.md, section "Method 3".

WHAT IS IN HERE
  1. serialize(): diagram -> text. Relationships are shown with neutral ids R1, R2, ... because the benchmark's relationship
     names spell out the ORIGINAL foreign key (for example "Order.customer_id->Customer.id"); showing them would give away
     the answer for wrong-table and swap errors.
  2. One request per diagram. The answer form is a "tool" with a JSON schema, so the reply is always machine-readable.
     Prompt styles: "zero" (zero-shot), "few" (few-shot, 3 examples from the TRAIN split), "cot" (checklist: the model
     answers 5 check questions per relationship before its verdict, a simple chain-of-thought).
     Verbosity of the instructions: "terse", "medium", "detailed" (Paper 1 found that the least descriptive prompt did best).
  3. Name-blind run (idea from Paper 4): tables and columns are renamed T1, T1.c2, ... A relationship whose verdict changes
     between the normal and the name-blind run is marked "prior_driven" (the answer depended on names, so trust it less).
  4. Rule-verified hybrid: the LLM proposes; a structural claim is kept only if Method 1 also finds an error on that
     relationship (otherwise it is treated as a hallucination and dropped); wrong-table claims are kept as they are.
  Every answer is stored in results/llm_cache.jsonl, so re-scoring costs nothing and results can be re-checked without the API.

WHERE THE MODEL RUNS (backend)
  "nrp" (default): open models hosted free for research by the National Research Platform (NRP, https://nrp.ai/llms),
         OpenAI-compatible API at https://ellm.nrp-nautilus.io/v1; personal key in the environment variable NRP_API_KEY.
  "anthropic": Claude models; key in ANTHROPIC_API_KEY.
  "claude-cli": the Claude Code command-line tool on this computer (`claude -p`), using its own login; no key needed.
  "codex-cli": the Codex command-line tool on this computer (`codex exec`), using its own login; no key needed.
  The CLI backends send the same instructions as text and ask for the same JSON answer form. Their command line can be
  changed with the environment variable ERVAL_CLI_CMD (see CLI_CMD below) if a tool version uses different options.
  Keys are read from the environment only, never written in the code. Python standard library only.
"""
import hashlib, json, os, re, shlex, subprocess, tempfile, threading, time, urllib.error, urllib.request
from .mutate import CORE_TYPES
from .output import standard_report

STRUCTURAL = [t for t in CORE_TYPES if t != "FK_WRONG_TARGET"]   # types Method 1 can check exactly

# Settings; change them with configure(). code/evaluate.py passes its --llm-* options here.
CFG = {
    "backend": "nrp",                # nrp (open models, OpenAI-compatible API) | anthropic | claude-cli | codex-cli
    "base_url": "https://ellm.nrp-nautilus.io/v1",   # used by the nrp backend
    "model": "qwen3",                # main model for the full test set; a stronger one is used on a subset
    "reasoning": "off",              # off = answer directly (fast); low / default = let the model "think" first (slower)
    "style": "zero",                 # zero | few | cot
    "verbosity": "medium",           # terse | medium | detailed
    "rows": 20,                      # sample rows shown per table
    "temperature": 0.0,              # 0 = always pick the most likely words (least random); None = API default
    "run": 0,                        # repeat number; each run is cached separately (to measure run-to-run variance)
    "consistency": False,            # also run name-blind and mark relationships whose verdict changes
    "cache": "results/llm_cache.jsonl",
    "offline": False,                # True = answer only from the cache, never call the API
    "workers": 8,                    # parallel requests in prefetch() (NRP fair use: 8 to 16 per model, 2 for kimi / glm-5)
}

# Fix templates, used for the worked examples and when the model leaves the fix empty (same wording as Method 2).
FIX = {
    "FK_TARGET_NOT_KEY": "reference the primary key of the target table (or mark the column unique)",
    "PK_FK_SWAPPED": "reverse the reference: the key side must be the target",
    "FK_TYPE_MISMATCH": "give the FK column the same data type as the referenced column",
    "PK_MISSING": "declare a primary key on the referenced table",
    "FK_WRONG_TARGET": "re-point the FK to the table it actually describes",
    "MN_NO_JUNCTION": "add a junction table with one FK to each side",
    "CARDINALITY_DATA_MISMATCH": "change the declared cardinality to match the data",
}

# Definitions of the error types at three levels of detail (the prompt-verbosity ablation).
DEFS = {
    "terse": {
        "FK_TARGET_NOT_KEY": "the referenced column is not a key",
        "PK_MISSING": "the referenced table has no primary key",
        "PK_FK_SWAPPED": "the two sides are reversed",
        "FK_TYPE_MISMATCH": "the two columns have different data types",
        "FK_WRONG_TARGET": "it points at the wrong table",
        "MN_NO_JUNCTION": "many-to-many without a junction table",
        "CARDINALITY_DATA_MISMATCH": "the cardinality contradicts the sample rows",
    },
    "medium": {
        "FK_TARGET_NOT_KEY": "the referenced (TO) column is neither the primary key nor unique",
        "PK_MISSING": "the referenced (TO) table has no primary key at all",
        "PK_FK_SWAPPED": "the reference runs the wrong way: the TO column is an ordinary column while the FROM column "
                         "is the single primary key of its table",
        "FK_TYPE_MISMATCH": "the FROM column and the TO column have different data types",
        "FK_WRONG_TARGET": "the structure is fine (it points at a primary key of the same type), but at the wrong table: "
                           "the column's name or values belong to another table",
        "MN_NO_JUNCTION": "the cardinality is M:N; a many-to-many link must go through a junction table",
        "CARDINALITY_DATA_MISMATCH": "the declared cardinality is 1:1 but the FROM column repeats values in the sample rows",
    },
    "detailed": {
        "FK_TARGET_NOT_KEY": "A foreign key must reference a candidate key. Error if the TO column is neither marked PK "
                             "nor UNIQUE (and the FROM column is not itself the key, see PK_FK_SWAPPED). "
                             "Example: Order.customer_id -> Customer.name.",
        "PK_MISSING": "The TO table declares no primary key at all, so nothing can be referenced safely. Use this type "
                      "(not FK_TARGET_NOT_KEY) for every relationship that points at such a table. Example: Customer has no PK.",
        "PK_FK_SWAPPED": "PK side and FK side are reversed: the TO column is an ordinary (non-key) column while the FROM "
                         "column is the single-column primary key of the FROM table. Example: Customer.id -> Order.customer_id.",
        "FK_TYPE_MISMATCH": "The FROM column and the TO column have different data types (treat int/integer/bigint as the "
                            "same, and varchar/text/char as the same). Example: Order.customer_id varchar -> Customer.id int.",
        "FK_WRONG_TARGET": "Everything is structurally valid (the TO column is a primary key of the same type), but the "
                           "foreign key points at the wrong table: judge from names (customer_id should point at Customer) and "
                           "from the sample values (FK values should exist in the target). Example: Order.customer_id -> Product.id.",
        "MN_NO_JUNCTION": "The relationship is declared M:N directly. Relational designs need a junction table holding one "
                          "FK to each side. Example: Student M:N Course.",
        "CARDINALITY_DATA_MISMATCH": "The declared cardinality contradicts the sample rows: declared 1:1, but the FROM "
                                     "column repeats a value, so many rows point at the same target row (N:1).",
    },
}

CHECKS = ("1 is the TO column a key (PK or UNIQUE)? 2 does the TO table have a primary key? 3 does the reference run the "
          "right way (key side is the target)? 4 do the data types match? 5 does the declared cardinality fit the sample "
          "rows, and is it not M:N? 6 is the TO table the one the FROM column's name and values describe?")

_lock = threading.Lock()
_cache = None            # key -> stored answer, loaded from CFG["cache"] on first use
STATS = {"calls": 0, "cache_hits": 0, "input_tokens": 0, "output_tokens": 0, "api_seconds": 0.0,
         "unanswered": 0, "bad_answers": 0, "truncated": 0}


def configure(**kw):
    """Change settings (model, style, verbosity, rows, run, ...); unknown names are an error. Also resets the counters."""
    for k, v in kw.items():
        if k not in CFG:
            raise KeyError(f"unknown LLM setting '{k}'")
        CFG[k] = v
    for k in STATS:
        STATS[k] = 0.0 if k == "api_seconds" else 0
    for k in VERIFY:
        VERIFY[k] = 0


# ------------------------------------------------------------------ diagram -> text
def anonymizer(d):
    """Make the name-blind renaming: table -> T1, T2 ...; column -> c1, c2 ... (numbered inside each table)."""
    tmap, cmap = {}, {}
    for i, e in enumerate(d["entities"], 1):
        tmap[e["name"]] = f"T{i}"
        for j, a in enumerate(e["attributes"], 1):
            cmap[(e["name"], a["name"])] = f"c{j}"
    return tmap, cmap


def _cell(v):
    """Show one sample value in at most 24 characters."""
    s = "NULL" if v is None else str(v).replace("\n", " ").replace("|", "/")
    return s if len(s) <= 24 else s[:21] + "..."


def serialize(d, anonymize=False, rows=None):
    """Write the diagram as plain text for the prompt. Relationships get ids R1, R2 ... in diagram order.
    anonymize=True replaces every table and column name (the name-blind run)."""
    rows = CFG["rows"] if rows is None else rows
    tmap, cmap = anonymizer(d) if anonymize else ({}, {})
    T = lambda t: tmap.get(t, t)
    C = lambda t, c: cmap.get((t, c), c)
    data, trunc = d.get("data", {}), set(d.get("data_truncated", []))
    out = ["TABLES (columns: name, data type, constraints)"]
    for e in d["entities"]:
        out.append(f"Table {T(e['name'])}")
        for a in e["attributes"]:
            flags = [f for f, on in (("PK", a.get("pk")), ("UNIQUE", a.get("unique") and not a.get("pk")),
                                     ("NOT NULL", a.get("nullable") is False and not a.get("pk"))) if on]
            out.append(f"  - {C(e['name'], a['name'])} {a.get('type', 'unknown')}" + (" " + " ".join(flags) if flags else ""))
    out.append("")
    out.append("RELATIONSHIPS (each is a foreign key: FROM table.column REFERENCES TO table.column; "
               "cardinality is read from FROM to TO)")
    for i, r in enumerate(d["relationships"], 1):
        out.append(f"  R{i}: {T(r['from'])}.{C(r['from'], r['from_attr'])} -> {T(r['to'])}.{C(r['to'], r['to_attr'])}"
                   f"  [{r.get('cardinality', '?')}]")
    if rows and data:
        out.append("")
        out.append(f"SAMPLE ROWS (at most {rows} per table)")
        for e in d["entities"]:
            R = data.get(e["name"])
            if R is None:
                continue
            cols = [a["name"] for a in e["attributes"]]
            note = f"{min(rows, len(R))} of {len(R)} stored rows" + (", the table has more rows" if e["name"] in trunc else "")
            out.append(f"{T(e['name'])} ({note}): " + " | ".join(C(e["name"], c) for c in cols))
            for x in R[:rows]:
                out.append("  " + " | ".join(_cell(x.get(c)) for c in cols))
    return "\n".join(out)


# ------------------------------------------------------------------ prompt
def tool_schema(n_rel, style):
    """The fixed answer form (a tool the model must call): one entry per relationship."""
    item = {"id": {"type": "string", "description": "relationship id, R1 to R%d" % n_rel}}
    if style == "cot":
        item["checks"] = {"type": "string", "description": "short answers to the 6 check questions, in order"}
    item.update({
        "valid": {"type": "boolean", "description": "true if the PK/FK definition of this relationship is correct"},
        "error_type": {"enum": CORE_TYPES + [None], "description": "null when valid, else the one error type that applies"},
        "fix": {"type": ["string", "null"], "description": "null when valid, else a one-line fix"},
    })
    req = ["id"] + (["checks"] if style == "cot" else []) + ["valid", "error_type", "fix"]
    return {"name": "report_relationships",
            "description": "Report the verdict for every relationship of the diagram, one entry per relationship id.",
            "input_schema": {"type": "object", "required": ["relationships"], "properties": {
                "relationships": {"type": "array", "items": {"type": "object", "required": req, "properties": item}}}}}


def system_prompt(style, verbosity):
    """Instructions: the task, the 7 error types (at the chosen verbosity) and how to answer."""
    s = ["You check ER diagrams. Each relationship is a foreign key (FK). For every relationship decide whether its "
         "primary key / foreign key definition is correct. If it is not, give the ONE error type that applies and a "
         "one-line fix. Most relationships in a diagram are usually correct; flag only real errors.", "", "Error types:"]
    s += [f"- {t}: {DEFS[verbosity][t]}" for t in CORE_TYPES]
    if verbosity != "terse":
        s += ["", "Data types int/integer/bigint count as the same type, and so do varchar/text/char. Sample rows may be "
                  "only part of a table."]
    if style == "cot":
        s += ["", "For each relationship first answer these check questions briefly in the 'checks' field, then give "
                  "the verdict: " + CHECKS]
    s += ["", "Answer only by calling the tool report_relationships, with exactly one entry for every relationship id."]
    return "\n".join(s)


_SHOTS = {}


def _few_shot(anonymize):
    """Three worked examples from the TRAIN split (never test): the smallest one-error diagrams that together cover
    3 different error types, chosen the same way every time. Returns the text block for the prompt."""
    if anonymize in _SHOTS:
        return _SHOTS[anonymize]
    try:
        with open("data/dataset/manifest.jsonl") as f:
            man = [json.loads(l) for l in f]
    except FileNotFoundError:
        return ""
    cand = []
    for m in man:
        if m["split"] == "train" and m["severity"] == 1 and m["n_relationships"] <= 4:
            with open(f"data/dataset/train/{m['id']}.json") as f:
                d = json.load(f)
            cand.append((len(serialize(d, rows=3)), m["id"], d, m))
    cand.sort(key=lambda c: (c[0], c[1]))
    picked, seen = [], set()
    for _, _, d, m in cand:
        t = next(iter(m["rel_labels"].values()))
        if t not in seen:
            picked.append((d, m)); seen.add(t)
        if len(picked) == 3:
            break
    blocks = []
    for k, (d, m) in enumerate(picked, 1):
        ans = [{"id": f"R{i}", "valid": r["name"] not in m["rel_labels"], "error_type": m["rel_labels"].get(r["name"]),
                "fix": FIX.get(m["rel_labels"].get(r["name"]))} for i, r in enumerate(d["relationships"], 1)]
        blocks.append(f"EXAMPLE {k}\n{serialize(d, anonymize, rows=3)}\nCorrect answer: {json.dumps({'relationships': ans})}")
    _SHOTS[anonymize] = "\n\n".join(blocks)
    return _SHOTS[anonymize]


def build_request(d, anonymize=False):
    """Everything sent to the model for one diagram (system text, user text, answer form, limits)."""
    style, n = CFG["style"], len(d["relationships"])
    user = serialize(d, anonymize)
    if style == "few":
        user = ("Here are worked examples, then the diagram to check.\n\n" + _few_shot(anonymize) +
                "\n\nDIAGRAM TO CHECK\n" + user)
    per_rel = 220 if style == "cot" else 90
    return {"system": system_prompt(style, CFG["verbosity"]), "user": user, "tool": tool_schema(n, style),
            "max_tokens": min(16000, 400 + per_rel * n + (0 if CFG["reasoning"] == "off" else 6000))}


# ------------------------------------------------------------------ API call with cache
def _load_cache():
    """Read the answer cache (one JSON per line) into memory, once."""
    global _cache
    if _cache is None:
        _cache = {}
        if os.path.exists(CFG["cache"]):
            with open(CFG["cache"]) as f:
                for line in f:
                    if line.strip():
                        x = json.loads(line); _cache[x["key"]] = x
    return _cache


def _key(req):
    """A fingerprint of the exact request (model, settings, text, run number) used as the cache key."""
    blob = json.dumps([CFG["backend"], CFG["model"], CFG["reasoning"], CFG["temperature"], CFG["run"], req], sort_keys=True)
    # (CLI tools do not let us set the temperature; it is still part of the key so settings stay comparable)
    return hashlib.sha256(blob.encode()).hexdigest()


def _send(url, body, headers, tries=30):
    """POST a JSON body and return the JSON reply. On overload or network trouble, wait longer each time and retry
    (NRP's fair-use page asks batch scripts to retry with growing waits)."""
    data = json.dumps(body).encode()
    for attempt in range(tries):
        r = urllib.request.Request(url, data=data, method="POST", headers={"content-type": "application/json", **headers})
        try:
            with urllib.request.urlopen(r, timeout=600) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            if e.code in (408, 429, 500, 502, 503, 504, 529) and attempt < tries - 1:
                time.sleep(min(120, 2 ** attempt)); continue
            raise RuntimeError(f"API error {e.code}: {e.read().decode()[:500]}")
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt < tries - 1:
                time.sleep(min(120, 2 ** attempt)); continue
            raise


# How to switch "thinking" off or down for each NRP model (from NRP's model table; models not listed get no setting).
_THINK_OFF = {"qwen3": {"chat_template_kwargs": {"enable_thinking": False}},
              "qwen3-small": {"chat_template_kwargs": {"enable_thinking": False}},
              "gemma": {"chat_template_kwargs": {"enable_thinking": False}},
              "gemma-small": {"chat_template_kwargs": {"enable_thinking": False}},
              "deepseek-v4-flash": {"chat_template_kwargs": {"thinking": False}},
              "gpt-oss": {"reasoning_effort": "low"}, "glm-5": {"reasoning_effort": "low"},
              "minimax": {"reasoning_effort": "low"}}


def _post_nrp(req):
    """Send one request to an OpenAI-compatible chat API (NRP) and return a reply in the same shape as Anthropic's
    (content blocks with the tool input, stop reason, token usage), so the rest of the code is shared."""
    key = os.environ.get("NRP_API_KEY")
    if not key:
        raise RuntimeError("set NRP_API_KEY in the environment (key from https://nrp.ai/llmtoken), or use --llm-offline")
    t = req["tool"]
    body = {"model": CFG["model"], "max_tokens": req["max_tokens"],
            "messages": [{"role": "system", "content": req["system"]}, {"role": "user", "content": req["user"]}],
            "tools": [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                                        "parameters": t["input_schema"]}}],
            "tool_choice": {"type": "function", "function": {"name": t["name"]}}}
    if CFG["temperature"] is not None:
        body["temperature"] = CFG["temperature"]
    if CFG["reasoning"] == "off":
        body.update(_THINK_OFF.get(CFG["model"], {}))
    elif CFG["reasoning"] == "low":
        body["reasoning_effort"] = "low"
    rep = _send(CFG["base_url"].rstrip("/") + "/chat/completions", body, {"authorization": f"Bearer {key}"})
    ch = (rep.get("choices") or [{}])[0]
    msg = ch.get("message") or {}
    args = None
    for tc in msg.get("tool_calls") or []:
        args = (tc.get("function") or {}).get("arguments"); break
    if args is None:                              # no tool call: look for a JSON object in the plain text answer
        txt = msg.get("content") or ""
        m = re.search(r"\{.*\}", txt, re.S)
        args = m.group(0) if m else None
    try:
        tool = json.loads(args) if isinstance(args, str) else args
    except json.JSONDecodeError:
        tool = None
    u = rep.get("usage") or {}
    stop = {"length": "max_tokens"}.get(ch.get("finish_reason"), ch.get("finish_reason"))
    return {"content": [{"type": "tool_use", "input": tool}] if tool is not None else [], "stop_reason": stop,
            "usage": {"input_tokens": u.get("prompt_tokens", 0), "output_tokens": u.get("completion_tokens", 0)}}


# Command lines for the CLI backends. {model} is replaced by CFG["model"] ("default" = leave the model choice to the tool),
# {system} by the instructions, {out} by a temporary file for the final answer; the prompt itself goes in on standard input.
# Tools are switched off and the tool runs in an empty temporary folder, so the model only reads the prompt.
CLI_CMD = {
    # --tools "" (no tools), --strict-mcp-config (no MCP servers), --setting-sources "" (no user settings or CLAUDE.md):
    # measured 2026-11-24, this cuts Claude Code's own added text from ~22,000 to ~1,200 tokens per request.
    "claude-cli": "claude -p --output-format json --model {model} --system-prompt {system} "
                  "--tools '' --strict-mcp-config --setting-sources ''",
    "codex-cli": "codex exec --skip-git-repo-check --sandbox read-only --model {model} --output-last-message {out} -",
}


def _cli_prompt(req):
    """Prompt text for a CLI tool: the diagram, then the answer form (JSON schema) and a 'JSON only' rule."""
    return (req["user"] + "\n\nANSWER FORMAT: reply with ONE JSON object only (no other text, no code fences) that "
            "matches this JSON schema:\n" + json.dumps(req["tool"]["input_schema"]))


def _post_cli(req):
    """Run the Claude Code or Codex command-line tool once and return a reply in the shared shape.
    The answer is the first JSON object in the tool's final message."""
    tmpl = os.environ.get("ERVAL_CLI_CMD") or CLI_CMD[CFG["backend"]]
    system = req["system"] + "\nReply with the JSON object only."
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "answer.txt")
        parts = []
        for tok in shlex.split(tmpl):
            if tok == "--model" and CFG["model"] == "default":
                parts.append(None); continue                 # drop "--model {model}" when the tool's default is wanted
            if parts and parts[-1] is None and tok == "{model}":
                continue
            parts.append(tok.replace("{system}", system).replace("{out}", out).replace("{model}", CFG["model"]))
        if CFG["backend"] == "codex-cli":                    # codex has no separate system prompt option here
            prompt = system + "\n\n" + _cli_prompt(req)
            parts = [x for x in parts if x is not None]
        else:
            prompt = _cli_prompt(req)
            parts = [x for x in parts if x is not None]
        for attempt in range(6):
            try:
                p = subprocess.run(parts, input=prompt, capture_output=True, text=True, cwd=tmp, timeout=900)
            except FileNotFoundError:
                raise RuntimeError(f"'{parts[0]}' not found: install it and log in, or set ERVAL_CLI_CMD")
            except subprocess.TimeoutExpired:
                continue
            if p.returncode == 0:
                break
            if attempt == 5:
                raise RuntimeError(f"{parts[0]} failed ({p.returncode}): {(p.stderr or p.stdout)[-500:]}")
            time.sleep(min(300, 15 * 2 ** attempt))           # usage limit or temporary error: wait and retry
        text, usage = p.stdout, {}
        if CFG["backend"] == "claude-cli":
            try:
                j = json.loads(p.stdout)
                text, u = j.get("result", ""), j.get("usage") or {}
                usage = {"input_tokens": u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                         + u.get("cache_creation_input_tokens", 0), "output_tokens": u.get("output_tokens", 0)}
            except json.JSONDecodeError:
                pass
        elif os.path.exists(out):
            text = open(out).read()
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        tool = json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        tool = None
    return {"content": [{"type": "tool_use", "input": tool}] if tool is not None else [], "stop_reason": "end_turn",
            "usage": usage}


def _post(req):
    """Send one request to the chosen backend."""
    if CFG["backend"] in CLI_CMD:
        return _post_cli(req)
    return _post_nrp(req) if CFG["backend"] == "nrp" else _post_anthropic(req)


def _post_anthropic(req):
    """Send one request to the Anthropic Messages API and return the parsed reply. Waits and retries on overload."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("set ANTHROPIC_API_KEY in the environment to run Method 3 (or use the cache: --llm-offline)")
    body = {"model": CFG["model"], "max_tokens": req["max_tokens"], "system": req["system"],
            "messages": [{"role": "user", "content": req["user"]}], "tools": [req["tool"]],
            "tool_choice": {"type": "tool", "name": req["tool"]["name"]}}
    if CFG["temperature"] is not None:
        body["temperature"] = CFG["temperature"]
    return _send("https://api.anthropic.com/v1/messages", body, {"x-api-key": key, "anthropic-version": "2023-06-01"})


def ask(d, anonymize=False, count_hit=True):
    """Get the model's answer form for one diagram: from the cache if this exact request was made before, else from the API."""
    req = build_request(d, anonymize)
    k = _key(req)
    with _lock:
        hit = _load_cache().get(k)
    if hit:
        STATS["cache_hits"] += count_hit
        return hit
    if CFG["offline"]:
        raise RuntimeError("answer not in the cache and offline mode is on")
    t0 = time.time()
    reply = _post(req)
    secs = time.time() - t0
    tool = next((c.get("input") for c in reply.get("content", []) if c.get("type") == "tool_use"), None)
    u = reply.get("usage", {})
    rec = {"key": k, "backend": CFG["backend"], "model": CFG["model"], "reasoning": CFG["reasoning"], "style": CFG["style"], "verbosity": CFG["verbosity"], "run": CFG["run"],
           "anonymized": anonymize, "diagram": d["name"], "answer": tool, "stop_reason": reply.get("stop_reason"),
           "input_tokens": u.get("input_tokens", 0), "output_tokens": u.get("output_tokens", 0), "seconds": round(secs, 2)}
    with _lock:
        _cache[k] = rec
        with open(CFG["cache"], "a") as f:
            f.write(json.dumps(rec) + "\n")
        STATS["calls"] += 1; STATS["input_tokens"] += rec["input_tokens"]
        STATS["output_tokens"] += rec["output_tokens"]; STATS["api_seconds"] += secs
    return rec


def prefetch(diagrams, anonymize=(False,)):
    """Ask for many diagrams in parallel (CFG['workers'] at a time) so the cache is filled before scoring."""
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(d, a) for d in diagrams for a in anonymize]
    with ThreadPoolExecutor(max_workers=CFG["workers"]) as ex:
        list(ex.map(lambda j: ask(*j, count_hit=False), jobs))


# ------------------------------------------------------------------ answer -> standard report
def _restore_names(text, d):
    """In a fix written during the name-blind run, turn T3.c2 / T3 back into the real table and column names."""
    if not text:
        return text
    tmap, cmap = anonymizer(d)
    inv_t = {v: k for k, v in tmap.items()}
    inv_c = {(t, v): c for (t, c), v in cmap.items()}

    def sub(m):
        t = inv_t.get(f"T{m.group(1)}")
        if t is None:
            return m.group(0)
        return f"{t}.{inv_c.get((t, 'c' + m.group(2)), 'c' + m.group(2))}" if m.group(2) else t
    return re.sub(r"\bT(\d+)(?:\.c(\d+))?\b", sub, text)


def flags_from_answer(d, rec, anonymize=False):
    """Turn the model's answer form into (relationship name, error type, fix) flags.
    A relationship is flagged if the model gave a known error type, or said valid=false (type then 'UNSPECIFIED').
    Ids the model skipped count as valid (and are counted in STATS['unanswered'])."""
    ans = (rec.get("answer") or {}).get("relationships") or []
    if rec.get("stop_reason") == "max_tokens":
        STATS["truncated"] += 1
    by_id = {}
    for x in ans:
        if isinstance(x, dict) and isinstance(x.get("id"), str):
            by_id.setdefault(x["id"].strip().upper(), x)
    flags = []
    for i, r in enumerate(d["relationships"], 1):
        x = by_id.get(f"R{i}")
        if x is None:
            STATS["unanswered"] += 1; continue
        et = x.get("error_type")
        if et not in CORE_TYPES:
            if et not in (None, "", "null"):
                STATS["bad_answers"] += 1
            et = "UNSPECIFIED" if x.get("valid") is False else None
        if et:
            fix = x.get("fix") or FIX.get(et, "check this relationship")
            flags.append((r["name"], et, _restore_names(fix, d) if anonymize else fix))
    return flags


def validate(d, anonymize=False):
    """Method 3 (plain LLM): diagram -> standard report. With CFG['consistency'] each relationship also gets
    'prior_driven' = True when the name-blind run gives a different verdict."""
    rep = standard_report(d, flags_from_answer(d, ask(d, anonymize), anonymize))
    if CFG["consistency"] and not anonymize:
        other = validate(d, anonymize=True)
        for x, y in zip(rep["relationships"], other["relationships"]):
            x["prior_driven"] = x["error_type"] != y["error_type"]
    return rep


def validate_nonames(d):
    """Method 3 with every table and column name hidden (the name-blind stress test, like gnn_nonames)."""
    return validate(d, anonymize=True)


VERIFY = {"proposed": 0, "kept": 0, "rejected": 0}


def validate_verified(d):
    """Rule-verified hybrid: the LLM proposes. A structural claim is kept only if Method 1 also flags that relationship
    (then Method 1's exact type and fix are used); otherwise it is dropped as a hallucination. Wrong-table claims
    (which rules cannot check) are kept as the LLM gave them."""
    from . import rules, output
    llm = validate(d)
    r1 = output.from_rules(d, rules.check(d))
    flags = []
    for x, y in zip(llm["relationships"], r1["relationships"]):
        if not x["error_type"]:
            continue
        VERIFY["proposed"] += 1
        if x["error_type"] == "FK_WRONG_TARGET":
            flags.append((x["name"], x["error_type"], x["fix"])); VERIFY["kept"] += 1
        elif y["error_type"]:
            flags.append((y["name"], y["error_type"], y["fix"])); VERIFY["kept"] += 1
        else:
            VERIFY["rejected"] += 1
    return standard_report(d, flags)
