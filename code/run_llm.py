"""Method 3 experiments (LLM prompting). Default: open models on NRP (free for research; key in NRP_API_KEY from
https://nrp.ai/llmtoken). Every answer is cached in results/llm_cache.jsonl.
  --estimate        count requests and approximate tokens for the whole plan, WITHOUT calling the API (run this first)
  --stage select    pick the prompt on TRAIN diagrams only (never test): styles zero / few / cot and verbosity terse /
                    medium / detailed, 3 runs each, on a fixed subset of --select-n train diagrams
  --stage test      the chosen prompt on the whole test split: plain LLM (with the name-blind consistency check),
                    LLM with names hidden, and the rule-verified hybrid
  --stage strong    the same three on a fixed test subset with the stronger model, plus rules and GNN on that subset
Writes results/llm_*_test.json (via code/evaluate.py) and results/llm_summary.json."""
import argparse, json, os, subprocess, sys
sys.path.insert(0, "code")
from erval import model as M, llm_method as L

PY = sys.executable
ap = argparse.ArgumentParser()
ap.add_argument("--stage", choices=["select", "test", "strong", "all"], default="all")
ap.add_argument("--estimate", action="store_true")
ap.add_argument("--backend", default="nrp", choices=["nrp", "anthropic", "claude-cli", "codex-cli"])
ap.add_argument("--model", default=None, help="main model (full test split); default depends on --backend")
ap.add_argument("--strong-model", default=None, help="larger model, on a test subset; default depends on --backend")
ap.add_argument("--strong-workers", type=int, default=2, help="NRP allows only 2 parallel requests for glm-5 / kimi")
ap.add_argument("--select-n", type=int, default=60, help="train diagrams used to pick the prompt")
ap.add_argument("--strong-n", type=int, default=100, help="test diagrams for the stronger model")
ap.add_argument("--runs", type=int, default=3, help="repeats per prompt in the selection stage")
ap.add_argument("--workers", type=int, default=8)
a = ap.parse_args()
DEFAULT_MODELS = {"nrp": ("qwen3", "glm-5"), "anthropic": ("claude-haiku-5-5", "claude-sonnet-5-5"),
                  "claude-cli": ("haiku", "sonnet"), "codex-cli": ("default", "default")}
a.model = a.model or DEFAULT_MODELS[a.backend][0]
a.strong_model = a.strong_model or DEFAULT_MODELS[a.backend][1]
if a.backend != "nrp":
    a.strong_workers = max(a.strong_workers, 4)
L.configure(backend=a.backend, model=a.model)

PROMPTS = [("zero", "medium"), ("few", "medium"), ("cot", "medium"), ("zero", "terse"), ("zero", "detailed")]
SUMMARY = "results/llm_summary.json"


def ev(methods, tag, split="test", style="zero", verb="medium", model=None, run=0, sample=0, extra=()):
    """Run code/evaluate.py once with the given LLM settings (stops on any error)."""
    workers = a.strong_workers if model == a.strong_model else a.workers
    cmd = [PY, "code/evaluate.py", "--methods", *methods, "--split", split, "--tag", tag, "--llm-backend", a.backend,
           "--llm-model", model or a.model, "--llm-style", style, "--llm-verbosity", verb, "--llm-run", str(run),
           "--llm-workers", str(workers), *extra]
    if sample:
        cmd += ["--sample", str(sample)]
    subprocess.run(cmd, check=True)


def J(p):
    """Read one result file."""
    return json.load(open(p))


def mean_sd(R, f):
    """Mean and standard deviation of one score over several result files."""
    import statistics
    v = [f(r) for r in R]
    return [round(statistics.fmean(v), 4), round(statistics.pstdev(v), 4)]


def chosen():
    """The prompt picked in the selection stage (best mean detection F1 on train), or the default if not run yet."""
    s = J(SUMMARY) if os.path.exists(SUMMARY) else {}
    return tuple(s.get("chosen_prompt", ("zero", "medium")))


def diagrams(split, sample=0):
    """The diagrams evaluate.py would score for this split and subset (same subset rule)."""
    import random
    man = [json.loads(l) for l in open("data/dataset/manifest.jsonl") if json.loads(l)["split"] == split]
    if sample and sample < len(man):
        keep = set(random.Random(0).sample(range(len(man)), sample)); man = [m for i, m in enumerate(man) if i in keep]
    return [M.load(f"data/dataset/{split}/{m['id']}.json") for m in man]


