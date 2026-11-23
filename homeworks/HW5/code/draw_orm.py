"""Draws the SoftMart ORM schema for HW5, one figure per design step (2-7).

Notation (same as the class slides / Halpin 2008, and our HW3 figures):
  - entity type      : solid rounded box, reference mode in parentheses, e.g. Item (.code)
  - value type       : dashed rounded box
  - fact type        : a row of role boxes, one per role
  - uniqueness       : purple bar over the role(s) it spans
  - external uniq.   : purple circled "u" joined to the roles it spans
  - mandatory role   : purple dot on the connector, at the object type end
  - value constraint : purple {...} next to the object type
  - equality         : purple circled "=" joined to the role pairs it compares
  - derived fact     : "*" after the reading (only drawn in Step 2)

Run:  python3 code/draw_orm.py   (writes PNGs into figures/)
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
SHAPE = "#1f3b73"     # object types and role boxes
CONS = "#8e24aa"      # constraints
DERIVED = "#9e9e9e"   # derived fact types (Step 2 only)
NOTE = "#444444"

# Every shape drawn is also recorded here, so build_pptx.js can redraw the
# same diagram with native PowerPoint shapes.
REC = []


class Box:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def top(self):
        return self.y + self.h / 2

    @property
    def bottom(self):
        return self.y - self.h / 2

    @property
    def left(self):
        return self.x - self.w / 2

    @property
    def right(self):
        return self.x + self.w / 2

    def edge_toward(self, px, py):
        """Point on this box's border on the straight line from its centre to (px, py)."""
        dx, dy = px - self.x, py - self.y
        if dx == 0 and dy == 0:
            return self.x, self.y
        tx = (self.w / 2) / abs(dx) if dx else float("inf")
        ty = (self.h / 2) / abs(dy) if dy else float("inf")
        t = min(tx, ty)
        return self.x + dx * t, self.y + dy * t


def new_canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(w / 2, h - 0.35, title, ha="center", va="center", fontsize=14, weight="bold")
    REC.clear()
    REC.append(dict(kind="canvas", w=w, h=h, title=title))
    return fig, ax


def object_type(ax, x, y, name, ref=None, value=False, w=None, h=0.85):
    if w is None:
        w = max(len(name), len(ref or "") + 2) * 0.13 + 0.5
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.18",
                                fc="white", ec=SHAPE, lw=1.8,
                                ls=(0, (4, 3)) if value else "-", zorder=3))
    REC.append(dict(kind="object", x=x, y=y, w=w, h=h, name=name, ref=ref, value=value))
    if ref:
        ax.text(x, y + 0.14, name, ha="center", va="center", fontsize=11, color=SHAPE, zorder=4)
        ax.text(x, y - 0.18, f"({ref})", ha="center", va="center", fontsize=10, color=SHAPE, zorder=4)
    else:
        ax.text(x, y, name, ha="center", va="center", fontsize=11, color=SHAPE, zorder=4)
    return Box(x, y, w, h)


def fact(ax, x_left, y, n, rw=0.55, rh=0.38, color=SHAPE):
    roles = []
    for i in range(n):
        x0 = x_left + i * rw
        ax.add_patch(Rectangle((x0, y - rh / 2), rw, rh, fc="white", ec=color, lw=1.4, zorder=3))
        REC.append(dict(kind="role", x=x0 + rw / 2, y=y, w=rw, h=rh, color=color))
        roles.append(Box(x0 + rw / 2, y, rw, rh))
    return roles


def uniqueness(ax, roles, idxs, side="top", gap=0.13):
    r0, r1 = roles[min(idxs)], roles[max(idxs)]
    yy = r0.top + gap if side == "top" else r0.bottom - gap
    ax.plot([r0.left + 0.05, r1.right - 0.05], [yy, yy], color=CONS, lw=2.4, solid_capstyle="butt", zorder=4)
    REC.append(dict(kind="line", x1=r0.left + 0.05, y1=yy, x2=r1.right - 0.05, y2=yy, color=CONS, lw=2.4))


