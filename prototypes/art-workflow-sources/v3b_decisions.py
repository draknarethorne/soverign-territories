"""v3b: the user's decisions on the v3a open questions, applied to the scratch candidate tree only.

Disposable prototype code: reads repository data, never writes data/. Scratch overlays live under
out_pipeline/_overlays and are reloaded by --check.

- Female tags (scratch tag overlay): untagged, female-looking outfit items get `female`; listed in a preview.
- Drakn Bound hero piece folders renamed to their slugs through the rename map (scratch): recipes use {HERO_DIR};
  until data moves, a pending-rename alias maps the new path back to the production file for rendering.
- Base video retirement: video-domain, video-elegant-casting and video-battle leave the human base set.
- Celestial notes: the per-Sister plate-armor notes dropped from the shared frame move into each Sister's
  celestial-design.json (proposed copies in scratch; prompts read only the design file's `vars`).
"""
import collections
import json
import pathlib
import re

import items
import traits_model as tm
import v3_heroes as v3h

ROOT = tm.ROOT
OVERLAY_DIR = "_overlays"
TAG_OVERLAY = {}       # piece path -> extra tags (scratch only)
PENDING = {}           # new hero-piece path -> production path (Bound folder renames not yet made in data)
BOUND = "data/art/heroes/drakn-bound"
RETIRED_BASE_VIDEOS = ("character/video-domain.json", "glamour/video-elegant-casting.json", "story/video-battle.json")
# Untagged outfit items judged female-looking by name (prototype judgment; listed for review in the preview).
FEMALE_LOOKING = {
    "bikini-strap-evening-gown": "gown", "ethereal-sheer-gown": "gown", "gown": "gown reference",
    "gown-replace": "gown reference", "gown-source-fabric-and-colors": "gown reference",
    "halter": "halter dress reference", "halter-source-fabric-and-colors": "halter dress reference",
    "bodice-and-skirt": "bodice and skirt", "lace-trimmed-peignoir": "peignoir",
    "priestess-vestment-robe": "priestess vestment", "studio-metallic-two-piece": "bikini two-piece",
    "studio-pastel-panel-two-piece": "bikini two-piece", "studio-two-piece": "bikini two-piece",
    "studio-one-piece": "one-piece swimsuit", "one-piece": "one-piece swimsuit reference",
    "two-piece-source-fabric-and-colors": "two-piece reference", "silk": "silk two-piece reference",
    "silk-kiss": "silk two-piece reference", "covered": "celestial covered ensemble (siblings are female-only)",
}
SEX_TAGS = {"male", "female", "unisex"}