def estimate():
    """Print how many requests the plan makes and roughly how many tokens (4 characters ~ 1 token), no API calls."""
    total_in = total_out = calls = 0

    def add(label, ds, style, verb, runs, anon):
        nonlocal total_in, total_out, calls
        L.configure(style=style, verbosity=verb)
        tin = tout = 0
        for d in ds:
            for an in anon:
                q = L.build_request(d, an)
                tin += (len(q["system"]) + len(q["user"]) + len(json.dumps(q["tool"]))) / 4
                tout += (60 if style != "cot" else 170) * len(d["relationships"]) + 40
        n = len(ds) * len(anon) * runs
        total_in += tin * runs; total_out += tout * runs; calls += n
        print(f"{label:46s} requests {n:5d}   input ~{tin * runs / 1e6:.2f} M tokens   output ~{tout * runs / 1e6:.2f} M tokens")
    tr = diagrams("train", a.select_n)
    for st, vb in PROMPTS:
        add(f"select: {st}/{vb} on {len(tr)} train x {a.runs} runs ({a.model})", tr, st, vb, a.runs, (False,))
    te = diagrams("test"); st, vb = chosen()
    add(f"test: {st}/{vb}, names visible + hidden ({a.model})", te, st, vb, 1, (False, True))
    ts = diagrams("test", a.strong_n)
    add(f"strong: {st}/{vb}, visible + hidden ({a.strong_model})", ts, st, vb, 1, (False, True))
    print(f"TOTAL requests {calls}, input ~{total_in / 1e6:.2f} M tokens, output ~{total_out / 1e6:.2f} M tokens")
    if a.backend == "nrp":
        print(f"NRP: no per-token billing; output is limited to 48,000 tokens per minute per model, so at least "
              f"~{total_out / 48000:.0f} minutes in total (more if the models are busy).")
    else:
        print("Anthropic: multiply by each model's price per million tokens.")


if a.estimate:
    estimate(); sys.exit()
summary = J(SUMMARY) if os.path.exists(SUMMARY) else {}

if a.stage in ("select", "all"):
    rows = {}
    for st, vb in PROMPTS:
        for r in range(a.runs):
            ev(["llm"], f"_sel_{st}_{vb}_r{r}", split="train", style=st, verb=vb, run=r, sample=a.select_n)
        R = [J(f"results/llm_sel_{st}_{vb}_r{r}_train.json") for r in range(a.runs)]
        rows[f"{st}/{vb}"] = {"diagram_acc": mean_sd(R, lambda x: x["diagram_yes_no_accuracy"]),
                              "detection_f1": mean_sd(R, lambda x: x["detection"]["f1"]),
                              "macro_f1": mean_sd(R, lambda x: x["macro_f1"]),
                              "wrong_table_f1": mean_sd(R, lambda x: x["per_type"]["FK_WRONG_TARGET"]["f1"])}
    best = max(rows, key=lambda k: (rows[k]["detection_f1"][0], rows[k]["diagram_acc"][0]))
    summary.update(selection_train=rows, chosen_prompt=best.split("/"), select_n=a.select_n, runs=a.runs, model=a.model)
    json.dump(summary, open(SUMMARY, "w"), indent=1)
    print("chosen prompt (on train only):", best)

if a.stage in ("test", "all"):
    st, vb = chosen()
    ev(["llm"], "", style=st, verb=vb, extra=["--llm-consistency"])
    ev(["llm_nonames", "llm_verified"], "", style=st, verb=vb)
    summary["test"] = {m: J(f"results/{m}_test.json") for m in ("llm", "llm_nonames", "llm_verified")}
    json.dump(summary, open(SUMMARY, "w"), indent=1)

if a.stage in ("strong", "all"):
    st, vb = chosen(); tag = f"_strong_n{a.strong_n}"
    ev(["llm"], tag, style=st, verb=vb, model=a.strong_model, sample=a.strong_n, extra=["--llm-consistency"])
    ev(["llm_nonames", "llm_verified"], tag, style=st, verb=vb, model=a.strong_model, sample=a.strong_n)
    ev(["llm"], f"_cheap_n{a.strong_n}", style=st, verb=vb, sample=a.strong_n, extra=["--llm-offline"])   # same subset, cheap model, from cache
    subprocess.run([PY, "code/evaluate.py", "--methods", "rules", "--sample", str(a.strong_n), "--tag", f"_n{a.strong_n}"], check=True)
    keys = [f"llm{tag}", f"llm_nonames{tag}", f"llm_verified{tag}", f"llm_cheap_n{a.strong_n}", f"rules_n{a.strong_n}"]
    try:
        import importlib.util
        if importlib.util.find_spec("torch") is None:      # the GNN needs torch; without it only the rules are rescored on the subset
            raise ImportError("torch")
        for s in range(5):              # the 5 default GNN models from run_ablations.py, on the same subset
            subprocess.run([PY, "code/evaluate.py", "--methods", "gnn", "--gnn", f"models/default_s{s}.pt", "--sample",
                            str(a.strong_n), "--tag", f"_n{a.strong_n}_s{s}"], check=True)
            keys.append(f"gnn_n{a.strong_n}_s{s}")
    except ImportError:
        print("torch not installed: GNN not rescored on the subset (set up .venv as in README.md and rerun --stage strong)")
    summary["strong_n"] = a.strong_n
    summary["strong"] = {k: J(f"results/{k}_test.json") for k in keys}
    json.dump(summary, open(SUMMARY, "w"), indent=1)