def connect(ax, role, box, side, mandatory=False, color=SHAPE):
    ax_, ay_ = {"top": (role.x, role.top), "bottom": (role.x, role.bottom),
                "left": (role.left, role.y), "right": (role.right, role.y)}[side]
    ex, ey = box.edge_toward(ax_, ay_)
    ax.plot([ax_, ex], [ay_, ey], color=color, lw=1.3, zorder=2)
    REC.append(dict(kind="line", x1=ax_, y1=ay_, x2=ex, y2=ey, color=color, lw=1.3))
    if mandatory:
        d = ((ax_ - ex) ** 2 + (ay_ - ey) ** 2) ** 0.5
        k = 0.11 / d
        cx, cy = ex + (ax_ - ex) * k, ey + (ay_ - ey) * k
        ax.add_patch(Circle((cx, cy), 0.085, color=CONS, zorder=5))
        REC.append(dict(kind="dot", x=cx, y=cy, r=0.085))


def label(ax, x, y, text, fontsize=9.5, color="black", ha="center"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=fontsize, style="italic", color=color, zorder=4)
    REC.append(dict(kind="text", x=x, y=y, text=text, size=fontsize, color=color, ha=ha, italic=True))


def circle_constraint(ax, x, y, sym, targets):
    """Circled constraint symbol (u = external uniqueness, = equality) with dashed links."""
    for tx, ty in targets:
        ax.plot([x, tx], [y, ty], color=CONS, lw=1.2, ls=(0, (3, 2)), zorder=2)
        REC.append(dict(kind="line", x1=x, y1=y, x2=tx, y2=ty, color=CONS, lw=1.2, dash=True))
    ax.add_patch(Circle((x, y), 0.2, fc="white", ec=CONS, lw=1.6, zorder=5))
    REC.append(dict(kind="circle", x=x, y=y, r=0.2, sym=sym))
    ax.text(x, y - 0.01, sym, ha="center", va="center", fontsize=11, color=CONS, weight="bold", zorder=6)


def value_constraint(ax, x, y, text, ha="center"):
    ax.text(x, y, text, ha=ha, va="center", fontsize=9.5, color=CONS, zorder=4)
    REC.append(dict(kind="text", x=x, y=y, text=text, size=9.5, color=CONS, ha=ha, italic=False))


def note(ax, x, y, text, fontsize=9):
    ax.text(x, y, text, ha="left", va="top", fontsize=fontsize, color=NOTE, family="monospace",
            linespacing=1.45, zorder=4)
    REC.append(dict(kind="note", x=x, y=y, text=text, size=fontsize))


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    with open(os.path.join(OUT, name.replace(".png", ".json")), "w") as fh:
        json.dump(REC, fh)
    print("wrote", name)


# ---------------------------------------------------------------- SoftMart schema

