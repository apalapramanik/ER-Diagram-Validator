"""Draws the ORM diagrams for HW3 (Q1, Q2, Q5, Q8) in ORM 2 notation.

Notation used (same as NORMA / Halpin's book):
  - entity type      : solid rounded box, reference mode in parentheses, e.g. Employee (.name)
  - value type       : dashed rounded box
  - fact type        : a row of role boxes, one per role
  - uniqueness       : purple bar over the role(s) it spans
  - mandatory role   : purple dot on the connector, at the object type end
  - value constraint : purple {...} next to the object type
  - subtype          : thick purple arrow from subtype to supertype
  - derived (*) / semiderived (+) fact type : marker after the reading

Run:  python3 code/draw_orm.py   (writes PNGs into figures/)
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrowPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
SHAPE = "#1f3b73"     # object types and role boxes
CONS = "#8e24aa"      # constraints (uniqueness, mandatory, value, subtype)
NOTE = "#444444"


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


def new_canvas(w, h, title=None):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    if title:
        ax.text(w / 2, h - 0.35, title, ha="center", va="center", fontsize=13, weight="bold")
    return fig, ax


def object_type(ax, x, y, name, ref=None, value=False, w=None, h=0.85):
    if w is None:
        w = max(len(name), len(ref or "") + 2) * 0.13 + 0.5
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.18",
                                fc="white", ec=SHAPE, lw=1.8,
                                ls=(0, (4, 3)) if value else "-", zorder=3))
    if ref:
        ax.text(x, y + 0.14, name, ha="center", va="center", fontsize=11, color=SHAPE, zorder=4)
        ax.text(x, y - 0.18, f"({ref})", ha="center", va="center", fontsize=10, color=SHAPE, zorder=4)
    else:
        ax.text(x, y, name, ha="center", va="center", fontsize=11, color=SHAPE, zorder=4)
    return Box(x, y, w, h)


def fact(ax, x_left, y, n, rw=0.55, rh=0.38):
    """Draws n contiguous role boxes starting at x_left, centred vertically on y."""
    roles = []
    for i in range(n):
        x0 = x_left + i * rw
        ax.add_patch(Rectangle((x0, y - rh / 2), rw, rh, fc="white", ec=SHAPE, lw=1.4, zorder=3))
        roles.append(Box(x0 + rw / 2, y, rw, rh))
    return roles


def uniqueness(ax, roles, idxs, side="top", gap=0.14):
    r0, r1 = roles[min(idxs)], roles[max(idxs)]
    yy = r0.top + gap if side == "top" else r0.bottom - gap
    ax.plot([r0.left + 0.05, r1.right - 0.05], [yy, yy], color=CONS, lw=2.4, solid_capstyle="butt", zorder=4)


def connect(ax, role, box, side, mandatory=False):
    """Role connector from one side of a role box to the border of an object type."""
    ax_, ay_ = {"top": (role.x, role.top), "bottom": (role.x, role.bottom),
                "left": (role.left, role.y), "right": (role.right, role.y)}[side]
    ex, ey = box.edge_toward(ax_, ay_)
    ax.plot([ax_, ex], [ay_, ey], color=SHAPE, lw=1.3, zorder=2)
    if mandatory:
        # dot sits on the connector just outside the object type
        d = ((ax_ - ex) ** 2 + (ay_ - ey) ** 2) ** 0.5
        k = 0.11 / d
        ax.add_patch(Circle((ex + (ax_ - ex) * k, ey + (ay_ - ey) * k), 0.085, color=CONS, zorder=5))


def reading(ax, roles, text, dy=-0.42, fontsize=10, **kw):
    x = (roles[0].left + roles[-1].right) / 2
    ax.text(x, roles[0].y + dy, text, ha="center", va="center", fontsize=fontsize,
            style="italic", color="black", zorder=4, **kw)


def value_constraint(ax, x, y, text, **kw):
    ax.text(x, y, text, ha="center", va="center", fontsize=9.5, color=CONS, zorder=4, **kw)


def subtype_arrow(ax, sub, sup):
    sx, sy = sub.edge_toward(sup.x, sup.y)
    ex, ey = sup.edge_toward(sub.x, sub.y)
    ax.add_patch(FancyArrowPatch((sx, sy), (ex, ey), arrowstyle="-|>,head_length=8,head_width=5",
                                 color=CONS, lw=2.6, zorder=2))


def population(ax, roles, rows, top_gap=0.08, rh=0.32, fontsize=9, above=False):
    """Sample population table, one column per role, drawn under (or above) the role boxes.
    Returns the y of the table's bottom edge."""
    y = roles[0].top + top_gap + len(rows) * rh if above else roles[0].bottom - top_gap
    for row in rows:
        for r, val in zip(roles, row):
            ax.add_patch(Rectangle((r.left, y - rh), r.w, rh, fc="#f5f7fb", ec="#9aa7c0", lw=0.8, zorder=3))
            ax.text(r.x, y - rh / 2, val, ha="center", va="center", fontsize=fontsize, zorder=4)
        y -= rh
    return y


