"""load_any(path): dispatch on extension -> ER JSON dict."""
import json, os
from . import sql, text

EXT = {
    ".json": "ER JSON (passthrough)",
    ".sql": "SQL DDL", ".sqlite": "SQLite DB", ".db": "SQLite DB", ".sqlite3": "SQLite DB",
    ".puml": "PlantUML", ".plantuml": "PlantUML", ".pu": "PlantUML",
    ".mmd": "Mermaid erDiagram", ".mermaid": "Mermaid erDiagram",
}


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def load_any(path):
    """Read a diagram in any supported format (see EXT) and return it as ER JSON (a dict)."""
    ext = os.path.splitext(path)[1].lower()
    name = os.path.splitext(os.path.basename(path))[0]
    if ext == ".json":
        return json.loads(_read(path))
    if ext == ".sql":
        return sql.from_ddl(_read(path), name=name)
    if ext in (".sqlite", ".db", ".sqlite3"):
        return sql.from_sqlite(path)
    if ext in (".puml", ".plantuml", ".pu"):
        return text.from_plantuml(_read(path), name=name)
    if ext in (".mmd", ".mermaid"):
        return text.from_mermaid(_read(path), name=name)
    raise ValueError(f"unsupported format '{ext}'. Supported: {', '.join(sorted(EXT))}")