def jload(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def posix(path):
    return str(path).replace("\\", "/")


# ---------- overlays (persisted so --check sees the same tree) ----------

def overlay_file(out, name):
    return out / OVERLAY_DIR / f"{name}.json"


def load_overlays(out):
    TAG_OVERLAY.clear()
    PENDING.clear()
    if overlay_file(out, "item-tags").exists():
        TAG_OVERLAY.update({k: set(v) for k, v in jload(overlay_file(out, "item-tags"))["tags"].items()})
    if overlay_file(out, "pending-renames").exists():
        saved = jload(overlay_file(out, "pending-renames"))
        PENDING.update(saved["newToProduction"])
        v3h.PENDING_DIR_RENAMES.update(saved["folders"])


def install(out):
    """Tag overlay inside items.item_tags (used by item families and recipe gates); load persisted overlays."""
    load_overlays(out)
    v3h.register_scratch_homes(out)  # v3e: --check sees the same data/art homes as the build
    if getattr(items.item_tags, "v3b_overlay", False):
        return
    original = items.item_tags

    def item_tags(path):
        return original(path) | TAG_OVERLAY.get(posix(path), set())

    item_tags.v3b_overlay = True
    items.item_tags = item_tags


def pending_alias(card):
    """Rendering view of a card while a decided hero-piece move is not yet made in data.

    v3e: also the scratch view of shared pieces whose data/art home exists only in scratch."""
    card = v3h.scratch_view(card)
    if not PENDING:
        return card
    text = json.dumps(card, ensure_ascii=False)
    hit = False
    for new, old in PENDING.items():
        if new in text:
            text, hit = text.replace(new, old), True
    return json.loads(text) if hit else card


# ---------- 1a. female tags ----------

def outfit_items(out):
    """Outfit item name -> (piece path, recipe kind, recipe file) for every 4_Outfits item family and explicit recipe."""
    root = out / "art/_base_sets/human/1_Alpha/4_Outfits"
    found = {}
    for d in sorted(root.rglob("_defaults.json")):
        spec = jload(d).get("items")
        for pattern in ([spec] if isinstance(spec, str) else spec or []):
            for p in sorted((ROOT / pattern.rstrip("/*")).glob("*.json")):
                found.setdefault(p.stem, (v3h.rel_root(p), "family", posix(d.relative_to(out))))
    for p in sorted(root.rglob("*.json")):
        if p.name.startswith("_"):
            continue
        ref = effective_wearing(root, p)
        item = p.parent.name
        if ref:
            found.setdefault(item, (ref, "recipe", posix(p.relative_to(out))))
    return found


def effective_wearing(root, path):
    wearing = (jload(path).get("components") or {}).get("wearing")
    d = path.parent
    while wearing is None and d != root.parent:
        if (d / "_defaults.json").exists():
            wearing = (jload(d / "_defaults.json").get("components") or {}).get("wearing")
        d = d.parent
    ref = wearing[-1] if isinstance(wearing, list) else wearing
    return ref if isinstance(ref, str) and ref.startswith("data/") else None


def female_tags(out, log):
    """Tag the untagged female-looking outfit items `female` (scratch overlay) and gate their explicit recipes."""
    found = outfit_items(out)
    rows, tagged = [], {}
    for name, (ref, kind, where) in sorted(found.items()):
        try:
            tags = items.item_tags(ref)
        except (OSError, ValueError):
            tags = set()
        sex = sorted(tags & SEX_TAGS)
        row = {"item": name, "piece": ref, "via": kind, "recipe": where, "tags": sorted(tags), "sexTags": sex}
        if sex:
            row["decision"] = "kept: already carries a sex tag"
        elif ref in tagged:
            row["decision"] = "tagged female (same piece as a tagged item)"
        elif name in FEMALE_LOOKING:
            row["decision"] = "tagged female (scratch overlay)"
            row["reason"] = FEMALE_LOOKING[name]
            tagged[ref] = ["female"]
        else:
            row["decision"] = "left untagged (reaches both sexes; review)"
        rows.append(row)
    TAG_OVERLAY.update({k: set(v) for k, v in tagged.items()})
    tm.write(overlay_file(out, "item-tags"), {"label": v3h.OVERLAY_LABEL, "decision": "v3a follow-ups: tag female",
                                              "tags": tagged})
    gated = []
    root = out / "art/_base_sets/human/1_Alpha/4_Outfits"
    for p in sorted(root.rglob("*.json")):
        if p.name.startswith("_"):
            continue
        ref = effective_wearing(root, p)
        if ref in tagged:
            obj = jload(p)
            if (obj.get("when") or {}).get("sex") != ["female"]:
                obj["when"] = {**(obj.get("when") or {}), "sex": ["female"]}
                tm.write(p, obj)
                gated.append(posix(p.relative_to(out)))
    log.update({"items": rows, "taggedFemale": len(tagged), "recipesGatedFromTag": gated,
                "byDecision": dict(collections.Counter(r["decision"] for r in rows))})


# ---------- 1b. Drakn Bound folder renames ----------

def bound_folder_renames(out, chars_keys, log):
    """Short Bound piece folders move to the slug folder (rename map); recipes reach them through {HERO_DIR}."""
    slugs = {k.rsplit("/", 1)[1] for k in chars_keys if k.startswith("drakn-bound/")}
    rows, collisions, dirs = [], [], {}
    for d in sorted(p for p in (ROOT / BOUND).iterdir() if p.is_dir() and p.name not in slugs):
        owner = [s for s in slugs if s.startswith(d.name + "-")]
        if len(owner) != 1:
            collisions.append({"folder": v3h.rel_root(d), "error": "no single slug owner", "candidates": owner})
            continue
        new_dir = f"{BOUND}/{owner[0]}"
        dirs[v3h.rel_root(d)] = new_dir
        for f in sorted(d.rglob("*.json")):
            new = f"{new_dir}/{f.relative_to(d).as_posix()}"
            if (ROOT / new).exists():
                collisions.append({"from": v3h.rel_root(f), "to": new, "error": "target already exists"})
                continue
            rows.append({"from": v3h.rel_root(f), "to": new,
                         "cause": "Drakn Bound hero piece folder renamed to its slug (scratch; data not moved)"})
            PENDING[new] = v3h.rel_root(f)
    rewritten = collections.Counter()
    for area in ("art", "animation"):
        for path in sorted((out / area).rglob("*.json")):
            text = path.read_text(encoding="utf-8")
            new_text = text
            parts = path.relative_to(out / area).parts
            owner_key = "/".join(parts[1:3]) if parts[0] == "_sets" and len(parts) > 3 else None
            for old_dir, new_dir in dirs.items():
                if old_dir + "/" not in new_text:
                    continue
                own = owner_key and owner_key == "drakn-bound/" + new_dir.rsplit("/", 1)[1]
                new_text = new_text.replace(old_dir + "/", "{HERO_DIR}/" if own else new_dir + "/")
            if new_text != text:
                path.write_text(new_text, encoding="utf-8")
                rewritten["templated" if "{HERO_DIR}" in new_text else "literal"] += 1
    remaining = sum(1 for area in ("art", "animation") for p in (out / area).rglob("*.json")
                    if any(o + "/" in p.read_text(encoding="utf-8") for o in dirs))
    tm.write(overlay_file(out, "pending-renames"), {
        "label": v3h.OVERLAY_LABEL, "decision": "v3a follow-ups: rename Bound piece folders to slugs",
        "newToProduction": dict(PENDING), "folders": dirs})
    v3h.PENDING_DIR_RENAMES.update(dirs)
    log.update({"folders": dirs, "files": rows, "collisions": collisions, "recipeFilesRewritten": dict(rewritten),
                "convertedReferencesToOldFolders": remaining})


def broken_references(rows):
    """Identity files, hero pieces and data recipes naming a renamed path (they would break when data moves)."""
    froms = {r["from"] for r in rows}
    hits = []
    for sub in ("data/art/heroes", "data/cards", "data/art/_kits"):
        for p in (ROOT / sub).rglob("*.json"):
            text = p.read_text(encoding="utf-8-sig")
            hits += [{"file": v3h.rel_root(p), "reference": f} for f in froms if f in text]
    data_recipes = collections.Counter()
    for area in ("art", "animation"):
        for p in (ROOT / "data" / area / "_sets").rglob("*.json"):
            text = p.read_text(encoding="utf-8-sig")
            for f in froms:
                if f in text:
                    data_recipes[f] += 1
    return {"identityPieceOrKitReferences": hits, "count": len(hits),
            "productionRecipeReferences": sum(data_recipes.values()),
            "note": "production recipes are replaced by the converted tree (which uses {HERO_DIR}); identities, "
                    "hero pieces and kits would need the rename applied"}


# ---------- 1c. base video retirement ----------

def retire_base_videos(out, log, merge=None):
    """The base video goes; a set video framed on it keeps the same content inline (regeneration-checked)."""
    base = out / "animation/_base_sets/human/7_Video"
    for rel in RETIRED_BASE_VIDEOS:
        path = base / rel
        if not path.exists():
            continue
        ref = posix(path.relative_to(out))
        frame = jload(path)
        inlined = []
        for p in sorted((out / "animation/_sets").rglob("*.json")):
            obj = jload(p)
            if obj.get("extends") != ref:
                continue
            new = {**frame, **{k: v for k, v in obj.items() if k != "extends"}}
            if "components" in frame or "components" in obj:
                new["components"] = {**(frame.get("components") or {}), **(obj.get("components") or {})}
            if merge:
                for sex in ("female", "male"):
                    if merge([frame, obj], sex) != merge([new], sex):
                        raise ValueError(f"inlining the retired base video changes {p}")
            tm.write(p, new)
            inlined.append(posix(p.relative_to(out)))
        log.append({"retired": ref, "card": frame, "setFramesInlined": inlined})
        path.unlink()


# ---------- 2. celestial notes ----------

def celestial_notes(out, log):
    rows = []
    for sister in sorted(p for p in (ROOT / "data/art/heroes/drakn-sisters").iterdir() if p.is_dir()):
        notes = {}
        for piece in v3h.CELESTIAL_PIECES:
            w = sister / "armor" / f"celestial-{piece}.json"
            if w.exists() and jload(w).get("notes"):
                notes[piece] = jload(w)["notes"]
        design = sister / "armor/celestial-design.json"
        if not notes or not design.exists():
            continue
        obj = jload(design)
        obj["pieceNotes"] = {**obj.get("pieceNotes", {}), **notes}
        target = out / "_hero-piece-edits" / v3h.rel_root(design)
        tm.write(target, obj)
        rows.append({"sister": sister.name, "design": v3h.rel_root(design), "proposedCopy": posix(target.relative_to(out)),
                     "notes": notes})
    log.update({"sisters": rows, "notesMoved": sum(len(r["notes"]) for r in rows),
                "byPiece": dict(collections.Counter(p for r in rows for p in r["notes"])),
                "promptEffect": "none: gen_prompt reads only `vars` from a varsFrom design file"})


def apply(out, chars_keys, log, merge=None):
    log["femaleTags"], log["boundRenames"], log["celestialNotes"] = {}, {}, {}
    log["baseVideoRetirement"] = []
    female_tags(out, log["femaleTags"])
    bound_folder_renames(out, chars_keys, log["boundRenames"])
    retire_base_videos(out, log["baseVideoRetirement"], merge)
    celestial_notes(out, log["celestialNotes"])