def note(ax, x, y, text, fontsize=9, ha="left"):
    ax.text(x, y, text, ha=ha, va="top", fontsize=fontsize, color=NOTE, family="monospace",
            linespacing=1.45, zorder=4)


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------- Task 1

EMPLOYEES = [
    ("John Smith", "Sales"), ("Jane Doe", "Human Resources"), ("Alice Johnson", "IT"),
    ("Robert Brown", "Finance"), ("Emily Davis", "Marketing"), ("Michael Wilson", "Sales"),
    ("Sarah Lee", "IT"), ("David Clark", "Finance"), ("Laura Martinez", "Marketing"),
    ("James Miller", "Human Resources"),
]


def task1_model(ax, y, populate):
    emp = object_type(ax, 1.4, y, "Employee", ".name", w=1.9)
    dept = object_type(ax, 8.6, y, "Department", ".name", w=1.9)
    rw = 1.75 if populate else 0.6
    roles = fact(ax, 5.0 - rw, y, 2, rw=rw)
    uniqueness(ax, roles, [0])
    connect(ax, roles[0], emp, "left", mandatory=True)
    connect(ax, roles[1], dept, "right")
    ax.text(5.0, y + 0.62, "works in  /  employs", ha="center", va="center", fontsize=10.5, style="italic")
    if populate:
        population(ax, roles, EMPLOYEES)
    return roles


def q1():
    fig, ax = new_canvas(10, 4.0, "Q1 - ORM schema: Employee works in Department")
    task1_model(ax, 2.6, populate=False)
    note(ax, 0.3, 1.6,
         "Each Employee works in exactly one Department      (uniqueness bar + mandatory dot)\n"
         "It is possible that a Department employs more than one Employee   (no bar on that role)\n"
         "It is possible that a Department employs no Employee              (no dot on that role)\n"
         "Employee is identified by .name, Department is identified by .name (reference modes)")
    save(fig, "q1_orm_model.png")


def q2():
    fig, ax = new_canvas(10, 6.0, "Q2 - ORM schema populated with the example facts")
    task1_model(ax, 4.6, populate=True)
    save(fig, "q2_orm_populated.png")


# ---------------------------------------------------------------- Task 2

def q5():
    fig, ax = new_canvas(15, 10.0, "Q5 - ORM schema: trips of EU residents, 2020 as % of 2019")

    region = object_type(ax, 3.2, 5.6, "Region", ".name", w=1.7)
    country = object_type(ax, 3.2, 8.2, "Country", w=1.7)
    kind = object_type(ax, 3.2, 2.0, "RegionKind", ".code", w=1.9)
    dest = object_type(ax, 11.0, 8.2, "DestinationType", ".name", w=2.6)
    year = object_type(ax, 6.4, 2.0, "Year", "CE", w=1.5)
    pct = object_type(ax, 10.2, 2.0, "Percentage", "%:", w=1.9)

    # subtype: every Country is a Region
    subtype_arrow(ax, country, region)
    ax.text(0.2, 6.95, "Each Country is a Region\nthat is of RegionKind 'Country'",
            fontsize=8.5, color=CONS, style="italic", va="center")

    # unary: Country is an EU member state
    u = fact(ax, 4.6, 8.2, 1, rw=0.45)
    connect(ax, u[0], country, "left")
    ax.text(u[0].right + 0.15, 8.2, "is an EU member state", fontsize=10, style="italic", va="center")

    # Region is of RegionKind (drawn vertically, uniqueness on the Region role)
    rk = [Box(3.2, 4.0, 0.38, 0.55), Box(3.2, 3.45, 0.38, 0.55)]
    for r in rk:
        ax.add_patch(Rectangle((r.left, r.bottom), r.w, r.h, fc="white", ec=SHAPE, lw=1.4, zorder=3))
    ax.plot([rk[0].left - 0.14] * 2, [rk[0].bottom + 0.05, rk[0].top - 0.05], color=CONS, lw=2.4, zorder=4)
    connect(ax, rk[0], region, "top", mandatory=True)
    connect(ax, rk[1], kind, "bottom")
    ax.text(3.55, 3.72, "is of", fontsize=10, style="italic", va="center")
    value_constraint(ax, 3.2, 1.25, "{'Aggregate', 'Country'}")

    # main quaternary fact type: r1 Region, r2 DestinationType, r3 Year, r4 Percentage
    roles = fact(ax, 6.2, 5.6, 4, rw=0.6)
    uniqueness(ax, roles, [0, 1, 2])
    connect(ax, roles[0], region, "left", mandatory=True)
    connect(ax, roles[1], dest, "top")
    connect(ax, roles[2], year, "bottom")
    connect(ax, roles[3], pct, "bottom")
    for i, r in enumerate(roles):
        ax.text(r.x, r.y, f"r{i+1}", ha="center", va="center", fontsize=7, color="#999", zorder=4)

    value_constraint(ax, 11.0, 9.0, "{'Total', 'Domestic', 'Outbound'}")
    value_constraint(ax, 6.4, 1.25, "{2020}")
    value_constraint(ax, 10.2, 1.25, "{0 ..}")

    ax.text(9.6, 5.75,
            "Reading (r1..r4):\n"
            "Residents of Region made trips of DestinationType\n"
            "in Year at Percentage of their 2019 level.",
            fontsize=9.5, style="italic", va="top")
    note(ax, 9.6, 4.6,
         "UC over r1,r2,r3: one Percentage per\n"
         "  (Region, DestinationType, Year).\n"
         "Dot on r1: every Region has an index.\n"
         "Percentage has no upper bound\n"
         "  (Luxembourg Domestic = 394).", fontsize=8.6)
    save(fig, "q5_orm_model.png")


