# models/: trained Method 2 (GNN) models
Each model is three files: `<variant>_s<seed>.pt` (weights, settings, flag threshold), `..._config.json` (training arguments),
`..._history.json` (per-epoch training and validation loss and accuracy, used for the training-curve figure).

| Variant | What differs | Role |
|---|---|---|
| `default` | extra "another table fits better" evidence ON, flag threshold chosen on validation data ON, names hidden in 50% of training diagrams, no consistency loss | **the final Method 2** |
| `no_mask` | default, but names are never hidden in training | ablation A |
| `with_pairs` | default, plus the matched-pair consistency loss | ablation B |
| `plain` | neither extra evidence nor threshold | improvement experiment |
| `cal` | only the threshold | improvement experiment |
| `alt` | only the extra evidence | improvement experiment |

Seeds 0 to 4 for every variant (30 models). `gnn.pt` (+ `gnn_config.json`, `gnn_history.json`) is a copy of `default_s0`, the model
`code/evaluate.py` uses by default. Training is repeatable: the same seed gives the same model.

Load one in Python (from the project root, with `code/` on the path):
```
import sys; sys.path.insert(0, "code")
from erval import gnn, model
net = gnn.load("models/default_s0.pt")
report = gnn.predict_report(net, model.load("data/toy/shop.json"))
```
