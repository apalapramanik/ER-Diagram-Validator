"""Train Method 2 on data/dataset/train. Usage: ./.venv/bin/python code/train_gnn.py [--epochs 60 --hidden 64 --seed 0]
Validation = 15% of the TRAIN databases (chosen by database); the test split is never touched here."""
import argparse, json, os, random, collections
import numpy as np, torch, torch.nn as nn
from erval import model as M, gnn
from erval.mutate import CORE_TYPES

ap = argparse.ArgumentParser()
ap.add_argument("--epochs", type=int, default=60)
ap.add_argument("--hidden", type=int, default=64)
ap.add_argument("--layers", type=int, default=2)
ap.add_argument("--lr", type=float, default=0.005)
ap.add_argument("--mask-prob", type=float, default=0.5, help="chance a training diagram has names hidden")
ap.add_argument("--consistency", type=float, default=0.0, help="weight of the matched-pair consistency loss (0 = off, the default: it hurt in our ablation)")
ap.add_argument("--bases-per-batch", type=int, default=6)
ap.add_argument("--no-data", action="store_true", help="ablation: hide sample rows (no data evidence)")
ap.add_argument("--no-alt", dest="alt", action="store_false", help="turn OFF the 'another table fits better' evidence (on by default)")
ap.add_argument("--no-calibrate", dest="calibrate", action="store_false", help="turn OFF the flagging threshold chosen on validation databases (on by default)")
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--out", default="models/gnn.pt")
a = ap.parse_args()
random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
torch.set_num_threads(1)                      # one thread: float sums happen in a fixed order, so the same seed gives the same model

man = [json.loads(l) for l in open("data/dataset/manifest.jsonl")]
train = [m for m in man if m["split"] == "train"]
groups = collections.defaultdict(list)                     # base database -> its diagrams (clean twin + corrupted)
for m in train:
    groups[(m["source"], m["base"])].append(m)
keys = sorted(groups); random.Random(a.seed).shuffle(keys)
nval = max(1, int(0.15 * len(keys)))
val_keys, tr_keys = keys[:nval], keys[nval:]

def prep(m):
    d = M.load(f"data/dataset/train/{m['id']}.json")
    gs = [gnn.build_graph(d, False, not a.no_data, a.alt), gnn.build_graph(d, True, not a.no_data, a.alt)]
    for g in gs:
        g["y"] = np.array([1 + CORE_TYPES.index(m["rel_labels"][r["name"]]) if r["name"] in m["rel_labels"] else 0
                           for r in g["rels"]])
    return {"m": m, "g": gs}

P = {k: [prep(m) for m in groups[k]] for k in keys}
in_dim, ef_dim = P[keys[0]][0]["g"][0]["x"].shape[1], len(P[keys[0]][0]["g"][0]["rels"][0]["ef"])
ytr = np.concatenate([g["y"] for k in tr_keys for p in P[k] for g in p["g"][:1]])
cnt = np.bincount(ytr, minlength=len(gnn.CLASSES)).astype(float) + 1
w = torch.tensor((len(ytr) / (len(cnt) * cnt)) ** 0.5, dtype=torch.float32)
print("train relationships by class:", {c: int(n) - 1 for c, n in zip(gnn.CLASSES, cnt)})
cfg = dict(in_dim=in_dim, ef_dim=ef_dim, hid=a.hidden, layers=a.layers)
net = gnn.RelGNN(**cfg)
opt = torch.optim.Adam(net.parameters(), lr=a.lr)
ce = nn.CrossEntropyLoss(weight=w)

