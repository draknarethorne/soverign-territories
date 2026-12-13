"""v3b retirement checks (G15), read-only: what the scaffolds and kits still hold that Phase 1 must account for.

(a) kit-value accounting: every value in data/art/_kits is found in the identity, in the converted tree (literal
    or {HERO_DIR}/{hero}-templated, or reached through an item family folder), or listed as stale with a reason.
(b) custom policy pieces in data/art/policies/custom that no converted selection references.
(c) hero pieces the scaffolds wrote stay as data (count; detected by the scaffolds' own note markers: inferred).
(d) inventory of scaffold references Phase 1 must remove (scaffold_*.py, bin\\scaffold-*.cmd, check_kits,
    help/menu entries, tests). Inventory only: nothing is changed.
"""
import collections
import json
import pathlib
import re

import traits_model as tm
import v3_heroes as v3h

ROOT = tm.ROOT
KIT_FIELDS = ("hero", "group", "slug", "element", "class", "alignmentRank", "rotation", "identity", "library",
              "underlayers", "clothing", "armor", "motions", "heels", "signature", "scene", "showcase")
STALE_REASON = {
    "rotation": "scaffold rotation offset: its picks are recorded in the converted recipes and scenePicks",
    "library": "scaffold switch (write the library or not): set membership and reach replace it",
}
SCAFFOLD_MARKERS = ("Signature item of ",)


