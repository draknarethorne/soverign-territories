"""v3d audit: a self-contained HTML report of what the prototype conversion did, for human review.

Run last in the chain (after naming_check.py and drift_inventory.py). Reads the finished _analysis reports, the
scratch tree and the repository's data/ read-only; writes only out_pipeline/_analysis/audit/ (index.html plus one
page per character). Every difference is shown with its recorded cause and a plain-English explanation; files are
linked so each before/after pair can be opened and checked by hand.
"""
import collections
import datetime
import difflib
import hashlib
import html
import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import ROOT, SCRATCH  # noqa: E402

OUT = SCRATCH / "out_pipeline"
A = OUT / "_analysis"
AUDIT = A / "audit"
COMPARED_ROOTS = ("art/_base_sets", "art/_sets", "art/_settings", "animation/_base_sets", "animation/_sets")
SCRATCH_ONLY_ROOTS = ("art/wardrobe", "_identities", "_overlays", "_hero-piece-edits")
DIFF_LINES = 120
POSE_FILE = re.compile(r"-(3qg|3qr|crouch|a|kneel|apose)\.json$")

# (substring of a recorded cause, category, explanation). First match wins.
EXPLAIN = [
    ("trait reach", "Intended reach",
     "This workflow already existed for other characters. Its recipe now lives once in the base set or set, so "
     "every character whose traits fit receives it automatically, with no per-character file."),
    ("pose catalog", "Intended reach",
     "Poses are declared once on the recipe or folder; every item gets each declared pose, so this pose variant "
     "now exists for this character too."),
    ("item/pose catalog expansion", "Intended reach",
     "Every catalog item reaches every character it fits. Adding one item file now cascades to all of them."),
    ("outfit audience", "Fix",
     "Review finding: every outfit folder was gated to females, so untagged outfits never reached males. The "
     "folder gate was removed; untagged items reach both sexes and female-only items carry a female tag."),
    ("honest fallback name", "Fix",
     "Characters without their own signature heels used to get generic stiletto pumps under a 'signature' name. "
     "The fallback output is now named after what it actually shows."),
    ("named share", "Prototype demo",
     "A named share lets one character borrow another's workflow (review demo only)."),
    ("class settled", "Fix",
     "Class armour belongs to the class: it now reaches every character of that class from one recipe, so the "
     "per-character copy is no longer an output of its own."),
    ("moved to the sovereign-test set", "Moved",
     "Test experiments moved from the generic heroes into the Sovereign Test set that owns them."),
    ("table-driven scene", "Mechanism",
     "This per-character scene file was replaced by one set recipe that looks the scene up in scene-recipes.json "
     "by element, class or alignment rank. The output is unchanged; a new character gets it automatically."),
    ("v2 conversion", "Mechanism",
     "Many identical per-character copies became one base-set or set recipe. The output is the same; it is just "
     "produced from the shared recipe instead of the character's own file."),
    ("absorption", "Mechanism",
     "This character file repeated a value that is now the set default (for example the Angel wings). The repeat "
     "was removed; prompts regenerate identically."),
    ("sex-split defaults", "Fix",
     "A base default was female-coded (for example bare feet, necklace and earrings). It now applies to females "
     "only; males get the proposed male default (combat boots), so male prompts change in that one line."),
    ("approved negative cleanup", "Fix",
     "Approved December 14: the male alpha-prime-ordered crouch no longer carries the eye_neg/skin_neg overrides, "
     "so its negative lines follow the palette like every other male pose."),
    ("generic hero rename", "Rename",
     "Dropped in v3e: the generic heroes keep their production names (female, male)."),
    ("female tag", "Fix",
     "The item is female-specific, so it now carries a female tag and no longer reaches males."),
    ("base video retired", "Mechanism",
     "A base video only worked when a character happened to have a same-named scene; the set frames were inlined "
     "and the base copy retired."),
    ("study row", "Mechanism",
     "The study scene is a table row for alignment ranks 6-7 only; characters outside those ranks no longer get it."),
    ("workflow named after its art", "Rename", "The workflow is renamed after the art it actually produces."),
    ("test experiment moved", "Moved", "Test experiments moved into the Sovereign Test set."),
    ("identity rename", "Rename", "Identity renamed (modelled by a scratch overlay; data is not renamed)."),
    ("celestial reduction", "Mechanism",
     "Forty near-identical per-Sister celestial wrappers became four shared frames read with each Sister's own "
     "design file."),
    ("Drakn Bound hero piece folder", "Rename",
     "Drakn Bound hero piece folders renamed to the full slug so names match the character (scratch only)."),
    ("template generalisation", "Mechanism",
     "Template text (kind/notes/template) was generalised in v2; the image prompt itself is unaffected."),
    ("unexplained", "Unexplained", "No recorded cause. The build fails if this happens."),
]


def explain(cause):
    for needle, category, text in EXPLAIN:
        if needle.lower() in str(cause).lower():
            return category, text
    return "Other", ""


