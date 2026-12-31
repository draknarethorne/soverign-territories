"""Report-only slot checker (Phase 1a, the BS1e direct audit).

Scans generated prompts (`prompts/**/*.txt`, art and video) and the prompt texts inside `workflows/_templates` and
`workflows/_custom` graphs with the shared slot parser, and reports, by kind and by source:

- `duplicate`, `legacy`: the slot-line problems `slot_text.slots_in` finds;
- `no-primary`: a prompt without the primary line of a swappable slot (a swap there is an error);
- `dangling`: a value that ends mid-clause on a function word before a comma (AT22, video outfit summaries);
- the keyword inventory: every `Label:` keyword with its line and file counts, registered or not. The unregistered
  keywords are the input for growing the registry; they are listed, not failed.

It writes nothing unless `--json` is given and always exits 0.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from slot_registry import Registry  # noqa: E402
from slot_text import LINE, slots_in  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "data/art/_settings/prompt-slots.json"
# A function word that cannot end a clause, then a comma or semicolon: "plunging diagonally from the,".
DANGLING = re.compile(r"(?<![-\w])(the|a|an|from|of|with|to|into|onto|and|or|at)\s*[,;](?=\s|$)", re.I)
SECTION = re.compile(r"^prompt:\s*$(?P<body>.*?)(?:^negative prompt:\s*$|\Z)", re.M | re.S)


def prompt_body(text: str) -> str:
    """The positive prompt of a generated prompt file (between `prompt:` and `negative prompt:`), else the text."""
    m = SECTION.search(text)
    return m.group("body") if m else text


def check_text(text: str, registry: Registry) -> tuple[list[tuple[str, str]], list[str]]:
    """([(kind, detail)], keywords used) for one prompt text."""
    found, problems = slots_in(text, registry)
    out = [("legacy" if "legacy" in p else "duplicate", p) for p in problems]
    present = {(f.slot, f.line) for f in found}
    for slot in registry.slots.values():
        if slot.swappable and (slot.id, slot.primary) not in present:
            out.append(("no-primary", f"{slot.id}: no '{slot.line(slot.primary).keyword}:' line"))
    for m in DANGLING.finditer(text):
        line_start = text.rfind("\n", 0, m.start()) + 1
        out.append(("dangling", "..." + text[max(line_start, m.start() - 50):m.end()].strip()))
    return out, [m.group("kw") for m in LINE.finditer(text)]


def _strings(node_list) -> list[str]:
    out = []
    for node in node_list or []:
        values = node.get("widgets_values")
        for v in values if isinstance(values, list) else []:
            if isinstance(v, str) and "\n" in v and LINE.search(v):
                out.append(v)
    return out


def workflow_texts(wf: dict) -> list[str]:
    """The multi-line `Label:` strings of a graph's widgets, top level and subgraphs (its prompt texts)."""
    texts = _strings(wf.get("nodes"))
    for sub in (wf.get("definitions") or {}).get("subgraphs") or []:
        texts += _strings(sub.get("nodes"))
    return texts


def sources(root: Path):
    """(group, relative path, text) for every prompt text checked."""
    for p in sorted((root / "prompts").rglob("*.txt")):
        rel = p.relative_to(root).as_posix()
        if "/_archive/" in rel:
            continue
        yield "prompts/" + rel.split("/")[1], rel, prompt_body(p.read_text(encoding="utf-8"))
    for top in ("_templates", "_custom"):
        for p in sorted((root / "workflows" / top).rglob("*.json")):
            rel = p.relative_to(root).as_posix()
            if "/_archive/" in rel:
                continue
            try:
                wf = json.loads(p.read_text(encoding="utf-8"))
            except (ValueError, UnicodeDecodeError):
                continue
            parts = rel.split("/")
            group = "/".join(parts[:3]) if top == "_custom" and len(parts) > 3 else "/".join(parts[:2])
            for i, text in enumerate(workflow_texts(wf) if isinstance(wf, dict) else []):
                yield group, f"{rel}#{i}", text


def stage_of(rel: str) -> str:
    """The prompt family of a generated prompt file: the stem's second word (`Angelica_Clothing_Thanksgiving` gives
    `Clothing`); a workflow's own folder otherwise."""
    if rel.startswith("prompts/"):
        words = Path(rel).stem.split("_")
        return words[1] if len(words) > 1 else words[0]
    return Path(rel.split("#")[0]).parent.name


def check(root: Path = ROOT, registry: Registry | None = None, examples: int = 3) -> dict:
    registry = registry or Registry.from_file(REGISTRY)
    kinds: dict[str, Counter] = defaultdict(Counter)
    stages: dict[str, Counter] = defaultdict(Counter)
    samples: dict[str, list] = defaultdict(list)
    lines, files, groups = Counter(), Counter(), Counter()
    for group, rel, text in sources(root):
        groups[group] += 1
        found, words = check_text(text, registry)
        for kind, detail in found:
            kinds[kind][group] += 1
            stages[kind][stage_of(rel)] += 1
            if len(samples[kind]) < examples:
                samples[kind].append({"path": rel, "detail": detail})
        lines.update(words)
        files.update(set(words))
    keywords = [{"keyword": k, "lines": n, "files": files[k], "registered": registry.keyword(k) is not None}
                for k, n in lines.most_common()]
    return {"texts": dict(groups),
            "findings": {k: {"total": sum(c.values()), "byGroup": dict(c.most_common()),
                             "byStage": dict(stages[k].most_common()), "examples": samples[k]}
                         for k, c in sorted(kinds.items())},
            "keywords": keywords}


def summary(report: dict, top: int = 40) -> str:
    out = [f"Texts checked: {sum(report['texts'].values())} in {len(report['texts'])} groups (report-only)."]
    for kind, f in report["findings"].items():
        out.append(f"\n{kind}: {f['total']}")
        out += [f"  {n:>7}  {g}" for g, n in list(f["byGroup"].items())[:12]]
        out.append("  by stage: " + ", ".join(f"{s} {n}" for s, n in list(f["byStage"].items())[:15]))
        out += [f"  e.g. {e['path']}: {e['detail']}" for e in f["examples"]]
    unreg = [k for k in report["keywords"] if not k["registered"]]
    out.append(f"\nKeywords: {len(report['keywords'])} ({len(unreg)} unregistered); top {top} by lines:")
    out += [f"  {k['lines']:>7} lines {k['files']:>6} files  {'reg ' if k['registered'] else '    '}{k['keyword']}"
            for k in report["keywords"][:top]]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", help="also write the full report to this file (use tmp\\ or reports\\)")
    ap.add_argument("--top", type=int, default=40, help="keywords to list (default 40)")
    args = ap.parse_args(argv)
    report = check()
    print(summary(report, args.top))
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