def jload(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def tree_strings(out):
    """Every string value in the converted tree (art, animation, settings) and the item family folders."""
    strings, families = set(), set()

    def walk(v):
        if isinstance(v, str):
            strings.add(v)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
    for area in ("art", "animation"):
        for p in (out / area).rglob("*.json"):
            obj = jload(p)
            walk(obj)
            spec = obj.get("items") if isinstance(obj, dict) else None
            for pat in ([spec] if isinstance(spec, str) else spec or []):
                families.add(pat.rstrip("/*"))
    return strings, families


def kit_paths(value):
    return value.startswith(("wardrobe/", "heroes/", "backgrounds/", "motion/", "effects/", "realms/", "pets/",
                             "themes/", "data/art/"))


def find_path(value, key, strings, families, identity_text):
    rel = value if value.startswith("data/") else f"data/art/{value}"
    rel = rel if rel.endswith(".json") else rel + ".json"
    slug = key.rsplit("/", 1)[1]
    if rel in strings:
        return "converted tree"
    hero_dir = None
    m = re.match(rf"^(data/art/heroes/.+?/{re.escape(slug)})/(.+)$", rel)
    if m:
        hero_dir = m.group(1)
        tail = m.group(2)
        for form in ("{HERO_DIR}/" + tail, "{HERO_DIR}/" + tail.replace(slug, "{hero}")):
            if form in strings:
                return "converted tree ({HERO_DIR} template)"
    if rel in identity_text:
        return "identity"
    if str(pathlib.PurePosixPath(rel).parent) in families:
        return "converted tree (item family folder)"
    if not (ROOT / rel).exists():
        return None, "kit names a piece that does not exist in data"
    return None, ("hero piece no converted recipe names (scaffold pick list only)" if hero_dir
                  else "library piece no converted recipe names (scaffold pick list only)")


def kit_accounting(out, chars):
    strings, families = tree_strings(out)
    by_slug = {k.rsplit("/", 1)[1]: k for k, h in chars.items() if not h.get("proposalOnly")}
    rows, counts = [], collections.Counter()
    kits = sorted((ROOT / "data/art/_kits").rglob("*.json"))
    for kp in kits:
        kit = jload(kp)
        key = by_slug.get(kit.get("slug"))
        h = chars.get(key, {})
        ident = h.get("identity") or kit.get("identity")
        identity_text = (ROOT / ident).read_text(encoding="utf-8-sig") if ident and (ROOT / ident).is_file() else ""
        profile = json.loads(identity_text).get("profile", {}) if identity_text else {}
        traits = h.get("traits", {})

        def account(field, value, where):
            if isinstance(value, bool) or field in STALE_REASON:
                res = (None, STALE_REASON.get(field, "scaffold switch"))
            elif field in ("hero",):
                res = "identity" if str(value) in identity_text else (None, "name not in the identity")
            elif field in ("group", "slug"):
                res = "converted tree (character directory)" if key and str(value) in key.split("/") \
                    else (None, "no converted character with this " + field)
            elif field == "identity":
                overlay = json.loads(identity_text).get("prototypeOverlay", {}) if identity_text else {}
                res = "converted tree (_hero.json)" if value in (h.get("identity"), overlay.get("source")) \
                    else (None, "identity differs from the converted character's")
            elif field in ("element", "class", "alignmentRank"):
                res = "identity" if profile.get(field) == value or traits.get(field) == value \
                    else (None, f"kit {field} differs from the identity")
            elif field == "motions" and value == "all":
                res = "converted tree (poses: all)"
            elif isinstance(value, str) and kit_paths(value) and " " not in value:
                res = find_path(value, key or "x/x", strings, families, identity_text)
            elif isinstance(value, str):
                res = "converted tree" if value in strings else (None, "text no converted recipe carries")
            else:
                res = (None, "unrecognised value")
            found = res if isinstance(res, str) else None
            counts[(field, found or "stale")] += 1
            if not found:
                rows.append({"kit": v3h.rel_root(kp), "field": field, "where": where, "value": value,
                             "reason": res[1]})

        for field, value in kit.items():
            if isinstance(value, list):
                for i, v in enumerate(value):
                    if isinstance(v, dict):
                        for c, cv in (v.get("components") or {}).items():
                            account(field, cv, f"{field}[{i}].components.{c}")
                        if v.get("name"):
                            account(field, v["name"], f"{field}[{i}].name")
                    else:
                        account(field, v, f"{field}[{i}]")
            elif isinstance(value, dict):
                for c, cv in value.items():
                    account(field, cv, f"{field}.{c}")
            else:
                account(field, value, field)
    by_field = collections.defaultdict(dict)
    for (field, where), n in counts.items():
        by_field[field][where] = n
    return {"kits": len(kits), "values": sum(counts.values()),
            "found": sum(n for (f, w), n in counts.items() if w != "stale"),
            "stale": sum(n for (f, w), n in counts.items() if w == "stale"),
            "byField": dict(by_field),
            "staleByReason": dict(collections.Counter(r["reason"] for r in rows)),
            "staleValues": rows}


def unused_custom_policies(manifest):
    used = set()

    def walk(v):
        if isinstance(v, str) and v.startswith("data/art/policies/custom/"):
            used.add(v)
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
    for outs in manifest.values():
        for v in outs.values():
            walk(v["card"])
    policies = sorted(v3h.rel_root(p) for p in (ROOT / "data/art/policies/custom").glob("*.json"))
    production = set()
    for area in ("art", "animation"):
        for p in (ROOT / "data" / area / "_sets").rglob("*.json"):
            production |= set(re.findall(r"data/art/policies/custom/[a-z0-9-]+\.json", p.read_text(encoding="utf-8-sig")))
    unused = [p for p in policies if p not in used]
    return {"policies": len(policies), "referencedByConvertedSelections": len(used & set(policies)),
            "referencedByProductionRecipes": len(production & set(policies)),
            "unused": [{"policy": p, "usedInProduction": p in production} for p in unused],
            "unusedCount": len(unused)}


def scaffold_hero_pieces():
    rows = collections.Counter()
    for p in (ROOT / "data/art/heroes").rglob("*.json"):
        notes = str(jload(p).get("notes", "")) if p.parent.name != "heroes" else ""
        if any(notes.startswith(m) for m in SCAFFOLD_MARKERS):
            rows[v3h.rel_root(p).split("/")[3]] += 1
    return {"count": sum(rows.values()), "bySet": dict(rows), "staysAsData": True,
            "detection": "inferred from the scaffolds' own note markers " + ", ".join(SCAFFOLD_MARKERS)}


def scaffold_inventory():
    pattern = re.compile(r"scaffold[_-][a-z_-]+|check_kits|_kits\b|check_scene_recipes")
    rows = collections.defaultdict(lambda: collections.Counter())
    roots = ["tools", "bin", ".github", "docs", "tests"]
    skip = ("__pycache__", "/tmp/", "node_modules")
    for r in roots:
        base = ROOT / r
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if not p.is_file() or p.suffix.lower() not in (".py", ".cmd", ".bat", ".ps1", ".md", ".json", ".yml",
                                                             ".yaml", ".txt", ".psm1", ".psd1"):
                continue
            rel = v3h.rel_root(p)
            if any(s in "/" + rel for s in skip):
                continue
            if re.match(r"scaffold[_-].*\.(py|cmd)$", p.name):
                rows[rel]["(file name)"] += 0  # listed by its name even when its text names no scaffold
            try:
                text = p.read_text(encoding="utf-8-sig")
            except (UnicodeDecodeError, OSError):
                continue
            for hit in pattern.findall(text):
                rows[rel][hit] += 1
    files = {k: dict(v) for k, v in sorted(rows.items())}

    def kind(rel):
        name = rel.rsplit("/", 1)[1]
        if re.match(r"scaffold_.*\.py$", name) and "test" not in name:
            return "scaffold script"
        if re.match(r"scaffold-.*\.cmd$", name):
            return "bin launcher"
        if "test" in name:
            return "test"
        if rel.startswith("docs/"):
            return "doc mention (update, not remove)"
        if rel.startswith("bin/") or "menu" in name or "help" in name:
            return "help/menu entry"
        return "tool reference (check_kits, validators, layout)"
    by_kind = collections.defaultdict(list)
    for rel in files:
        by_kind[kind(rel)].append(rel)
    return {"files": len(files), "byKind": {k: len(v) for k, v in by_kind.items()},
            "filesByKind": dict(by_kind), "references": files,
            "note": "inventory only; Phase 1 removes or updates these (nothing changed here)"}


def report(out, chars, manifest):
    return {"kitValues": kit_accounting(out, chars), "customPolicies": unused_custom_policies(manifest),
            "scaffoldHeroPieces": scaffold_hero_pieces(), "scaffoldInventory": scaffold_inventory()}