def softmart(step):
    """Draws the schema as it stands after the given step (2..7)."""
    U = step >= 4      # uniqueness constraints
    M = step >= 5      # mandatory role constraints
    V = step >= 6      # value + set-comparison constraints

    titles = {
        2: "Step 2 - Draft fact types (derived ones marked * in grey)",
        3: "Step 3 - Derived fact types removed (see derivation rules)",
        4: "Step 4 - Uniqueness constraints added",
        5: "Step 5 - Mandatory role constraints added",
        6: "Step 6 - Value and equality constraints added",
        7: "Step 7 - Final ORM schema for SoftMart",
    }
    H = 15.0 if step == 7 else 13.8
    fig, ax = new_canvas(19, H, titles[step])
    oy = 1.2 if step == 7 else 0.0    # shift everything up to leave room for notes in Step 7

    # object types
    invoice = object_type(ax, 5.2, 6.0 + oy, "Invoice", ".nr", w=1.7)
    item = object_type(ax, 13.6, 6.0 + oy, "Item", ".code", w=1.5)
    customer = object_type(ax, 5.2, 10.2 + oy, "Customer", ".nr", w=1.8)
    date = object_type(ax, 1.2, 6.0 + oy, "Date", "dmy", w=1.4)
    qty = object_type(ax, 10.6, 9.8 + oy, "Quantity", ".nr", w=1.7)
    money = object_type(ax, 10.6, 2.3 + oy, "MoneyAmount", "AUD:", w=2.1)
    title = object_type(ax, 17.6, 8.2 + oy, "Title", value=True, w=1.3)
    cat = object_type(ax, 17.6, 3.8 + oy, "Category", ".code", w=1.7)
    cname = object_type(ax, 1.2, 11.9 + oy, "CustName", value=True, w=1.7)
    addr = object_type(ax, 5.2, 12.5 + oy, "Address", value=True, w=1.5)
    phone = object_type(ax, 9.0, 11.9 + oy, "PhoneNr", value=True, w=1.5)

    # --- Invoice facts
    f = fact(ax, 4.65, 8.2 + oy, 2)                       # Invoice was issued to Customer
    connect(ax, f[0], invoice, "bottom", mandatory=M)
    connect(ax, f[1], customer, "top")
    label(ax, f[0].left - 0.1, 8.2 + oy, "was issued to /\nreceived", ha="right")
    if U:
        uniqueness(ax, f, [0])

    f = fact(ax, 2.4, 6.75 + oy, 2)                       # Invoice was issued on Date
    connect(ax, f[1], invoice, "right", mandatory=M)
    connect(ax, f[0], date, "left")
    label(ax, 2.95, 7.25 + oy if not U else 7.4 + oy, "Invoice was issued on Date")
    if U:
        uniqueness(ax, f, [1])

    f = fact(ax, 2.4, 5.25 + oy, 2)                       # Invoice was paid on Date
    connect(ax, f[1], invoice, "right")
    connect(ax, f[0], date, "left")
    label(ax, 2.95, 4.75 + oy if not U else 4.6 + oy, "Invoice was paid on Date")
    if U:
        uniqueness(ax, f, [1], side="bottom")

    # --- Invoice line facts (ternaries)
    line = fact(ax, 7.5, 7.3 + oy, 3)                      # Invoice includes Item in Quantity
    connect(ax, line[0], invoice, "left", mandatory=M)
    connect(ax, line[1], item, "bottom")
    connect(ax, line[2], qty, "top")
    label(ax, 9.25, 7.4 + oy, "Invoice includes Item in Quantity", ha="left")
    price = fact(ax, 7.5, 4.7 + oy, 3)                     # Invoice charges Item at MoneyAmount
    connect(ax, price[0], invoice, "left")   # mandatory here is implied by the line fact + equality
    connect(ax, price[1], item, "top")
    connect(ax, price[2], money, "bottom")
    label(ax, 7.9, 4.05 + oy, "Invoice charges Item at unit price MoneyAmount", ha="right")
    if U:
        uniqueness(ax, line, [0, 1])
        uniqueness(ax, price, [0, 1], side="bottom")
    if V:
        # pair equality: (Invoice, Item) pairs in both ternaries are the same
        circle_constraint(ax, 6.7, 6.0 + oy, "=",
                          [((line[0].left + line[1].right) / 2, line[0].bottom),
                           ((price[0].left + price[1].right) / 2, price[0].top)])

    # --- Item facts
    f = fact(ax, 12.3, 9.8 + oy, 2)                        # Item has stock Quantity
    connect(ax, f[0], qty, "left")
    connect(ax, f[1], item, "bottom", mandatory=M)
    label(ax, 12.85, 10.3 + oy if not U else 10.45 + oy, "... is in stock for Item")
    if U:
        uniqueness(ax, f, [1])

    f = fact(ax, 12.3, 2.3 + oy, 2)                        # Item has list price MoneyAmount
    connect(ax, f[0], money, "left")
    connect(ax, f[1], item, "top", mandatory=M)
    label(ax, 12.85, 1.8 + oy if not U else 1.65 + oy, "... is list price of Item")
    if U:
        uniqueness(ax, f, [1], side="bottom")

    f = fact(ax, 15.3, 8.2 + oy, 2)                        # Item has Title (1:1)
    connect(ax, f[0], item, "bottom", mandatory=M)
    connect(ax, f[1], title, "right")
    label(ax, 15.85, 8.7 + oy if not U else 8.95 + oy, "has / is of")
    if U:
        uniqueness(ax, f, [0])
        uniqueness(ax, f, [1], gap=0.26)

    f = fact(ax, 15.3, 3.8 + oy, 2)                        # Item is in Category
    connect(ax, f[0], item, "top", mandatory=M)
    connect(ax, f[1], cat, "right")
    label(ax, 15.85, 3.3 + oy if not U else 3.15 + oy, "is in / contains")
    if U:
        uniqueness(ax, f, [0], side="bottom")
    if V:
        value_constraint(ax, cat.x, cat.bottom - 0.3, "{'SS', 'DB', 'WP'}")
        value_constraint(ax, qty.right + 0.1, qty.y + 0.45, "{0 ..}", ha="left")
        value_constraint(ax, money.right + 0.1, money.y - 0.45, "{0 ..}", ha="left")

    # --- Customer facts
    fn = fact(ax, 2.2, 10.2 + oy, 2)                       # Customer has CustName
    connect(ax, fn[1], customer, "right", mandatory=M)
    connect(ax, fn[0], cname, "top")
    label(ax, 2.75, 9.7 + oy if not U else 9.55 + oy, "has / is of")
    fa = fact(ax, 4.65, 11.35 + oy, 2)                     # Customer has Address
    connect(ax, fa[0], customer, "bottom", mandatory=M)
    connect(ax, fa[1], addr, "top")
    label(ax, fa[1].right + 0.1, 11.35 + oy, "has / is of", ha="left")
    fp = fact(ax, 7.0, 10.2 + oy, 2)                       # Customer has PhoneNr
    connect(ax, fp[0], customer, "left")
    connect(ax, fp[1], phone, "top")
    label(ax, 7.55, 9.7 + oy if not U else 9.55 + oy, "has / is of")
    if U:
        uniqueness(ax, fn, [1], side="bottom")
        uniqueness(ax, fa, [0])
        uniqueness(ax, fp, [0], side="bottom")
        # external uniqueness: each (CustName, Address) pair belongs to at most one Customer
        circle_constraint(ax, 2.75, 11.35 + oy, "u",
                          [(fn[0].x, fn[0].top), (fa[1].x, fa[1].top)])

    # --- Derived fact types (drawn only in Step 2)
    if step == 2:
        sub = fact(ax, 7.5, 3.1 + oy, 3, color=DERIVED)    # Invoice, Item, MoneyAmount (subtotal)
        connect(ax, sub[0], invoice, "left", color=DERIVED)
        connect(ax, sub[1], item, "right", color=DERIVED)
        connect(ax, sub[2], money, "bottom", color=DERIVED)
        label(ax, 7.4, 3.1 + oy, "subtotal: Invoice line for Item\nhas subtotal MoneyAmount *",
              color=DERIVED, ha="right")
        tot = fact(ax, 4.65, 2.3 + oy, 2, color=DERIVED)   # Invoice has amount due MoneyAmount
        connect(ax, tot[0], invoice, "top", color=DERIVED)
        connect(ax, tot[1], money, "right", color=DERIVED)
        label(ax, 5.2, 1.8 + oy, "Invoice has amount due MoneyAmount *", color=DERIVED)

    if step == 7:
        note(ax, 0.3, 1.9,
             "C1 (cardinality)      #Category = 3: exactly three categories exist (SS, DB, WP).\n"
             "C2 (value comparison) For each Invoice: if it was paid on Date d2 and issued on Date d1, then d2 >= d1.\n"
             "C3 (dynamic)          An Invoice can go from unpaid to paid, but never back; its payment Date is never changed.\n"
             "C4 (value)            On an invoice line, the Quantity ordered is at least 1 (\"one or more units\").\n"
             "Derived (not drawn):  subtotal = Quantity * unit price;   amount due = sum of the subtotals of the Invoice.",
             fontsize=9.3)

    save(fig, f"step{step}_orm.png")


if __name__ == "__main__":
    for s in range(2, 8):
        softmart(s)