def run(keys_, train_mode):
    """One pass over the given databases; returns mean loss and relationship accuracy-ish stats."""
    tot, n, ok, err_ok, err_n = 0.0, 0, 0, 0, 0
    order = list(keys_)
    if train_mode:
        random.shuffle(order)
    for i in range(0, len(order), a.bases_per_batch):
        items = [p for k in order[i:i + a.bases_per_batch] for p in P[k]]
        sel = [random.random() < a.mask_prob if train_mode else False for _ in items]
        graphs = [p["g"][int(s)] for p, s in zip(items, sel)]
        b = gnn.batch(graphs)
        y = torch.tensor(np.concatenate([g["y"] for g in graphs]))
        net.train(train_mode)
        with torch.set_grad_enabled(train_mode):
            logit = net(b)
            loss = ce(logit, y)
            if train_mode and a.consistency > 0:
                prob = torch.softmax(logit, 1)
                off, pos, clean_pos = 0, {}, {}
                # matched pairs: unchanged (label 0) relationships of corrupted diagrams vs the clean twin
                for p, g in zip(items, graphs):
                    for j, r in enumerate(g["rels"]):
                        pos[(p["m"]["base"], p["m"]["source"], p["m"]["severity"] == 0, r["name"])] = off + j
                    off += len(g["rels"])
                pa, pb = [], []
                for (bs, src, is_clean, nm), j in pos.items():
                    if not is_clean and (bs, src, True, nm) in pos and y[j] == 0:
                        pa.append(j); pb.append(pos[(bs, src, True, nm)])
                if pa:
                    loss = loss + a.consistency * ((prob[pa] - prob[pb].detach()) ** 2).sum(1).mean()
            if train_mode:
                opt.zero_grad(); loss.backward(); opt.step()
        pred = logit.argmax(1)
        tot += loss.item() * len(y); n += len(y); ok += (pred == y).sum().item()
        m_ = y > 0; err_n += m_.sum().item(); err_ok += ((pred == y) & m_).sum().item()
    return tot / n, ok / n, err_ok / max(1, err_n)

best, best_state, history = -1, None, []
for ep in range(1, a.epochs + 1):
    run(tr_keys, True)                       # one training pass (dropout and name masking on)
    tl, ta, te = run(tr_keys, False)         # train metrics measured in evaluation mode, so they compare fairly with validation
    vl, va, ve = run(val_keys, False)
    history.append(dict(epoch=ep, train_loss=tl, train_acc=ta, train_err_acc=te, val_loss=vl, val_acc=va, val_err_acc=ve))
    if ve > best:
        best, best_state = ve, {k: v.clone() for k, v in net.state_dict().items()}
    if ep % 5 == 0 or ep == 1:
        print(f"epoch {ep:3d} train loss {tl:.3f} | val loss {vl:.3f} acc {va:.3f} error-type acc {ve:.3f}")
net.load_state_dict(best_state)
opts = {"use_data": not a.no_data, "alt": a.alt, "tau": None}
if a.calibrate:   # pick the flag threshold that maximizes detection F1 on the validation databases (never the test split)
    net.eval(); sc, yy = [], []
    for k in val_keys:
        for p_ in P[k]:
            g_ = p_["g"][0]
            with torch.no_grad():
                sc += (1 - torch.softmax(net(gnn.batch([g_])), 1)[:, 0]).tolist()
            yy += list(g_["y"])
    sc, yy = np.array(sc), np.array(yy)
    def f1(t):
        fl = sc > t; tp = (fl & (yy > 0)).sum(); fp = (fl & (yy == 0)).sum(); fn = (~fl & (yy > 0)).sum()
        return 2 * tp / max(1, 2 * tp + fp + fn)
    grid = np.arange(0.2, 0.96, 0.05)
    opts["tau"] = float(max(grid, key=lambda t: (round(f1(t), 6), t)))
    print(f"calibrated threshold tau = {opts['tau']:.2f} (validation detection F1 {f1(opts['tau']):.3f})")
os.makedirs(os.path.dirname(a.out), exist_ok=True)
json.dump(history, open(a.out.replace(".pt", "_history.json"), "w"))
gnn.save(net, a.out, cfg, opts)
json.dump(vars(a), open(a.out.replace(".pt", "_config.json"), "w"), indent=1)
print(f"saved {a.out} (best validation error-type accuracy {best:.3f})")