def load(name, default=None):
    path = A / name
    if not path.is_file():
        return default
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_text(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return None


_EXISTS = {}


def file_uri(value):
    """file:// URI for a path-like string that names an existing file (repo-, data- or scratch-relative)."""
    if not isinstance(value, str) or "/" not in value or len(value) > 400:
        return None
    if value in _EXISTS:
        return _EXISTS[value]
    candidates = [ROOT / value, OUT / value, ROOT / "data" / value]
    found = next((p for p in candidates if p.is_file()), None)
    _EXISTS[value] = found.resolve().as_uri() if found else None
    return _EXISTS[value]


def with_links(row):
    row = dict(row)
    links = {k: u for k, v in row.items() if (u := file_uri(v))}
    if links:
        row["_href"] = links
    return row


def any_uri(value):
    """file:// URI for an existing file or folder named relative to the repository or scratch."""
    if not value:
        return None
    for p in (ROOT / value, OUT / value):
        if p.exists():
            return p.resolve().as_uri()
    return None


def json_diff(before, after, a_name, b_name):
    def pretty(text):
        try:
            return json.dumps(json.loads(text), indent=2, ensure_ascii=False).splitlines()
        except (TypeError, ValueError):
            return (text or "").splitlines()
    lines = list(difflib.unified_diff(pretty(before), pretty(after), a_name, b_name, n=2, lineterm=""))
    if len(lines) > DIFF_LINES:
        lines = lines[:DIFF_LINES] + [f"... {len(lines) - DIFF_LINES} more diff lines (open both files)"]
    return lines


def git_revision():
    try:
        return subprocess.run(["git", "rev-parse", "--short=10", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


# ---------------------------------------------------------------- characters and production file disposition

def generic_rename():
    return (load("naming/summary.json") or {}).get("genericRename", {})


def production_key(key, renames):
    inverse = {v: k for k, v in renames.items()}
    return inverse.get(key, key)


def counterpart(rel, renames):
    """Scratch path for a production set file, following the generic hero rename."""
    for old, new in renames.items():
        for area in ("art", "animation"):
            prefix = f"{area}/_sets/{old}/"
            if rel.startswith(prefix):
                old_slug, new_slug = old.rsplit("/", 1)[1], new.rsplit("/", 1)[1]
                rest = rel[len(prefix):]
                parts = rest.split("/")
                if parts[-1].startswith(old_slug + "-"):
                    parts[-1] = new_slug + "-" + parts[-1][len(old_slug) + 1:]
                return f"{area}/_sets/{new}/" + "/".join(parts)
    return rel


def output_id(rel, key):
    """Output id (area/folder/generic file) a character set file produces, as used in the delta rows."""
    area, _, rest = rel.partition("/_sets/")
    inner = rest[len(key) + 1:]
    folder, _, name = inner.rpartition("/")
    slug = key.rsplit("/", 1)[1]
    if name.startswith(slug + "-"):
        name = name[len(slug) + 1:]
    return f"{area}/{folder}/{name}"


def build_indexes(rows, conversions, renames_map, transforms):
    moved = {}
    removed = {}
    for cause, items in rows.get("moved", {}).items():
        for r in items:
            moved[(r["character"], r["output"])] = (cause, r.get("recipe"))
    for cause, items in rows.get("removed", {}).items():
        for r in items:
            removed[r["production"]] = cause
    absorbed = {}
    for cause, items in rows.get("absorbed", {}).items():
        for r in items:
            absorbed[pathlib.PurePosixPath(r["file"]).as_posix().split("/out_pipeline/", 1)[-1]] = cause
    converted = {c["removedFile"]: c for c in conversions}
    renamed = {}
    for e in renames_map:
        renamed[e["from"].removeprefix("data/")] = (e["cause"], e["to"])
    retired = {}
    for path in transforms.get("retired", []):
        retired[path] = "retired: finished experiment or replaced recipe (v2)"
    for r in (transforms.get("v3b") or {}).get("baseVideoRetirement", []):
        retired[r["retired"]] = "base video retired (set frames inlined)"
    for r in transforms.get("renamed", []):
        renamed.setdefault(r["from"], ("workflow named after its art (v2)", r["to"]))
    naming_removed = {(r["character"], r["stem"]): r["reason"]
                      for r in (load("naming/added-removed.json") or {}).get("removed", [])}
    retired_folders = {to_human(p).rsplit("/", 1)[0]: why for p, why in retired.items()}
    renamed_folders = {}
    for r in transforms.get("renamed", []):
        renamed_folders[to_human(r["from"]).rsplit("/", 1)[0]] = r["to"].rsplit("/", 1)[0]
    return {"moved": moved, "removed": removed, "absorbed": absorbed, "converted": converted,
            "renamed": renamed, "retired": retired, "namingRemoved": naming_removed,
            "retiredFolders": retired_folders, "renamedFolders": renamed_folders,
            "families": transforms.get("families", [])}


def to_human(rel):
    """Map a female/male base-set path to its merged human base-set path."""
    for sex in ("female", "male"):
        prefix = f"art/_base_sets/{sex}/"
        if rel.startswith(prefix):
            return "art/_base_sets/human/" + rel[len(prefix):]
    return rel


def disposition(rel, before_text, renames, idx, key_of):
    """(status, explanation, scratch-relative counterpart or None) for one production file."""
    after_rel = counterpart(rel, renames)
    after_text = read_text(OUT / after_rel)
    merged = False
    if after_text is None and rel.startswith(("art/_base_sets/female/", "art/_base_sets/male/")):
        human = "art/_base_sets/human/" + rel.split("/", 3)[3]
        if (OUT / human).is_file():
            after_rel, after_text, merged = human, read_text(OUT / human), True
    data_rel = "data/" + rel
    if rel in idx["converted"]:
        c = idx["converted"][rel]
        return ("converted", f"table scene ({c['section']} row '{c['row']}'): produced by {c['recipe']}; "
                             "this character's differences are stored once in _hero.json scenePicks", None)
    if after_text is not None:
        change = describe_edit(before_text, after_text, after_rel)
        if merged:
            return ("merged", "female/male base set merged into the human base set (recipes scoped by sex)"
                    + (f"; {change}" if change else ""), after_rel)
        if change is None:
            return ("kept", "still the character's own file; content unchanged", after_rel)
        if after_rel != rel:
            return ("renamed", f"generic hero rename; {change}", after_rel)
        if idx["absorbed"].get(after_rel):
            return ("edited", f"exact repeat of a set default removed (absorption); {change}", after_rel)
        return ("edited", change, after_rel)
    if data_rel in idx["removed"]:
        return ("removed", idx["removed"][data_rel], None)
    if rel in idx["renamed"]:
        cause, to = idx["renamed"][rel]
        return ("renamed", f"{cause} -> {to}", None)
    if rel in idx["retired"]:
        return ("removed", idx["retired"][rel], None)
    hrel = to_human(rel)
    folder_h = hrel.rsplit("/", 1)[0]
    if folder_h in idx["retiredFolders"]:
        return ("removed", idx["retiredFolders"][folder_h], None)
    if folder_h in idx["renamedFolders"]:
        to = idx["renamedFolders"][folder_h]
        return ("renamed", f"workflow named after its art (v2): folder now {to}", None)
    key = key_of(rel)
    if key:
        hit = idx["moved"].get((key, output_id(rel, production_key(key, renames))))
        hit = hit or idx["moved"].get((key, output_id(after_rel, key)))
        if hit:
            return ("shared", f"{hit[0]}: now produced by {hit[1]}", None)
        for out_id in (output_id(rel, production_key(key, renames)), output_id(after_rel, key)):
            sel = idx.get("selected", {}).get((key, out_id))
            if sel and sel[0] != after_rel:
                return ("shared", f"same output still generated for this character, now by {sel[0]} "
                                  f"({sel[1]} recipe); the per-character copy is no longer needed", None)
        stem = pathlib.PurePosixPath(after_rel).stem
        reason = idx["namingRemoved"].get((key, stem))
        if reason:
            return ("removed", reason, None)
    folder_rel = rel.rsplit("/", 1)[0]
    pose = POSE_FILE.search(rel)
    if pose:
        primary = rel[:pose.start()] + ".json"
        for cand in (primary, "art/_base_sets/human/" + primary.split("/", 3)[3]
                     if primary.startswith(("art/_base_sets/female/", "art/_base_sets/male/")) else primary):
            if (OUT / cand).is_file():
                return ("shared", f"pose variant ({pose.group(1)}) no longer a separate file: {cand} declares its "
                                  "poses and each variant is generated", None)
    for fam in idx["families"]:
        if folder_rel.endswith("/" + fam["folder"]) or ("/" + fam["folder"] + "/") in folder_rel + "/":
            return ("shared", f"item family {fam['folder']}: one recipe ({fam['recipe']}) generates every item "
                              f"in {fam['items']}", None)
    parts = to_human(rel).split("/")
    for i in range(len(parts) - 1, 2, -1):
        d = OUT / "/".join(parts[:i]) / "_defaults.json"
        if d.is_file():
            try:
                items = json.loads(read_text(d)).get("items")
            except (TypeError, ValueError, AttributeError):
                items = None
            if items:
                return ("shared", f"item family: {'/'.join(parts[:i])}/_defaults.json declares items {items}; "
                                  "one recipe generates a workflow per item", None)
    return ("removed", "no longer a file of its own; see the delta tables for this output", None)


def _defaults_chain(after_rel):
    """Scratch _defaults.json files above a recipe, nearest first."""
    parts = after_rel.split("/")
    chain = []
    for i in range(len(parts) - 1, 1, -1):
        p = OUT / "/".join(parts[:i]) / "_defaults.json"
        if p.is_file():
            chain.append(p)
    return chain


def _base_chain(after_rel):
    """Base-set _defaults.json files for the same phase folder as a set file (sets inherit base-set defaults)."""
    m = re.match(r"(art|animation)/_sets/.+?/(\d_[^/]+/.*)$", after_rel)
    if not m:
        return []
    chain = []
    for base in (OUT / m.group(1) / "_base_sets").glob("*"):
        chain += _defaults_chain((base / m.group(2)).relative_to(OUT).as_posix())
    parts = after_rel.split("/")
    for i in range(3, len(parts)):
        group = "/".join(parts[:i])
        if (OUT / group / f"{parts[i - 1]}.json").is_file():
            chain = _defaults_chain(f"{group}/{m.group(2)}") + chain
            break
    return chain


def _set_file(after_rel):
    """(set file, phase-relative path) for a file inside a set group, else (None, "")."""
    parts = after_rel.split("/")
    if len(parts) < 4 or parts[1] != "_sets":
        return None, ""
    for i in range(3, len(parts)):
        group = "/".join(parts[:i])
        if (OUT / group / f"{parts[i - 1]}.json").is_file():
            m = re.search(r"/(\d_[^/]+/.*)$", after_rel)
            return f"{group}/{parts[i - 1]}.json", (m.group(1) if m else "")
    return None, ""


def _same_value(old, new):
    """True when new only replaces a hero-folder path with the {HERO_DIR} shorthand."""
    if old == new:
        return True
    if isinstance(old, str) and isinstance(new, str) and new.startswith("{HERO_DIR}/"):
        return old.startswith("data/art/heroes/") and old.endswith("/" + new[len("{HERO_DIR}/"):])
    return False


def describe_edit(before_text, after_text, after_rel):
    """None when the JSON content is equal; otherwise a short account of which keys changed and where removed
    keys are now inherited from."""
    try:
        before, after = json.loads(before_text), json.loads(after_text)
    except (TypeError, ValueError):
        return None if before_text == after_text else "text changed"
    if before == after:
        return None
    if not isinstance(before, dict) or not isinstance(after, dict):
        return "content changed"

    def flat(obj):
        out = {}
        for k, v in obj.items():
            if k == "components" and isinstance(v, dict):
                out.update({f"components.{s}": x for s, x in v.items()})
            else:
                out[k] = v
        return out
    b, a = flat(before), flat(after)
    removed = sorted(set(b) - set(a))
    added = sorted(set(a) - set(b))
    changed = sorted(k for k in set(a) & set(b) if not _same_value(b[k], a[k]))
    shorthand = sorted(k for k in set(a) & set(b) if a[k] != b[k] and _same_value(b[k], a[k]))
    if not removed and not added and not changed:
        return "hero paths shortened to {HERO_DIR} only (" + ", ".join(shorthand) + ")"
    inherited = collections.defaultdict(list)
    sources = []
    target = after.get("extends")
    hop, seen = target, set()
    while isinstance(hop, str) and hop not in seen and (OUT / hop).is_file():
        seen.add(hop)
        sources.append(OUT / hop)
        sources += _defaults_chain(hop) + _base_chain(hop)
        try:
            hop = json.loads(read_text(OUT / hop)).get("extends")
        except (TypeError, ValueError, AttributeError):
            hop = None
    sources += _defaults_chain(after_rel) + _base_chain(after_rel)
    defaults = [(p, flat(json.loads(p.read_text(encoding="utf-8-sig")))) for p in sources]
    for k in removed:
        src = next((p for p, d in defaults if k in d), None)
        if src is not None:
            inherited[src.relative_to(OUT).as_posix()].append(k)
    set_file, phase_rel = _set_file(after_rel)
    for sec in ("female", "male"):
        if isinstance(after.get(sec), dict):
            sec_flat = flat(after[sec])
            for k in removed:
                if k in sec_flat and not any(k in keys for keys in inherited.values()):
                    inherited[f"this file's female/male sections ({sec})"].append(k)
    if set_file:
        set_defaults = (json.loads(read_text(OUT / set_file)) or {}).get("setDefaults", {})
        for k in removed:
            slot = k.removeprefix("components.")
            spec = set_defaults.get(slot) if k.startswith("components.") else None
            if spec and any(phase_rel.startswith(f + "/") for f in spec.get("folders", [])) and \
                    not any(k in keys for keys in inherited.values()):
                inherited[f"{set_file} setDefaults.{slot}"].append(k)
    notes = []
    if target:
        notes.append(f"now extends {target}")
    if removed:
        notes.append("removed " + ", ".join(removed))
    for src, keys in inherited.items():
        notes.append(f"{', '.join(keys)} now come from {src}")
    if added and added != ["extends"]:
        notes.append("added " + ", ".join(k for k in added if k != "extends"))
    if changed:
        notes.append("changed " + ", ".join(changed))
    if shorthand:
        notes.append("{HERO_DIR} shorthand only: " + ", ".join(shorthand))
    unexplained = [k for k in removed if not any(k in keys for keys in inherited.values())]
    derived = [k for k in unexplained if k in DERIVED_KEYS]
    other = [k for k in unexplained if k not in DERIVED_KEYS]
    if "edit_name" in other and any("items" in d or "itemRecipe" in d for _, d in defaults):
        other.remove("edit_name")
        notes.append("edit_name now taken from the item's own name (item family)")
    if "heroes" in other and any((OUT / after_rel).parent.glob("*/_hero.json")):
        other.remove("heroes")
        notes.append("heroes map replaced by one _hero.json per character folder (identity link)")
    if derived:
        notes.append("metadata derived at generation or no longer needed (prompt parity covers it): " + ", ".join(derived))
    if other:
        notes.append("not found in a parent file; check the prompt diff: " + ", ".join(other))
    return "; ".join(notes)


DERIVED_KEYS = {"artId", "animId", "heroArt", "kind", "stage", "template"}


# ---------------------------------------------------------------- file comparison

def tree_files(base, root):
    folder = base / root
    if not folder.is_dir():
        return {}
    return {p.relative_to(base).as_posix(): p for p in folder.rglob("*.json")}


def compare_files(renames, idx, chars):
    char_keys = sorted(chars, key=len, reverse=True)
    prod_keys = {production_key(k, renames): k for k in chars}
    idx["selected"] = {}
    for k, sel in chars.items():
        for e in (sel or {}).get("selected", []):
            recipe = e.get("recipe", "").replace("\\", "/").split("/out_pipeline/", 1)[-1]
            idx["selected"][(k, e["output"])] = (recipe, e.get("origin", ""))

    def key_of(rel):
        for area in ("art", "animation"):
            prefix = f"{area}/_sets/"
            if rel.startswith(prefix):
                inner = rel[len(prefix):]
                for pk in sorted(prod_keys, key=len, reverse=True):
                    if inner.startswith(pk + "/"):
                        return prod_keys[pk]
                for k in char_keys:
                    if inner.startswith(k + "/"):
                        return k
        return None

    rows = []
    seen_after = set()
    for root in COMPARED_ROOTS:
        before = tree_files(ROOT / "data", root)
        after = tree_files(OUT, root)
        for rel, path in sorted(before.items()):
            parts = rel.split("/")
            if parts[1] == "_sets" and len(parts) > 3 and not (OUT / "/".join(parts[:3])).is_dir():
                rows.append({"status": "out of scope", "path": "data/" + rel, "after": "",
                             "why": f"set {parts[2]} is not converted by the prototype", "character": ""})
                continue
            if parts[1] == "_settings" and not (OUT / rel).is_file():
                rows.append({"status": "out of scope", "path": "data/" + rel, "after": "",
                             "why": "settings file the prototype does not convert or copy; unchanged", "character": ""})
                continue
            text = read_text(path)
            status, why, after_rel = disposition(rel, text, renames, idx, key_of)
            row = {"status": status, "path": "data/" + rel, "after": after_rel or "", "why": why,
                   "character": key_of(rel) or ""}
            if after_rel:
                seen_after.add(after_rel)
                if status != "kept":
                    row["diff"] = json_diff(text, read_text(OUT / after_rel), "data/" + rel, "scratch/" + after_rel)
            rows.append(row)
        for rel, path in sorted(after.items()):
            if rel in seen_after or rel in before:
                continue
            rows.append({"status": "added", "path": "", "after": rel, "why": added_reason(rel, idx),
                         "character": key_of(rel) or ""})
    for root in SCRATCH_ONLY_ROOTS:
        for rel, path in sorted(tree_files(OUT, root).items()):
            data_text = read_text(ROOT / "data" / rel)
            status = "added" if data_text is None else ("kept" if data_text == read_text(path) else "edited")
            row = {"status": status, "path": "data/" + rel if data_text is not None else "", "after": rel,
                   "why": added_reason(rel, idx), "character": ""}
            if status == "edited":
                row["diff"] = json_diff(data_text, read_text(path), "data/" + rel, "scratch/" + rel)
            rows.append(row)
    for row in rows:
        row["why"] = re.sub(r"\S*?/out_pipeline/", "", row["why"] or "")
        row["_href"] = {}
        if row.get("path") and (ROOT / row["path"]).is_file():
            row["_href"]["path"] = (ROOT / row["path"]).resolve().as_uri()
        if row.get("after") and (OUT / row["after"]).is_file():
            row["_href"]["after"] = (OUT / row["after"]).resolve().as_uri()
    return rows, key_of


def added_reason(rel, idx):
    if rel.endswith("/_hero.json"):
        return "character home: set-level choices and scenePicks for this character, written once"
    if rel.startswith(("_identities/", "_overlays/")):
        return "scratch overlay modelling an identity/trait change; production data is untouched"
    if rel.startswith("_hero-piece-edits/"):
        return "scratch copy of a hero piece edit; production data is untouched"
    if rel.startswith("art/wardrobe/"):
        return "shared piece or frame (for example the celestial frames read with each Sister's design)"
    for frm, (cause, to) in idx["renamed"].items():
        if to.split("/out_pipeline/", 1)[-1] == rel:
            return f"{cause} (from {frm})"
    if "/_base_sets/" in rel or rel.startswith(("art/_base_sets", "animation/_base_sets")):
        return "base-set recipe: written once, reaches every character whose traits fit"
    if rel.startswith(("art/_sets", "animation/_sets")):
        return "set recipe or set default: written once for the whole set"
    return "new file written by the conversion"


# ---------------------------------------------------------------- page assembly

CSS = """
body{font:14px/1.45 system-ui,Segoe UI,sans-serif;margin:0;color:#1d2330;background:#f6f7fb}
header{background:#1d2742;color:#fff;padding:16px 24px}header a{color:#bcd}
main{padding:16px 24px;max-width:1500px}h2{margin-top:28px;border-bottom:2px solid #ccd;padding-bottom:4px}
nav a{margin-right:12px}.cards{display:flex;flex-wrap:wrap;gap:10px}
.card{background:#fff;border:1px solid #d6d9e4;border-radius:6px;padding:10px 14px;min-width:150px}
.card b{display:block;font-size:20px}.ok{color:#11743a}.bad{color:#b3261e}.warn{color:#9a6400}
table{border-collapse:collapse;width:100%;background:#fff;margin:6px 0}
th,td{border:1px solid #dde;padding:4px 6px;text-align:left;vertical-align:top;word-break:break-word}
th{background:#eef0f6;position:sticky;top:0}details{margin:6px 0;background:#fff;border:1px solid #dde;
border-radius:5px;padding:4px 8px}summary{cursor:pointer;font-weight:600}
.cat{display:inline-block;padding:0 6px;border-radius:9px;font-size:12px;background:#e4e7f2;margin-right:6px}
.cat-Fix{background:#d7f0dd}.cat-Mechanism{background:#dbe7fb}.cat-Intended-reach{background:#efe3fb}
.cat-Unexplained{background:#f9d4d0}.cat-Rename,.cat-Moved{background:#f5ecd2}
pre{background:#f3f4f8;padding:6px;overflow:auto;max-height:420px;margin:4px 0;font-size:12px}
.del{color:#b3261e}.ins{color:#11743a}.muted{color:#667}input.filter{width:340px;padding:4px;margin:4px 0}
.explain{color:#334;margin:2px 0 6px}code{font-size:12px}
"""

JS = r"""
const DATA = JSON.parse(document.getElementById('data').textContent);
function el(tag, attrs, text){const e=document.createElement(tag);for(const k in (attrs||{}))e.setAttribute(k,attrs[k]);
 if(text!==undefined)e.textContent=text;return e;}
function cell(row,col){const td=el('td');const v=row[col];const href=row._href&&row._href[col];
 if(v===undefined||v===null||v===''){return td;}
 if(href){const a=el('a',{href:href},String(v));td.appendChild(a);}
 else if(Array.isArray(v)&&col==='diff'){td.appendChild(diffPre(v));}
 else if(typeof v==='object'){const p=el('pre');p.textContent=JSON.stringify(v,null,1);td.appendChild(p);}
 else td.textContent=String(v);return td;}
function diffPre(lines){const p=el('pre');for(const l of lines){const s=el('span',{class:l.startsWith('+')&&
 !l.startsWith('+++')?'ins':(l.startsWith('-')&&!l.startsWith('---')?'del':'')},l+'\n');p.appendChild(s);}return p;}
function table(host,rows,cols,pageSize){pageSize=pageSize||100;host.innerHTML='';
 const f=el('input',{class:'filter',placeholder:'Filter '+rows.length+' rows (any text)'});host.appendChild(f);
 const info=el('div',{class:'muted'});host.appendChild(info);const t=el('table');host.appendChild(t);
 const more=el('button',{},'Show more');host.appendChild(more);let shown=pageSize,cur=rows;
 function draw(){t.innerHTML='';const tr=el('tr');cols.forEach(c=>tr.appendChild(el('th',{},c)));t.appendChild(tr);
  cur.slice(0,shown).forEach(r=>{const tr=el('tr');cols.forEach(c=>tr.appendChild(cell(r,c)));t.appendChild(tr);});
  info.textContent='Showing '+Math.min(shown,cur.length)+' of '+cur.length;more.style.display=shown<cur.length?'':'none';}
 f.addEventListener('input',()=>{const q=f.value.toLowerCase();shown=pageSize;
  cur=q?rows.filter(r=>JSON.stringify(r).toLowerCase().includes(q)):rows;draw();});
 more.addEventListener('click',()=>{shown+=pageSize;draw();});draw();}
document.querySelectorAll('[data-table]').forEach(d=>{let done=false;const go=()=>{if(done)return;done=true;
 const spec=DATA.tables[d.dataset.table];table(d.querySelector('.host'),spec.rows,spec.cols,spec.page);};
 if(d.tagName==='DETAILS'){d.addEventListener('toggle',()=>{if(d.open)go();});if(d.open)go();}else go();});
"""


class Page:
    def __init__(self, title, back=None):
        self.title, self.back, self.parts, self.tables = title, back, [], {}

    def h(self, text):
        self.parts.append(text)

    def esc(self, text):
        return html.escape(str(text))

    def section(self, anchor, title, intro=""):
        self.h(f'<h2 id="{anchor}">{self.esc(title)}</h2>')
        if intro:
            self.h(f'<p class="explain">{intro}</p>')

    def table(self, name, rows, cols, summary=None, open_=False, intro="", page=100):
        self.tables[name] = {"rows": rows, "cols": cols, "page": page}
        if summary is None:
            self.h(f'<div data-table="{name}">{intro}<div class="host"></div></div>')
        else:
            self.h(f'<details data-table="{name}"{" open" if open_ else ""}><summary>{summary}</summary>'
                   f'{intro}<div class="host"></div></details>')

    def render(self, path):
        data = json.dumps({"tables": self.tables}, ensure_ascii=False).replace("</", "<\\/")
        back = f' &middot; <a href="{self.back}">audit index</a>' if self.back else ""
        doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{self.esc(self.title)}</title>'
               f'<style>{CSS}</style></head><body><header><h1>{self.esc(self.title)}</h1>'
               f'<div>Prototype scratch audit (read-only evidence; nothing here changes data){back}</div></header>'
               f'<main>{"".join(self.parts)}</main><script id="data" type="application/json">{data}</script>'
               f'<script>{JS}</script></body></html>')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(doc, encoding="utf-8")
        return len(doc)


def cat_badge(category):
    return f'<span class="cat cat-{category.replace(" ", "-")}">{html.escape(category)}</span>'


def delta_rows(rows_by_kind):
    flat = []
    for kind, causes in rows_by_kind.items():
        for cause, items in causes.items():
            category, _ = explain(cause)
            for r in items:
                flat.append(with_links({"kind": kind, "category": category, "cause": cause,
                                        "character": r.get("character", ""),
                                        "item": r.get("output") or r.get("production") or r.get("card")
                                        or r.get("file", ""),
                                        "producedBy": r.get("recipe", ""), "origin": r.get("origin", "")}))
    return flat


def char_page_name(key):
    return "characters/" + key.replace("/", "__") + ".html"


def v3e_section(p, v3e):
    """The December 14 decisions (v3e): each with its evidence table."""
    if not v3e:
        return
    folds, leaks = load("v3e-pose-folds.json", {}), load("v3e-leaks.json", {})
    negs, proofs = load("v3e-negatives.json", {}), load("v3e-proofs.json", [])
    notes, drift = load("v3e-notes.json", {}), load("drift-rationalization.json", {})
    p.section("v3e", "v3e: December 14 decisions",
              "Each decision is applied to the scratch tree and proven by the run; the tables are the evidence.")
    share, ek = v3e.get("shareWith", {}), v3e.get("evetteKris", {})
    kits = v3e.get("kitsAndScaffolds", {})
    p.h('<table><tr><th>Decision</th><th>Result</th></tr>' + "".join(
        f'<tr><td>{p.esc(a)}</td><td>{p.esc(b)}</td></tr>' for a, b in (
            ("1. Named sharing key is shareWith (\"self\" = owner only)",
             f"{share.get('convertedFilesWithShareWith')} converted files use shareWith; "
             f"{share.get('convertedFilesWithCharacterKey')} use the old 'character' key"),
            ("2. Cards name data/art homes, never scratch paths",
             f"files with tmp/ or prototype-v3 paths: v3d {(leaks.get('v3d') or {}).get('files')} -> v3e "
             f"{(leaks.get('v3e') or {}).get('files')}; {(leaks.get('dataHomes') or {}).get('count')} data homes "
             "read from scratch while the repository file does not exist"),
            ("3. Notes copied verbatim",
             f"rewritten prompts/ archive paths: v3d {((notes.get('v3d') or {}).get('rewrittenArchivePaths'))} -> "
             f"v3e {(notes.get('v3e') or {}).get('rewrittenArchivePaths')}; v3e notes "
             f"{(notes.get('v3e') or {}).get('counts')}"),
            ("4. Evette/Kris rename dropped",
             f"production names kept: {', '.join(ek.get('characterFoldersPresent', []))}"),
            ("5. Pose-variant files folded where exact",
             f"{folds.get('before')} -> {folds.get('after')} files; {len(folds.get('folded', []))} primaries "
             f"rewritten; verification rounds {(folds.get('verification') or {}).get('rounds')} over "
             f"{(folds.get('verification') or {}).get('outputsCompared')} outputs"),
            ("6. Negatives list rule",
             f"{negs.get('convertedToBase')} pieces now write \"{{{{BASE}}}}\"; parity "
             f"{(negs.get('parity') or {}).get('compared')} compared, {(negs.get('parity') or {}).get('mismatches')} "
             f"mismatches; approved card change on {(folds.get('verification') or {}).get('approvedChanges')} "
             "male outputs"),
            ("7. Propagation with zero character-file edits",
             "; ".join(f"{x['proof']}: {'holds' if x['holds'] else 'FAILS'}" for x in proofs)),
            ("8. Kits and scaffolds reconcile", f"{kits.get('v3e')}"),
            ("11. Drift rationalization", f"{len(drift.get('normalised', []))} spellings normalised in "
             f"{len(drift.get('filesEdited', []))} files; {len(drift.get('questions', []))} questions"))) + '</table>')
    p.table("v3e-folded", [{"primary": f["primary"], "variantsRemoved": f["variantsRemoved"], "poses": f["poses"],
                            "posed": f["posed"]} for f in folds.get("folded", [])],
            ["primary", "variantsRemoved", "poses", "posed"],
            summary=f"{cat_badge('Mechanism')}Pose-variant files folded &mdash; "
                    f"{sum(len(f['variantsRemoved']) for f in folds.get('folded', []))}")
    p.table("v3e-unfolded", folds.get("unfolded", []), ["file", "reason"],
            summary=f"{cat_badge('Kept')}Pose-variant files kept, with the reason &mdash; "
                    f"{len(folds.get('unfolded', []))}", open_=True)
    p.table("v3e-leaks", [{"file": r["file"], "paths": r["paths"]} for r in (leaks.get("v3d") or {}).get("samples", [])],
            ["file", "paths"], summary=f"v3d files that leaked scratch paths (sample) &mdash; "
                                       f"{(leaks.get('v3d') or {}).get('files')}")
    p.table("v3e-homes", [{"home": k, "readFrom": v} for k, v in ((leaks.get("dataHomes") or {}).get("map") or {}).items()],
            ["home", "readFrom"], summary=f"data/art homes read from scratch &mdash; "
                                           f"{(leaks.get('dataHomes') or {}).get('count')}")
    p.table("v3e-neg-conv", [{"piece": f} for f in negs.get("convertedFiles", [])], ["piece"],
            summary=f"Pieces whose negatives now start with \"{{{{BASE}}}}\" &mdash; {negs.get('convertedToBase')}")
    ev = ((negs.get("approvedChange") or {}).get("promptEvidence") or {})
    p.table("v3e-neg-approved", [r for r in ev.get("rows", []) if r.get("production")],
            ["character", "production", "hadOverrides", "removedLines", "addedLines", "onlyNegativesChanged"],
            summary=f"{cat_badge('Fix')}Approved change: male ordered crouch prompts &mdash; "
                    f"{ev.get('onlyNegativeLinesChanged')} of {ev.get('productionHadOverrides')} production files with "
                    f"the overrides change only those negative lines ({ev.get('characters')} males reached)", open_=True)
    for name, c in (negs.get("candidates") or {}).items():
        p.table(f"v3e-neg-{name}", c.get("rows", []), list((c.get("rows") or [{}])[0].keys()),
                summary=f"{cat_badge('Candidate')}Negative cleanup candidate (not applied): {p.esc(name)} &mdash; "
                        f"{c.get('count')}")
    p.table("v3e-proofs", [{"proof": x["proof"], "holds": x["holds"], "filesTouched": x["filesTouched"],
                            "detail": {k: v for k, v in x.items() if k not in ("proof", "holds", "filesTouched")}}
                           for x in proofs], ["proof", "holds", "filesTouched", "detail"],
            summary=f"Propagation and single-choice proofs &mdash; {len(proofs)}", open_=True)
    p.table("v3e-drift", drift.get("normalised", []), ["what", "old", "canonical", "count", "promptEffect",
                                                       "eligibilityEffect", "files"],
            summary=f"{cat_badge('Fix')}Drift normalised &mdash; {len(drift.get('normalised', []))}", open_=True)
    p.table("v3e-questions", [{"what": q["what"], "why": q.get("why", ""),
                               "detail": {k: v for k, v in q.items() if k not in ("what", "why")}}
                              for q in drift.get("questions", [])], ["what", "why", "detail"],
            summary=f"{cat_badge('Question')}Drift left as questions (meaning or eligibility could change) &mdash; "
                    f"{len(drift.get('questions', []))}", open_=True)


def build():
    if not A.is_dir():
        raise SystemExit(f"no prototype analysis at {A}; run the chain first")
    rev = git_revision()
    fingerprint = load("input-fingerprint.json", {})
    explained = load("explained-parity.json", {})
    rows_by_kind = load("explained-parity-rows.json")
    prompt = load("prompt-parity.json", {})
    v3c = load("v3c-summary.json", {})
    conversions = load("v3c-scene-conversions.json", [])
    transforms = load("transforms.json", {})
    renames_doc = load("rename-map.json", {"map": []})
    naming = load("naming/summary.json", {})
    report = load("report.json", {})
    diagnostics = load("diagnostics.json", {})
    retire = load("retirement-checks.json", {})
    drift = load("drift-inventory/shared-items.json", [])
    drift_summary = load("drift-inventory/summary.json", {})
    comparison = load("comparison.json", {})
    absorption = load("absorption-preview.json", {})
    scenes = load("scene-table.json", {})
    v3b = load("v3b-summary.json", {})
    v3e = load("v3e-summary.json", {})
    renames = generic_rename()

    if rows_by_kind is None:
        rows_by_kind = {k: {c: x.get("samples", []) for c, x in v["byCause"].items()}
                        for k, v in explained.get("kinds", {}).items()}
        partial = True
    else:
        partial = False

    selections = {}
    for path in sorted((A / "selections").rglob("*.json")):
        key = path.relative_to(A / "selections").with_suffix("").as_posix()
        selections[key] = json.loads(path.read_text(encoding="utf-8"))
    chars = {k: v for k, v in selections.items() if not k.startswith("proposed/")}

    idx = build_indexes(rows_by_kind, conversions, renames_doc.get("map", []), transforms)
    files, key_of = compare_files(renames, idx, chars)
    deltas = delta_rows(rows_by_kind)
    changed_prompts = [with_links(r) for r in prompt.get("all", {}).get("contentDiffers", [])]

    # ------------------------------------------------------------ index page
    p = Page("Art base-set conversion audit (v3e)")
    p.h('<nav>' + " ".join(f'<a href="#{a}">{t}</a>' for a, t in (
        ("overview", "Overview"), ("story", "What happened"), ("v3e", "v3e decisions"), ("deltas", "Output deltas"),
        ("prompts", "Prompt changes"), ("fixes", "Fixes"), ("drift", "Misalignment"), ("scenes", "v3c scenes"),
        ("files", "File review"), ("renames", "Renames"), ("diagnostics", "Diagnostics"),
        ("retire", "Scaffolding"), ("characters", "Characters"), ("evidence", "Evidence files"))) + '</nav>')

    proofs = [
        ("Unexplained output differences", explained.get("unexplained"), explained.get("unexplained") == 0),
        ("Unexplained since v3a", (explained.get("sinceV3a") or {}).get("unexplained"),
         not (explained.get("sinceV3a") or {}).get("unexplained")),
        ("Retained prompts byte-identical", explained.get("identicalRetainedPrompts"), True),
        ("v3c scenes regenerate identically", f"{(v3c.get('sceneRegenerationProof') or {}).get('outputs')} outputs",
         (v3c.get("sceneRegenerationProof") or {}).get("holds")),
        ("scenePicks overlap identity/table", (v3c.get("scenePickOverlaps") or {}).get("identityDefaultOverlaps", 0)
         + (v3c.get("scenePickOverlaps") or {}).get("sceneTableOverlaps", 0),
         (v3c.get("scenePickOverlaps") or {}).get("holds")),
        ("New Angel with identity only gets scenes", "yes" if (v3c.get("newAngelFallbackProof") or {}).get("holds")
         else "no", (v3c.get("newAngelFallbackProof") or {}).get("holds")),
        ("G16 table scenes regenerate identically", (scenes.get("regenerationProof") or {}).get("outputsCompared"),
         (scenes.get("regenerationProof") or {}).get("holds")),
        ("Absorption regenerates identically", (absorption.get("regenerationProof") or {}).get("outputsCompared"),
         (absorption.get("regenerationProof") or {}).get("identical")),
    ] + [(f"{name}", "characterFiles " + str(v.get("characterFiles")), v.get("holds"))
         for name, v in (v3e.get("proofs") or {}).items()]
    status_count = collections.Counter(r["status"] for r in files)
    p.section("overview", "Overview",
              "Scratch-only prototype output compared with production <code>data/</code>. Production data, "
              "workspaces and renders are untouched. Every number below is read from the run's own reports.")
    p.h(f'<p>Scratch: <code>{p.esc(OUT)}</code><br>Revision: <code>{p.esc(rev)}</code> &middot; '
        f'input fingerprint <code>{p.esc(str(fingerprint.get("sha256", ""))[:16])}</code> '
        f'({fingerprint.get("files", "?")} files) &middot; generated '
        f'{datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}</p>')
    if partial:
        p.h('<p class="warn">This run predates v3d: delta tables show recorded samples only. '
            'Re-run the chain for full rows.</p>')
    p.h('<div class="cards">' + "".join(
        f'<div class="card"><b>{p.esc(v)}</b>{p.esc(t)}</div>' for t, v in (
            ("production outputs", naming.get("productionOutputs")), ("prototype outputs", naming.get("v2Outputs")),
            ("unchanged output names", naming.get("unchangedNames")),
            ("production set files", sum(1 for r in files if r["path"])),
            ("files still a character's own", status_count["kept"] + status_count["edited"]),
            ("files now shared/table/removed", status_count["shared"] + status_count["converted"]
             + status_count["removed"]),
            ("new recipe/home files", status_count["added"]))) + '</div>')
    p.h('<h3>Acceptance proofs</h3><table><tr><th>Check</th><th>Value</th><th>Result</th></tr>' + "".join(
        f'<tr><td>{p.esc(t)}</td><td>{p.esc(v)}</td><td class="{"ok" if ok else "bad"}">'
        f'{"holds" if ok else "FAILS"}</td></tr>' for t, v, ok in proofs) + '</table>')
    if report.get("acceptance"):
        p.h('<details><summary>Behaviours proven by the prototype run '
            f'({len(report["acceptance"])})</summary><ul>'
            + "".join(f'<li>{p.esc(x)}</li>' for x in report["acceptance"]) + '</ul></details>')
    phases = (comparison.get("sourceFilesByPhase") or {})
    if phases.get("production") and phases.get("pipelineV2"):
        cols = list(phases["production"])
        p.h('<h3>Source files by phase (hand-maintained JSON)</h3><table><tr><th></th>'
            + "".join(f'<th>{p.esc(c)}</th>' for c in cols) + '<th>total</th></tr>'
            + "".join(f'<tr><td>{p.esc(n)}</td>' + "".join(f'<td>{phases[k].get(c, 0)}</td>' for c in cols)
                      + f'<td>{sum(phases[k].values())}</td></tr>'
                      for n, k in (("production", "production"), ("prototype", "pipelineV2"))) + '</table>')

    # what happened, in order
    xp = explained.get("kinds", {})

    def total(kind, needle=""):
        return sum(v["count"] for c, v in xp.get(kind, {}).get("byCause", {}).items() if needle in c)
    celestial = transforms.get("celestialReduction") or {}
    steps = [
        ("Base set and set recipes replace per-character copies",
         f"{total('moved', 'v2 conversion')} retained outputs are now produced by one shared recipe.",
         "Mechanism"),
        ("Trait reach", f"{total('added', 'trait reach')} outputs reach characters that never had them, because "
         "the recipe lives once and every fitting character receives it.", "Intended reach"),
        ("Pose and item catalogs", f"{total('added', 'pose catalog') + total('added', 'catalog expansion')} "
         "outputs come from declaring poses and items once.", "Intended reach"),
        ("Outfit audience", f"{total('added', 'outfit audience')} outfit outputs now reach males; "
         f"{(v3b.get('femaleTags') or {}).get('taggedItems', 0)} female-only items were tagged female.", "Fix"),
        ("Sex-split defaults", f"{total('changed', 'sex-split')} male prompts change one line (feet) because "
         "female-coded defaults now apply to females only.", "Fix"),
        ("Class settled", f"{total('removed', 'class settled')} per-character class-armour copies replaced by "
         "the class recipe.", "Fix"),
        ("Honest names", f"{total('added', 'honest fallback')} outputs renamed to the stiletto-pumps fallback they "
         "actually show.", "Fix"),
        ("Celestial reduction", f"{len(celestial.get('retired', []))} per-Sister wrappers became "
         f"{len(celestial.get('frames', {}))} shared frames read with each Sister's design file.", "Mechanism"),
        ("G16 table scenes", f"{scenes.get('filesConverted', 0)} domain/duty/quiet/craft scene files replaced by "
         "set recipes that look rows up by element, class or alignment rank.", "Mechanism"),
        ("Absorption", f"{absorption.get('entriesAbsorbed', 0)} exact repeats of the Angel set default removed "
         f"from character files ({absorption.get('filesRemoved', 0)} files became empty and were removed).",
         "Mechanism"),
        ("v3c scenes", f"{len(conversions)} celebration/realm/haunt files converted to table recipes; differences "
         f"kept as {sum((v3c.get('sceneConversion') or {}).get('pickValues', {}).values())} scenePicks values in "
         "each character's _hero.json.", "Mechanism"),
        ("v3e: decisions of December 14", f"shareWith key; {(v3e.get('leakedScratchPaths') or {}).get('v3d')} -> "
         f"{(v3e.get('leakedScratchPaths') or {}).get('v3e')} files with scratch paths; "
         f"{(v3e.get('poseFiles') or {}).get('foldedFiles', 0)} pose-variant files folded "
         f"({(v3e.get('poseFiles') or {}).get('before')} -> {(v3e.get('poseFiles') or {}).get('after')}); "
         f"{total('changed', 'approved negative cleanup')} prompts follow the approved crouch negative cleanup; "
         "Evette/Kris rename dropped.", "Fix"),
    ]
    p.section("story", "What happened, step by step",
              "Each step names the decision it applies; the delta tables below list every affected output.")
    p.h('<table><tr><th>Step</th><th>Effect</th><th>Kind</th></tr>' + "".join(
        f'<tr><td>{p.esc(s)}</td><td>{p.esc(e)}</td><td>{cat_badge(c)}</td></tr>' for s, e, c in steps)
        + '</table>')

    v3e_section(p, v3e)

    # deltas by kind and cause
    p.section("deltas", "Output deltas against production",
              "Every output that is new, gone, produced by another file, absorbed or changed, grouped by its "
              "recorded cause. Open a cause to see every row; use the filter to search.")
    for kind in ("added", "removed", "moved", "absorbed", "changed"):
        causes = rows_by_kind.get(kind, {})
        if not causes:
            continue
        p.h(f'<h3>{kind} ({sum(len(v) for v in causes.values())})</h3>')
        for i, (cause, items) in enumerate(sorted(causes.items(), key=lambda x: -len(x[1]))):
            category, text = explain(cause)
            rows = [r for r in deltas if r["kind"] == kind and r["cause"] == cause]
            p.table(f"d-{kind}-{i}", rows, ["character", "item", "producedBy", "origin"],
                    summary=f'{cat_badge(category)}{p.esc(cause)} &mdash; {len(items)}',
                    intro=f'<p class="explain">{p.esc(text)}</p>')
    since = (explained.get("sinceV3a") or {}).get("byKind") or {}
    if since:
        p.h('<h3>Changes since the accepted v3a build</h3><table><tr><th>Kind</th><th>Cause</th><th>Count</th>'
            '<th>Why</th></tr>' + "".join(
                f'<tr><td>{p.esc(k)}</td><td>{p.esc(c)}</td><td>{v["count"]}</td><td>{p.esc(explain(c)[1])}</td></tr>'
                for k, cs in since.items() for c, v in cs.items()) + '</table>')

    # prompt changes
    p.section("prompts", f"Prompt text changes ({len(changed_prompts)})",
              f"{prompt.get('counts', {}).get('identical', 0)} retained prompts are byte-identical. These are the "
              "retained outputs whose prompt text differs, with the removed (red) and added (green) lines.")
    for r in changed_prompts:
        r["diff"] = [f"- {x}" for x in r.get("removed", [])] + [f"+ {x}" for x in r.get("added", [])]
    p.table("prompts", changed_prompts, ["card", "cause", "fields", "diff"], summary="Show all changed prompts",
            page=50)

    # fixes
    p.section("fixes", "Misalignments found and fixed",
              "Places where production was inconsistent or wrong and the conversion corrected it. Each links to "
              "its evidence.")
    fixes = [
        ("Female-coded base defaults applied to males", transforms.get("sexSplitDefaults", []),
         ["defaults", "movedToFemale", "maleProposedDefault"]),
        ("Outfit folders gated every outfit to females", (transforms.get("outfitAudience") or {})
         .get("folderGatesRemoved", []), ["defaults", "sex"]),
        ("Female-only items now tagged female", [r for r in (transforms.get("v3b") or {}).get("femaleTags", {})
         .get("items", []) if str(r.get("decision", "")).startswith("tagged")],
         ["item", "piece", "recipe", "decision"]),
        ("Generic heels disguised as signature heels", transforms.get("heelsSplit", []),
         ["workflow", "fallbackOutput", "own", "fallback"]),
        ("Class armour copied per character", [{"production": x} for x in transforms.get("classSettled", [])],
         ["production"]),
        ("Celestial wrappers copied per Sister", [{"retired": x} for x in celestial.get("retired", [])],
         ["retired"]),
        ("Test experiments living in the generic heroes", transforms.get("movedToTest", []), ["from", "to"]),
        ("Workflows named after the wrong art", transforms.get("renamed", []), ["from", "to"]),
        ("Base videos that only worked with a same-named scene", v3b.get("baseVideoRetirement", []),
         ["retired", "setFramesInlined"]),
        ("Drakn Bound piece folders not matching the slug",
         [e for e in renames_doc.get("map", []) if "Drakn Bound" in e["cause"]], ["from", "to"]),
        ("Missing traits now explicit (identity overlays)", transforms.get("identityOverlays", []),
         ["character", "source", "added"]),
    ]
    for i, (title, rows, cols) in enumerate(fixes):
        p.table(f"fix-{i}", [with_links(r) for r in rows], cols,
                summary=f'{cat_badge("Fix")}{p.esc(title)} &mdash; {len(rows)}')

    # drift kept for phase 2
    p.section("drift", "Misalignment detected and kept (Phase 2 candidates)",
              "Phase 1 changes the mechanism, not the content, so differing copies of a shared item stay as each "
              "character's own file and are listed here for Phase 2. <b>uniform</b>: every copy identical; "
              "<b>majorityWithOutliers</b>: most agree, a few differ; <b>wordingOnly</b>: only descriptive text "
              "differs; <b>noStandard</b>: no majority version.")
    p.h('<div class="cards">' + "".join(
        f'<div class="card"><b>{sum(v.get(s, 0) for v in (drift_summary.get("sharedByPhase") or {}).values())}'
        f'</b>{s}</div>' for s in ("uniform", "majorityWithOutliers", "wordingOnly", "noStandard")) + '</div>')
    drift_rows = [{"status": d["status"], "area": d["area"], "folder": d["folder"], "item": d["stem"],
                   "characters": d["characters"], "variants": d["variants"],
                   "outliers": "; ".join(f'{len(o["characters"])} differ in {", ".join(o["differs"])}'
                                         + (" (descriptive only)" if o.get("descriptiveOnly") else "")
                                         for o in d.get("outliers", [])),
                   "outlierCharacters": ", ".join(c for o in d.get("outliers", []) for c in o["characters"])}
                  for d in drift if d["status"] != "uniform"]
    p.table("drift", drift_rows, ["status", "area", "folder", "item", "characters", "variants", "outliers",
                                  "outlierCharacters"], summary=f"Shared items with differing copies "
                                                                 f"({len(drift_rows)})")
    phase2 = load("phase2-candidates.json", {})
    if phase2:
        p.h('<details><summary>Phase 2 candidate summary</summary><pre>'
            + p.esc(json.dumps({k: (v if not isinstance(v, (list, dict)) or len(json.dumps(v)) < 600
                                    else f"{len(v)} entries (see phase2-candidates.json)")
                                for k, v in phase2.items()}, indent=1)) + '</pre></details>')

    # v3c scene conversions
    p.section("scenes", f"v3c scene conversions ({len(conversions)})",
              "Each row is a character scene file that was removed and is now produced by the set table recipe. "
              "The pick column is everything that was specific to that character, stored once in _hero.json. "
              "'identical' means the output id and full card regenerated exactly.")
    scene_rows = [with_links({"character": c["character"], "section": c["section"], "row": c["row"],
                              "regenerated": c["regenerated"], "removedFile": "data/" + c["removedFile"],
                              "recipe": c["recipe"], "pick": c["pick"], "before": c["before"]})
                  for c in conversions]
    p.table("scenes", scene_rows, ["character", "section", "row", "regenerated", "removedFile", "recipe", "pick",
                                   "before"], summary="Show conversions", page=40)

    # whole-tree file review
    p.section("files", "File-by-file review",
              "Every JSON file under the base sets, sets and settings in production compared with the scratch "
              "result. Links open the production file and its scratch counterpart; changed files show a diff.")
    p.h('<div class="cards">' + "".join(f'<div class="card"><b>{n}</b>{s}</div>'
                                        for s, n in sorted(status_count.items())) + '</div>')
    for status in ("added", "edited", "merged", "renamed", "converted", "shared", "removed", "kept", "out of scope"):
        rows = [r for r in files if r["status"] == status]
        if rows:
            p.table(f"files-{status}", rows, ["character", "path", "after", "why", "diff"],
                    summary=f"{status} ({len(rows)})", page=60)

    # renames
    rmap = [with_links(dict(r, category=explain(r["cause"])[0])) for r in renames_doc.get("map", [])]
    p.section("renames", f"Rename map ({len(rmap)})",
              "Outputs whose name or location changes; deploy will need this map to move existing files.")
    p.table("renames", rmap, ["category", "cause", "from", "to"], summary="Show renames")

    # diagnostics
    p.section("diagnostics", "Diagnostics", "Warnings and information the generator reports.")
    diag_rows = [{"severity": c["severity"], "cause": c["cause"], "count": c["count"],
                  "characters": c.get("characters"), "samples": c.get("samples", [])[:5]}
                 for c in diagnostics.get("causes", [])]
    p.table("diag", diag_rows, ["severity", "cause", "count", "characters", "samples"])

    # scaffolding retirement
    p.section("retire", "Scaffolding retirement inventory",
              "What Phase 1 removes or updates. Inventory only; nothing is changed by this audit.")
    inv = (retire.get("scaffoldInventory") or {}).get("filesByKind", {})
    p.table("retire-inv", [{"kind": k, "file": f, "_href": {"file": file_uri(f)} if file_uri(f) else {}}
                           for k, fs in inv.items() for f in fs], ["kind", "file"],
            summary=f"Scaffold files and references ({sum(len(v) for v in inv.values())})")
    kit = retire.get("kitValues") or {}
    p.table("retire-kit", kit.get("staleValues", []), list((kit.get("staleValues") or [{}])[0].keys()),
            summary=f"Kit values no converted recipe carries ({kit.get('stale', 0)} of {kit.get('values', 0)})")
    pol = retire.get("customPolicies") or {}
    p.table("retire-pol", [with_links(r) for r in pol.get("unused", [])],
            list((pol.get("unused") or [{}])[0].keys()),
            summary=f"Custom policies no converted output uses ({pol.get('unusedCount', 0)} of "
                    f"{pol.get('policies', 0)})")

    # characters
    by_char = collections.defaultdict(collections.Counter)
    for r in deltas:
        if r["character"]:
            by_char[r["character"]][r["kind"]] += 1
    file_by_char = collections.defaultdict(collections.Counter)
    for r in files:
        if r["character"]:
            file_by_char[r["character"]][r["status"]] += 1
    char_rows = []
    for key, s in sorted(selections.items()):
        info = s.get("character", {})
        origins = collections.Counter(x["origin"] for x in s.get("selected", []))
        fc = file_by_char.get(key, collections.Counter())
        char_rows.append({
            "character": key, "_href": {"character": char_page_name(key)},
            "sex": info.get("traits", {}).get("sex", ""), "element": info.get("traits", {}).get("element", ""),
            "class": info.get("traits", {}).get("class", ""), "outputs": len(s.get("selected", [])),
            "fromBase": origins["base"], "fromSet": origins["set"], "ownRecipe": origins["local"],
            "filesBefore": sum(v for k, v in fc.items() if k != "added"),
            "ownFilesNow": fc["kept"] + fc["edited"] + fc["renamed"],
            "added": by_char[key]["added"], "removed": by_char[key]["removed"],
            "changedPrompts": sum(1 for r in changed_prompts if card_character(r["card"], renames) == key),
            "warnings": sum(v for k, v in s.get("diagnosticsByCause", {}).items() if k.startswith("WARNING"))})
    p.section("characters", "Characters",
              "Open a character for their own page: every output with the recipe that produces it, their files "
              "before and after, scene picks, deltas and diagnostics.")
    p.table("chars", char_rows, ["character", "sex", "element", "class", "outputs", "fromBase", "fromSet",
                                 "ownRecipe", "filesBefore", "ownFilesNow", "added", "removed", "changedPrompts",
                                 "warnings"], page=200)

    # evidence files
    p.section("evidence", "Evidence files", "The machine-readable reports this page was built from.")
    ev = [{"file": str(x.relative_to(ROOT).as_posix()), "_href": {"file": x.resolve().as_uri()},
           "kb": round(x.stat().st_size / 1024, 1)}
          for x in sorted(A.glob("*.json")) + sorted((A / "drift-inventory").glob("*.json"))
          + sorted((A / "naming").glob("*.json"))]
    ev += [{"file": str((OUT / d).relative_to(ROOT).as_posix()) + "/", "_href": {"file": (OUT / d).resolve().as_uri()},
            "kb": ""} for d in ("art/_base_sets", "art/_sets", "animation/_base_sets", "animation/_sets")]
    p.table("evidence", ev, ["file", "kb"], page=200)
    size = p.render(AUDIT / "index.html")

    # ------------------------------------------------------------ character pages
    pages = 0
    for key, s in selections.items():
        char_page(key, s, deltas, changed_prompts, conversions, files, renames)
        pages += 1
    summary = {"index": str((AUDIT / "index.html").relative_to(ROOT).as_posix()), "indexBytes": size,
               "characterPages": pages, "deltaRows": len(deltas), "fileRows": len(files),
               "fileStatus": dict(status_count), "changedPrompts": len(changed_prompts),
               "sceneConversions": len(conversions), "partialRows": partial,
               "indexSha256": hashlib.sha256((AUDIT / "index.html").read_bytes()).hexdigest()}
    (AUDIT / "audit-summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return summary


def card_character(card, renames):
    for area in ("data/art/_sets/", "data/animation/_sets/"):
        if card.startswith(area):
            inner = card[len(area):]
            for old, new in renames.items():
                if inner.startswith(old + "/"):
                    return new
            parts = inner.split("/")
            return "/".join(parts[:3] if parts[1] in ("female", "male") else parts[:2])
    return ""


def char_page(key, s, deltas, changed_prompts, conversions, files, renames):
    info = s.get("character", {})
    p = Page(f"Audit: {key}", back="../index.html")
    traits = info.get("traits", {})
    prov = info.get("provenance", {})
    p.h('<table><tr><th>Trait</th><th>Value</th><th>From</th></tr>' + "".join(
        f'<tr><td>{p.esc(t)}</td><td>{p.esc(v)}</td><td class="muted">{p.esc(prov.get(t, ""))}</td></tr>'
        for t, v in traits.items()) + '</table>')
    links = [("identity", info.get("identity")), ("hero pieces", (s.get("selected") or [{}])[0].get("heroDir")),
             ("card", info.get("card")), ("_hero.json (scratch)",
                                          str((OUT / "art/_sets" / key / "_hero.json").relative_to(ROOT).as_posix()))]
    p.h("<p>" + " &middot; ".join(
        f'{p.esc(n)}: <a href="{u}">{p.esc(v)}</a>' if (u := any_uri(v)) else
        f'{p.esc(n)}: <span class="muted">{p.esc(v or "none")}</span>' for n, v in links) + "</p>")
    hero = OUT / "art/_sets" / key / "_hero.json"
    if hero.is_file():
        p.h('<details open><summary>_hero.json (this character\'s single home for set choices and scenePicks)'
            f'</summary><pre>{p.esc(hero.read_text(encoding="utf-8"))}</pre></details>')

    selected = s.get("selected", [])
    origins = collections.Counter(x["origin"] for x in selected)
    p.section("outputs", f"Outputs ({len(selected)})",
              "Every output this character receives and the recipe file that produces it. <b>base</b>: base set; "
              "<b>set</b>: set recipe; <b>local</b>: the character's own file; <b>shared</b>: borrowed.")
    p.h('<div class="cards">' + "".join(f'<div class="card"><b>{v}</b>{p.esc(k)}</div>'
                                        for k, v in sorted(origins.items())) + '</div>')
    p.table("outputs", [with_links({"output": x["output"], "id": x["id"], "origin": x["origin"],
                                    "recipe": x["recipe"], "warnings": x.get("warnings") or "",
                                    "errors": x.get("errors") or ""}) for x in selected],
            ["output", "id", "origin", "recipe", "warnings", "errors"], page=200)
    excluded = s.get("excludedReasons") or {}
    if excluded or s.get("notApplicableVideos"):
        p.h('<details><summary>Not selected and why</summary><pre>' + p.esc(json.dumps(
            {"excludedReasons": excluded, "notApplicableVideos": s.get("notApplicableVideos")}, indent=1))
            + '</pre></details>')

    mine = [r for r in files if r["character"] == key]
    p.section("files", f"Files before and after ({len(mine)})",
              "This character's production files and what became of each; new files written for them are listed "
              "as added.")
    for status in ("added", "edited", "merged", "renamed", "converted", "shared", "removed", "kept", "out of scope"):
        rows = [r for r in mine if r["status"] == status]
        if rows:
            p.table(f"f-{status}", rows, ["path", "after", "why", "diff"], summary=f"{status} ({len(rows)})",
                    open_=status in ("edited", "converted"), page=60)

    conv = [c for c in conversions if c["character"] == key]
    if conv:
        p.section("scenes", f"v3c scene conversions ({len(conv)})",
                  "Removed scene files, the recipe that now produces them and what was kept as picks.")
        p.table("conv", [with_links({"section": c["section"], "row": c["row"], "regenerated": c["regenerated"],
                                     "removedFile": "data/" + c["removedFile"], "recipe": c["recipe"],
                                     "pick": c["pick"], "before": c["before"]}) for c in conv],
                ["section", "row", "regenerated", "removedFile", "recipe", "pick", "before"])

    prompts = [r for r in changed_prompts if card_character(r["card"], renames) == key]
    if prompts:
        p.section("prompts", f"Prompt text changes ({len(prompts)})")
        p.table("prompts", prompts, ["card", "cause", "diff"], page=50)

    mine_d = [r for r in deltas if r["character"] == key]
    p.section("deltas", f"Output deltas ({len(mine_d)})", "Grouped by recorded cause.")
    groups = collections.defaultdict(list)
    for r in mine_d:
        groups[(r["kind"], r["cause"])].append(r)
    for i, ((kind, cause), rows) in enumerate(sorted(groups.items(), key=lambda x: (x[0][0], -len(x[1])))):
        category, text = explain(cause)
        p.table(f"d{i}", rows, ["item", "producedBy", "origin"],
                summary=f'{p.esc(kind)}: {cat_badge(category)}{p.esc(cause)} &mdash; {len(rows)}',
                intro=f'<p class="explain">{p.esc(text)}</p>')
    diags = s.get("diagnosticsByCause") or {}
    if diags:
        p.section("diagnostics", "Diagnostics")
        p.h('<table>' + "".join(f'<tr><td>{p.esc(k)}</td><td>{v}</td></tr>' for k, v in diags.items()) + '</table>')
    p.render(AUDIT / char_page_name(key))


if __name__ == "__main__":
    result = build()
    print(json.dumps(result, indent=1))