# ---------------------------------------------------------------- Task 3

SHARES = [  # (Region, Year, DestinationType, Duration, Percentage)
    ("EU", "2019", "Domestic", "Short", "49"), ("EU", "2019", "Domestic", "Long", "24"),
    ("EU", "2019", "Outbound", "Short", "8"), ("EU", "2019", "Outbound", "Long", "19"),
    ("EU", "2020", "Domestic", "Short", "54"), ("EU", "2020", "Domestic", "Long", "31"),
    ("EU", "2020", "Outbound", "Short", "5"), ("EU", "2020", "Outbound", "Long", "10"),
]
SUBTOTALS = [
    ("EU", "2019", "Domestic", "73"), ("EU", "2019", "Outbound", "27"),
    ("EU", "2020", "Domestic", "85"), ("EU", "2020", "Outbound", "15"),
]


def q8():
    fig, ax = new_canvas(18, 14.6, "Q8 - ORM schema: share of trips by destination and duration (both pie charts)")

    ey = 7.2
    region = object_type(ax, 1.6, ey, "Region", ".name", w=1.7)
    year = object_type(ax, 4.4, ey, "Year", "CE", w=1.5)
    dest = object_type(ax, 8.6, ey, "DestinationType", ".name", w=2.6)
    dur = object_type(ax, 12.8, ey, "Duration", ".name", w=1.8)
    pct = object_type(ax, 16.0, ey, "Percentage", "%:", w=1.9)

    ax.text(year.right + 0.1, ey, "{2019,\n 2020}", fontsize=9.5, color=CONS, va="center")
    ax.text(dest.right + 0.1, ey, "{'Domestic',\n 'Outbound'}", fontsize=9.5, color=CONS, va="center")
    ax.text(dur.right + 0.1, ey, "{'Short',\n 'Long'}", fontsize=9.5, color=CONS, va="center")
    value_constraint(ax, pct.x, ey - 0.75, "{0 .. 100}")

    # F1 (above the object types): Region, Year, DestinationType, Duration, Percentage
    f1 = fact(ax, 4.0, 10.0, 5, rw=1.1)
    uniqueness(ax, f1, [0, 1, 2, 3])
    connect(ax, f1[0], region, "bottom", mandatory=True)
    connect(ax, f1[1], year, "bottom")
    connect(ax, f1[2], dest, "bottom")
    connect(ax, f1[3], dur, "bottom")
    connect(ax, f1[4], pct, "bottom")
    ax.text(3.85, 10.0, "F1", ha="right", va="center", fontsize=11, weight="bold")
    population(ax, f1, SHARES, top_gap=0.32, above=True)
    ax.text(f1[0].left, 10.0 + 0.32 + 8 * 0.32 + 0.3,
            "F1: In Region during Year, trips of DestinationType and Duration made up Percentage of all trips.",
            fontsize=9.5, style="italic", va="center")

    # F2 (below the object types): subtotal per destination, semiderived
    f2 = fact(ax, 4.0, 4.0, 4, rw=1.1)
    uniqueness(ax, f2, [0, 1, 2], side="bottom")
    connect(ax, f2[0], region, "top")
    connect(ax, f2[1], year, "top")
    connect(ax, f2[2], dest, "top")
    connect(ax, f2[3], pct, "top")
    ax.text(3.85, 4.0, "F2 +", ha="right", va="center", fontsize=11, weight="bold")
    yb2 = population(ax, f2, SUBTOTALS, top_gap=0.32)
    ax.text(f2[0].left, yb2 - 0.3,
            "F2: In Region during Year, trips of DestinationType made up Percentage of all trips.",
            fontsize=9.5, style="italic", va="center")

    note(ax, 10.6, 4.4,
         "F2 is semiderived (+): it is printed in the charts,\n"
         "but can also be derived from F1:\n"
         "  F2(r, y, d) = sum over Duration u of F1(r, y, d, u)\n"
         "  (stated value wins - Eurostat warns rounding can\n"
         "   make a subtotal differ from its parts by ~1 point)\n\n"
         "Textual constraint C1: for each (Region, Year) the\n"
         "  F1 percentages add up to 100 (+/- rounding).\n\n"
         "The two pie charts are the same fact types;\n"
         "  they differ only in the Year role (2019 vs 2020).\n\n"
         "Duration 'Short' = 1-3 nights, 'Long' = 4+ nights.", fontsize=8.6)
    save(fig, "q8_orm_model.png")


if __name__ == "__main__":
    q1()
    q2()
    q5()
    q8()
