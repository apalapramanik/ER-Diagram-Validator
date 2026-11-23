// Builds an editable PowerPoint deck from the shapes recorded by draw_orm.py.
// Every box, role, line, dot and label is a native PowerPoint shape.
//
// Run:  python3 code/draw_orm.py && node code/build_pptx.js
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const FIG = path.join(__dirname, "..", "figures");
const OUT = path.join(__dirname, "..", "H5-ORM-diagrams.pptx");
const SHAPE = "1F3B73";
const CONS = "8E24AA";
const SLIDE_W = 19;
const SLIDE_H = 15;

const hex = (c) => (c === "black" ? "000000" : c.replace("#", "").toUpperCase());

// Rough text box size (inches) for Arial / Courier at a given point size
function textSize(text, size, mono) {
  const lines = text.split("\n");
  const longest = Math.max(...lines.map((l) => l.length));
  const charW = (size / 72) * (mono ? 0.62 : 0.55);
  return { w: longest * charW + 0.15, h: lines.length * (size / 72) * (mono ? 1.45 : 1.25) + 0.08 };
}

const pres = new pptxgen();
pres.defineLayout({ name: "ORM", width: SLIDE_W, height: SLIDE_H });
pres.layout = "ORM";
pres.title = "HW5 SoftMart ORM diagrams";

for (let step = 2; step <= 7; step++) {
  const rec = JSON.parse(fs.readFileSync(path.join(FIG, `step${step}_orm.json`), "utf8"));
  const canvas = rec.find((r) => r.kind === "canvas");
  const Y = (y) => canvas.h - y;          // matplotlib y-up -> PowerPoint y-down
  const slide = pres.addSlide();
  slide.background = { color: "FFFFFF" };

  slide.addText(canvas.title, {
    x: 0.5, y: 0.15, w: SLIDE_W - 1, h: 0.5, fontFace: "Arial", fontSize: 18, bold: true,
    color: "000000", align: "center", valign: "middle", margin: 0, isTextBox: true,
    objectName: "Title",
  });

  // draw in z-order: connectors, then boxes, then constraints, then text
  const z = (r) => ({ line: r.lw >= 2.4 ? 4 : 2, object: 3, role: 3, dot: 5, circle: 5, text: 6, note: 6 }[r.kind] ?? 9);
  const items = rec.filter((r) => r.kind !== "canvas").sort((a, b) => z(a) - z(b));
  let n = 0;

  for (const r of items) {
    n++;
    if (r.kind === "line") {
      let [x1, y1, x2, y2] = [r.x1, Y(r.y1), r.x2, Y(r.y2)];
      if (x2 < x1) [x1, y1, x2, y2] = [x2, y2, x1, y1];
      slide.addShape(pres.shapes.LINE, {
        x: x1, y: Math.min(y1, y2), w: x2 - x1, h: Math.abs(y2 - y1), flipV: y2 < y1,
        line: { color: hex(r.color), width: r.lw, dashType: r.dash ? "dash" : "solid" },
        objectName: (r.lw >= 2.4 ? "Uniqueness " : r.dash ? "Constraint link " : "Connector ") + n,
      });
    } else if (r.kind === "object") {
      const runs = r.ref
        ? [{ text: r.name, options: { fontSize: 11, breakLine: true } }, { text: `(${r.ref})`, options: { fontSize: 10 } }]
        : [{ text: r.name, options: { fontSize: 11 } }];
      slide.addText(runs, {
        shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.18,
        x: r.x - r.w / 2, y: Y(r.y) - r.h / 2, w: r.w, h: r.h,
        fill: { color: "FFFFFF" }, line: { color: SHAPE, width: 1.8, dashType: r.value ? "dash" : "solid" },
        fontFace: "Arial", color: SHAPE, align: "center", valign: "middle", margin: 0,
        objectName: (r.value ? "Value type " : "Entity type ") + r.name,
      });
    } else if (r.kind === "role") {
      slide.addShape(pres.shapes.RECTANGLE, {
        x: r.x - r.w / 2, y: Y(r.y) - r.h / 2, w: r.w, h: r.h,
        fill: { color: "FFFFFF" }, line: { color: hex(r.color), width: 1.4 }, objectName: "Role " + n,
      });
    } else if (r.kind === "dot") {
      slide.addShape(pres.shapes.OVAL, {
        x: r.x - r.r, y: Y(r.y) - r.r, w: 2 * r.r, h: 2 * r.r,
        fill: { color: CONS }, line: { color: CONS, width: 0.5 }, objectName: "Mandatory " + n,
      });
    } else if (r.kind === "circle") {
      slide.addText(r.sym, {
        shape: pres.shapes.OVAL, x: r.x - r.r, y: Y(r.y) - r.r, w: 2 * r.r, h: 2 * r.r,
        fill: { color: "FFFFFF" }, line: { color: CONS, width: 1.6 },
        fontFace: "Arial", fontSize: 11, bold: true, color: CONS, align: "center", valign: "middle", margin: 0,
        objectName: (r.sym === "u" ? "External uniqueness " : "Equality ") + n,
      });
    } else if (r.kind === "text" || r.kind === "note") {
      const mono = r.kind === "note";
      const { w, h } = textSize(r.text, r.size, mono);
      const x = mono || r.ha === "left" ? r.x : r.ha === "right" ? r.x - w : r.x - w / 2;
      const y = mono ? Y(r.y) : Y(r.y) - h / 2;
      slide.addText(r.text, {
        x, y, w, h, fontFace: mono ? "Courier New" : "Arial", fontSize: r.size, italic: !!r.italic,
        color: hex(mono ? "#444444" : r.color), align: mono ? "left" : r.ha, valign: mono ? "top" : "middle",
        margin: 0, isTextBox: true, objectName: (mono ? "Notes " : "Label ") + n,
      });
    }
  }
}

pres.writeFile({ fileName: OUT }).then(() => console.log("wrote", OUT));
