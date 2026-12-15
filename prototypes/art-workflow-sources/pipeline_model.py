"""Disposable design experiment v2 (December 11). Reads repository data plus the out_items/out_later scratch
inputs; writes only tmp/base_model/out_pipeline. No production generator, schema or data changes.

Differences from traits_model.py (v1, out_compatibility):
- Character directories carry _hero.json (identity link, optional sharing); set files list bases only.
- Named sharing: "shareWith" (v3e; was "character") on _hero.json, a local folder _defaults.json or one workflow. The nearest
  declaration wins; "self" narrows back to the owner. {HERO_DIR} in a shared source stays the owner's.
- "poses": "all" expands every pose-catalog entry; "posed" holds what every re-posed variant changes.
- Catalog families generalize 4_Outfits items: items + itemSlot (+ itemLabel) for layers, head views
  and expressions. An explicit file with an expanded name wins over the expansion.
- Videos keep an explicit source.artCard; a scene is never implied. A referenced scene unavailable for a
  character skips that video with an info diagnostic; a scene that exists nowhere is an error.
- Components and catalog entries that do not fit a character warn; they never veto.
- Prompt parity is measured by rendering with production gen_prompt/gen_animation in memory (no writes).

v3a (December 12 decisions; logic in v3_rules.py, v3_heroes.py, v3_proofs.py): sex-split defaults, outfit
audience from piece tags, binding pose `when`, videos follow their scene (borrowed too), required traits,
trait vocabulary errors, slug checks, orphan pieces, honest fallback names, Angel set defaults, celestial
frame reduction, labelled overlay identities, diagnostics by cause and goal #1 proofs.
--check fails on any ERROR or a cast-set character missing a required trait.

Run once:          python prototypes\\art-workflow-sources\\pipeline_model.py
Read-only recheck: python prototypes\\art-workflow-sources\\pipeline_model.py --check
"""
import collections
import copy
import json
import os
import pathlib
import re
import shutil
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import SCRATCH  # noqa: E402

import items
import later_model as lm
import model as m

lm.derived_art_card = lambda stem: None  # v2: keep every video's scene reference explicit
import traits_model as tm  # noqa: E402
import v3_heroes as v3h  # noqa: E402  (v3a: identities, hero pieces, celestial reduction, set defaults)
import v3_rules as v3r  # noqa: E402  (v3a: selection and diagnostic rules)
import v3b_decisions as v3bd  # noqa: E402  (v3b: v3a follow-up decisions)
import v3b_scenes as v3bs  # noqa: E402  (v3b: table-driven scenes, G16)
import v3b_reports  # noqa: E402  (v3b: reports, explained parity, retirement checks, Phase 2 candidates)
import v3c_scenes  # noqa: E402  (v3c: shared fallbacks, table-driven scenes and scene picks)
import v3e  # noqa: E402  (v3e: December 14 Phase 1 decisions, pose folding, drift, proofs)

ROOT = m.ROOT
OUT = SCRATCH / "out_pipeline"
tm.OUT = OUT
v3h.install_hero_dirs()  # labelled overlay identities keep their production hero directory
v3bd.install(OUT)  # v3b: scratch tag overlay and pending Bound folder renames (persisted for --check)
OLD_ITEMS = SCRATCH / "out_items"
HUMAN = OUT / "art" / "_base_sets" / "human"
SEXES = tm.SEXES
ABSENT = "<absent>"
SPECIAL = {"when", "kind", "items", "itemRecipe", "itemSlot", "itemLabel", "itemAudience", "extends", "inherit", "shareWith",
           "fill", "requiredTraits", "tableRecipe"}
FAMILIES = {"3_Layers": "underlayer", "2_Studies/head/views": "view", "2_Studies/head/closeups": "expression"}
DEMO_SHARE = {"owner": "drakn-sisters/drakness", "folder": "5_Scenes/signature", "recipient": "nyxene",
              "selfOnly": "drakness-scene-signature-holo.json"}
ITEM_OVERLAY = {}   # simulations: catalog directory -> extra fixture item paths (never data/ writes)
CATALOG_OVERLAY = {}  # simulations: extra pose-catalog entries
LOG = collections.defaultdict(list)
write = tm.write


def jload(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def posix(path):
    return str(path).replace("\\", "/")


def merge(levels, sex):
    state = m.new_state()
    for level in levels:
        if level.get("inherit") is False:
            state = m.new_state()
        m.apply_level(state, {k: v for k, v in level.items() if k not in SPECIAL}, str(sex or "").lower())
    return m.finish(state)


def folder_of(rel):
    parent = pathlib.PurePosixPath(rel).parent.as_posix()
    return "" if parent == "." else parent


def resolved(root, rel, sex):
    levels = items.chain_levels(root, folder_of(rel)) + [jload(root / rel)]
    ok = tm.selected(tm.conditions(levels), {"sex": sex, "bodyType": "humanoid"})[0]
    return merge(levels, sex) if ok else None


# ---------- poses ----------

def apply_entry(card, entry):
    c = copy.deepcopy(card)
    c.update(copy.deepcopy(entry.get("fields", {})))
    if entry.get("components"):
        c.setdefault("components", {}).update(entry["components"])
    return c


def apply_posed(card, posed, sex, name=None, catalog=()):
    """`posed` changes every re-posed output; v3e: a key naming a catalogue pose (posed.crouch) is a per-pose override
    applied after the shared part, itself optionally sex-sectioned."""
    skip = set(SEXES) | set(catalog)
    parts = [{k: v for k, v in posed.items() if k not in skip}, posed.get(sex, {})]
    if name and isinstance(posed.get(name), dict):
        own = posed[name]
        parts += [{k: v for k, v in own.items() if k not in SEXES}, own.get(sex, {})]
    for part in parts:
        for k, v in part.items():
            if k == "components":
                comps = card.setdefault("components", {})
                for ck, cv in v.items():
                    comps[ck] = cv
            else:
                card[k] = copy.deepcopy(v)
    card = {k: v for k, v in card.items() if v is not None}
    if "components" in card:
        card["components"] = {k: v for k, v in card["components"].items() if v is not None}
        if not card["components"]:
            del card["components"]
    return card


def pose_catalog(catalog):
    return {**catalog, **CATALOG_OVERLAY}


def expand_poses(rid, card, catalog, sex):
    poses = card.pop("poses", None)
    posed = card.pop("posed", None) or {}
    if not poses:
        return {rid: card}
    catalog = pose_catalog(catalog)
    names = list(catalog) if poses == "all" else poses
    stem = rid[:-5]
    out = {}
    for name in names:
        c = apply_entry(card, catalog[name])
        if name != "primary":
            c = apply_posed(c, posed, sex, name, catalog)
            c["poseSource"] = "{hero}-" + stem.rsplit("/", 1)[-1]
        if catalog[name].get("when"):
            c["__poseWhen"] = catalog[name]["when"]
        out[stem + catalog[name]["suffix"] + ".json"] = c
    return out


def delta_of(base, target):
    d = {}
    for k in dict.fromkeys(list(target) + list(base)):
        if k not in ("components", "poseSource") and base.get(k, ABSENT) != target.get(k, ABSENT):
            d[k] = target.get(k)
    bc, tc = base.get("components", {}), target.get("components", {})
    cd = {k: tc.get(k) for k in dict.fromkeys(list(tc) + list(bc)) if bc.get(k, ABSENT) != tc.get(k, ABSENT)}
    if cd:
        d["components"] = cd
    return d


def sectioned(per_sex):
    if len(per_sex) == 1:
        return next(iter(per_sex.values()))
    f, mm = per_sex.get("female", {}), per_sex.get("male", {})
    shared, sections = {}, {s: {} for s in per_sex}
    for k in dict.fromkeys(list(f) + list(mm)):
        if k == "components":
            fc, mc = f.get(k, {}), mm.get(k, {})
            for ck in dict.fromkeys(list(fc) + list(mc)):
                if fc.get(ck, ABSENT) == mc.get(ck, ABSENT):
                    shared.setdefault("components", {})[ck] = fc[ck]
                else:
                    for s, src in (("female", fc), ("male", mc)):
                        if ck in src:
                            sections[s].setdefault("components", {})[ck] = src[ck]
        elif f.get(k, ABSENT) == mm.get(k, ABSENT):
            shared[k] = f[k]
        else:
            for s, src in (("female", f), ("male", mm)):
                if k in src:
                    sections[s][k] = src[k]
    shared.update({s: v for s, v in sections.items() if v})
    return shared


def collapse_pose_siblings():
    """Fold primary-plus-variant files into "poses": "all" + "posed" only when regeneration is identical."""
    catalog = jload(HUMAN / "poses.json")
    for folder in sorted({p.parent for p in HUMAN.rglob("*.json")}):
        files = {p.stem: p for p in folder.glob("*.json")
                 if not p.name.startswith("_") and p.name != "poses.json"}
        for pstem, ppath in sorted(files.items()):
            variants = {vs[len(pstem) + 1:]: vp for vs, vp in files.items()
                        if vs.startswith(pstem + "-") and "-" not in vs[len(pstem) + 1:]}
            if not variants or "poses" in jload(ppath):
                continue
            rel_p = ppath.relative_to(HUMAN).as_posix()
            primaries = {sex: resolved(HUMAN, rel_p, sex) for sex in SEXES}
            deltas, notes = {}, {}
            for code, vpath in sorted(variants.items()):
                if code not in catalog:
                    notes[code] = "suffix not in pose catalog; stays an explicit workflow"
                    continue
                rel_v = vpath.relative_to(HUMAN).as_posix()
                per = {}
                for sex in SEXES:
                    cp, cv = primaries[sex], resolved(HUMAN, rel_v, sex)
                    if (cp is None) != (cv is None):
                        per = None
                        notes[code] = "audience differs from primary"
                        break
                    if cp is None:
                        continue
                    if cv.get("poseSource") != "{hero}-" + pstem:
                        per = None
                        notes[code] = "not a re-pose of this primary"
                        break
                    per[sex] = delta_of(apply_entry(cp, catalog[code]), cv)
                if per:
                    deltas[code] = per
            keyed = collections.Counter(json.dumps(d, sort_keys=True) for d in deltas.values())
            if not keyed or keyed.most_common(1)[0][1] < 2:
                continue
            best = json.loads(keyed.most_common(1)[0][0])
            posed = sectioned(best)
            collapsed = []
            for code, per in deltas.items():
                if json.dumps(per, sort_keys=True) != json.dumps(best, sort_keys=True):
                    notes[code] = "differs from the shared re-pose delta"
                    continue
                rel_v = variants[code].relative_to(HUMAN).as_posix()
                same = True
                for sex in SEXES:
                    cp, cv = primaries[sex], resolved(HUMAN, rel_v, sex)
                    if cp is None:
                        continue
                    got = expand_poses(rel_p, {**copy.deepcopy(cp), "poses": [code], "posed": posed},
                                       catalog, sex)
                    if not m.same(next(iter(got.values())), cv):
                        same = False
                if same:
                    collapsed.append(code)
                else:
                    notes[code] = "component order would change; stays explicit"
            if len(collapsed) < 2:
                continue
            raw = jload(ppath)
            raw["poses"] = "all"
            if posed:
                raw["posed"] = posed
            write(ppath, raw)
            for code in collapsed:
                variants[code].unlink()
            added = [c for c in catalog if c != "primary" and c not in variants]
            LOG["poseGroups"].append({"primary": rel_p, "collapsed": collapsed, "kept": notes,
                                      "addedByAll": added})


def pose_lists_to_all():
    outfits = HUMAN / "1_Alpha" / "4_Outfits"
    for path in sorted(HUMAN.rglob("*.json")):
        if path.name == "poses.json":
            continue
        obj, changed = jload(path), False
        chain = items.chain_levels(HUMAN, folder_of(path.relative_to(HUMAN).as_posix()))
        resets = obj.get("inherit") is False or any(lv.get("inherit") is False for lv in chain)
        for holder in [obj] + [obj[s] for s in SEXES if isinstance(obj.get(s), dict)]:
            if isinstance(holder.get("poses"), list):
                LOG["poseLists"].append({"source": path.relative_to(HUMAN).as_posix(), "before": holder["poses"]})
                if outfits in path.parents and path.parent != outfits and not resets:
                    del holder["poses"]  # the 4_Outfits folder default now says "all"
                else:
                    holder["poses"] = "all"
                changed = True
        if changed:
            write(path, obj)


# ---------- catalog families ----------

def item_audience(ref):
    tags = items.item_tags(ref)
    if "unisex" in tags:
        return list(SEXES)
    hit = [s for s in SEXES if s in tags]
    return hit or list(SEXES)


def eligibility(levels):
    return [s for s in SEXES if tm.selected(tm.conditions(levels), {"sex": s, "bodyType": "humanoid"})[0]]


def collapse_families():
    """Turn hand-listed item siblings into one catalog family; overrides keep only real deltas."""
    for fam, slot in FAMILIES.items():
        top = HUMAN / fam
        for folder in [top] + sorted(p for p in top.rglob("*") if p.is_dir()):
            rows = []
            for p in sorted(folder.glob("*.json")):
                if p.name.startswith("_"):
                    continue
                o = jload(p)
                v = (o.get("components") or {}).get(slot)
                if isinstance(v, str) and v.startswith("data/"):
                    rows.append((p, o, v))
            prefixes = collections.Counter(p.stem[:-len(pathlib.PurePosixPath(v).stem)] for p, o, v in rows
                                           if p.stem.endswith(pathlib.PurePosixPath(v).stem))
            if not prefixes:
                continue
            prefix = prefixes.most_common(1)[0][0]
            match = [(p, o, v) for p, o, v in rows if p.stem == prefix + pathlib.PurePosixPath(v).stem]
            if len(match) < 3:
                continue
            rel_folder = folder.relative_to(HUMAN).as_posix()
            chain = items.chain_levels(HUMAN, rel_folder)
            folder_elig = eligibility(chain)
            eligs = {p: eligibility(chain + [o]) for p, o, _ in match}
            auds = {p: item_audience(v) for p, _, v in match}
            use_aud = (sum(eligs[p] == auds[p] for p, _, _ in match)
                       > sum(eligs[p] == folder_elig for p, _, _ in match))
            dirs = sorted({posix(pathlib.PurePosixPath(v).parent) for _, _, v in match})
            label = next((f for f in ("name", "edit_name")
                          if all(o.get(f) == items.item_name(v) for _, o, v in match)), None)
            dpath = folder / "_defaults.json"
            defaults = jload(dpath) if dpath.exists() else {}
            defaults.update({"items": [d + "/*" for d in dirs] if len(dirs) > 1 else dirs[0] + "/*",
                             "itemRecipe": prefix + "{item}", "itemSlot": slot})
            if label:
                defaults["itemLabel"] = label
            if use_aud:
                defaults["itemAudience"] = True
            write(dpath, defaults)
            kept = 0
            for p, o, v in match:
                over = copy.deepcopy(o)
                over["components"].pop(slot)
                if not over["components"]:
                    del over["components"]
                over.pop("when", None)
                if label:
                    over.pop(label, None)
                expect = [s for s in folder_elig if not use_aud or s in auds[p]]
                if eligs[p] != expect:
                    if use_aud and set(eligs[p]) - set(auds[p]):
                        over["itemAudience"] = False
                    if eligs[p] != folder_elig:
                        over["when"] = {"sex": eligs[p]}
                if over:
                    write(p, over)
                    kept += 1
                else:
                    p.unlink()
            catalog_items = {posix((ROOT / d / q.name).relative_to(ROOT)) for d in dirs
                             for q in (ROOT / d).glob("*.json")}
            covered = {v for p, o, v in rows} - {v for _, _, v in match}
            added = sorted(catalog_items - {v for _, _, v in match})
            LOG["families"].append({"folder": rel_folder, "slot": slot, "items": defaults["items"],
                                    "recipe": defaults["itemRecipe"], "itemAudience": use_aud,
                                    "filesBefore": len(match), "overrideFilesKept": kept,
                                    "explicitSiblingsKept": len(rows) - len(match) + sum(
                                        1 for q in folder.glob("*.json") if not q.name.startswith("_")
                                        and q not in {r[0] for r in rows}),
                                    "addedByCatalog": added,
                                    "addedAlsoReferencedByExplicitSibling": sorted(covered & set(added))})


def load_catalog(root):
    sources = {}
    catalog_path = root / "poses.json"
    catalog = tm.read(catalog_path) if catalog_path.exists() else {}
    for path in sorted(root.rglob("*.json")):
        if path.name in {"_defaults.json", "poses.json"}:
            continue
        sources[path.relative_to(root).as_posix()] = (
            items.chain_levels(root, folder_of(path.relative_to(root).as_posix())) + [tm.read(path)], None, path)
    for path in sorted(root.rglob("_defaults.json")):
        obj = tm.read(path)
        if "items" not in obj:
            continue
        folder = path.parent.relative_to(root).as_posix()
        levels = items.chain_levels(root, folder)
        pattern = next(lv["itemRecipe"] for lv in reversed(levels) if "itemRecipe" in lv)
        slot = obj.get("itemSlot", "wearing")
        globs = obj["items"] if isinstance(obj["items"], list) else [obj["items"]]
        for g in globs:
            directory = g.rstrip("/*")
            if not (ROOT / directory).is_dir():
                raise ValueError(f"Missing item family: {directory}")
            found = sorted((ROOT / directory).glob("*.json")) + ITEM_OVERLAY.get(directory, [])
            for item in found:
                ref = posix(item.relative_to(ROOT))
                rel = f"{folder}/{pattern.replace('{item}', item.stem)}.json"
                extra = sources[rel][0][len(items.chain_levels(root, folder_of(rel))):] if rel in sources else []
                level = {"components": {slot: ref}}
                if obj.get("itemLabel"):
                    level[obj["itemLabel"]] = items.item_name(ref)
                full = levels + [level] + extra
                if next((lv["itemAudience"] for lv in reversed(full) if "itemAudience" in lv), False):
                    aud = item_audience(ref)
                    if len(aud) == 1:
                        full = levels + [level, {"when": {"sex": aud}}] + extra
                sources[rel] = (full, item, path)
    return sources, catalog


def source_catalogs():
    return {(area, root.name): load_catalog(root)
            for area in ("art", "animation")
            for root in sorted((OUT / area / "_base_sets").iterdir()) if root.is_dir()}


# ---------- characters, sets and sharing ----------

def restructure_sets(chars):
    for area in ("art", "animation"):
        for path in sorted((OUT / area / "_sets").glob("*/*.json")):
            if path.stem == path.parent.name:
                obj = jload(path)
                obj.pop("heroes", None)
                write(path, obj)
    for key, h in chars.items():
        if not h.get("proposalOnly"):
            write(OUT / "art/_sets" / key / "_hero.json", {"identity": h["identity"]})


def demo_sharing():
    """Illustrative review demo only: Drakness's signature scenes shared with one named Angel."""
    owner = OUT / "art/_sets" / DEMO_SHARE["owner"]
    write(owner / DEMO_SHARE["folder"] / "_defaults.json", {"shareWith": [DEMO_SHARE["recipient"]]})
    path = owner / DEMO_SHARE["folder"] / DEMO_SHARE["selfOnly"]
    obj = jload(path)
    write(path, {"shareWith": "self", **obj})


def names(value):
    vals = [value] if isinstance(value, str) else list(value or [])
    return [v for v in vals if v != "self"]


def declared_sharing(owner_key, area, path, root=None):
    root = root or OUT
    obj = jload(path)
    if "shareWith" in obj:
        return names(obj["shareWith"]), posix(path.relative_to(root))
    local_root = root / area / "_sets" / owner_key
    d = path.parent
    while True:
        dp = d / "_defaults.json"
        if dp.exists() and "shareWith" in jload(dp):
            return names(jload(dp)["shareWith"]), posix(dp.relative_to(root))
        if d == local_root:
            break
        d = d.parent
    hero = root / "art/_sets" / owner_key / "_hero.json"
    if hero.exists() and "shareWith" in jload(hero):
        return names(jload(hero)["shareWith"]), posix(hero.relative_to(root))
    return [], None


def folder_overlays(top, rid):
    """The _defaults.json levels found under `top` along the folders of `rid`, outermost first."""
    levels, d = [], top
    for part in rid.split("/")[:-1]:
        d = d / part
        if (d / "_defaults.json").exists():
            levels.append(tm.read(d / "_defaults.json"))
    return levels


def local_files(root, area, key, subject=False):
    base = root / area / "_sets" / key
    for phase in sorted(base.iterdir() if subject and base.is_dir() else base.glob("[0-7]_*")):
        for path in sorted(phase.rglob("*.json")):
            if not path.name.startswith("_"):
                yield path


def collect_shares(chars, root=None):
    root = root or OUT
    by_slug = collections.defaultdict(list)
    for key in chars:
        by_slug[key.rsplit("/", 1)[-1]].append(key)
    shares, errors = collections.defaultdict(list), []
    for owner, h in chars.items():
        if h.get("proposalOnly"):
            continue
        for area in ("art", "animation"):
            for path in local_files(root, area, owner):
                targets, where = declared_sharing(owner, area, path, root)
                if area == "animation" and where is None:  # v3a: a video goes wherever its scene goes
                    targets, where = v3r.video_scene_targets(sys.modules[__name__], owner, path, root)
                for name in targets:
                    keys = by_slug.get(name, [])
                    if len(keys) != 1:
                        errors.append({"declaredIn": where, "character": name,
                                       "error": "unknown character" if not keys else "ambiguous name"})
                        continue
                    shares[keys[0]].append((area, owner, path, where))
    return shares, errors


def expand_character(h, sources_by_base, shares=None, chars=None, root=None, only=None):
    """v3e: `only` ({"area", "rid", "variant"}) resolves one recipe and pose for a single choice; the declared files
    (explicit siblings, local overrides) are still read so the result is the batch's."""
    root = root or OUT
    key, traits = h["directory"], h["traits"]
    if h.get("proposalOnly"):  # v3a: no identity, no selections
        return {}, collections.Counter(), [{"info": "proposal only (no identity): 0 selections"}]
    sex = str(traits.get("sex") or "").lower()
    base = "human" if traits.get("bodyType") == "humanoid" else traits.get("bodyType")
    slug = key.rsplit("/", 1)[-1]
    outputs, excluded, info = {}, collections.Counter(), []
    for area in ("art", "animation"):
        sources, poses = sources_by_base.get((area, base), ({}, {}))
        effective = {rid: (lv, item, path, "base", None) for rid, (lv, item, path) in sources.items()}
        set_root = root / area / "_sets" / key.split("/")[0]
        for phase in sorted(set_root.glob("[0-7]_*")):
            for path in sorted(phase.rglob("*.json")):
                if not path.name.startswith("_"):
                    effective[path.relative_to(set_root).as_posix()] = (
                        tm.resolve_file(str(path)), None, path, "set", None)
        for sarea, owner, path, where in (shares or {}).get(key, []):
            if sarea != area:
                continue
            oslug = owner.rsplit("/", 1)[-1]
            rel = path.relative_to(root / area / "_sets" / owner).as_posix()
            # Borrowed outputs keep the owner's name: nyxene-scene-signature-as-drakness.
            rid = folder_of(rel) + "/" + re.sub(rf"^{re.escape(oslug)}-", "", path.stem) + f"-as-{oslug}.json"
            if rid in effective and effective[rid][3] == "shared":
                info.append({"error": "two owners share one family", "output": rid,
                             "owners": [effective[rid][4], owner]})
                continue
            effective[rid] = (tm.resolve_file(str(path)), None, path, "shared", owner)
        for path in local_files(root, area, key, bool(h.get("subject"))):
            rel = path.relative_to(root / area / "_sets" / key).as_posix()
            rid = folder_of(rel) + "/" + re.sub(rf"^{re.escape(slug)}-", "", path.stem) + ".json"
            levels = [jload(path)] if h.get("subject") else tm.resolve_file(str(path))
            effective[rid] = (levels, None, path, "local", None)
        # Folder settings cascade: base < set folder _defaults < character folder _defaults.
        char_root = root / area / "_sets" / key
        for rid, (lv, item, path, origin, owner) in list(effective.items()):
            extra = (folder_overlays(set_root, rid) if origin == "base" else []) + \
                    (folder_overlays(char_root, rid) if origin in ("base", "set") else [])
            if extra:
                effective[rid] = (lv + extra, item, path, origin, owner)
        # An explicit file wins over a same-named expansion only where it is itself selected.
        explicit = {rid for rid, (lv, _, _, origin, _) in effective.items()
                    if tm.selected(tm.conditions(lv), traits, origin in ("local", "shared"))[0]}
        base_outputs = {rid for rid, (lv, _, _, origin, _) in effective.items()
                        if origin == "base" and tm.selected(tm.conditions(lv), traits, False)[0]}
        set_outputs = {rid for rid, (lv, _, _, origin, _) in effective.items()
                       if origin == "set" and tm.selected(tm.conditions(lv), traits, False)[0]}
        table_outputs = set()
        for rid, (levels, item, path, origin, owner) in sorted(effective.items()):
            if only and (area != only["area"] or ("rid" in only and rid != only["rid"])
                         or ("folder" in only and folder_of(rid) != only["folder"])):
                continue
            local = origin in ("local", "shared")
            ok, reasons = tm.selected(tm.conditions(levels), traits, local)
            if not ok:
                excluded.update(x["status"] for x in reasons)
                excluded.update("unresolved:" + x["trait"] for x in reasons if x["status"] == "unresolved")
                continue
            card = merge(levels, sex)
            fills = sorted({f for lv in levels for f in lv.get("fill", [])})
            missing_fill = [f for f in fills if (card.get("components", {}).get(f.split(".", 1)[1])
                                                 if f.startswith("components.") else card.get(f)) in (None, "")]
            wearing = card.get("components", {}).get("wearing")
            labeled = any("itemRecipe" in lv and "itemSlot" not in lv for lv in levels)
            if labeled and "edit_name" not in card and isinstance(wearing, str) and wearing.startswith("data/art/"):
                card["edit_name"] = items.item_name(wearing)
            variants = expand_poses(rid, card, poses, sex) if card.get("poses") else {rid: card}
            table_recipe = v3bs.table_spec(levels) is not None
            if table_recipe:  # v3b G16: the table supplies the fields at generation
                variants, table_info = v3bs.table_variants(root, key, h, rid, levels, merge, sex)
                info += table_info
            owner_h = (chars or {}).get(owner, h) if origin == "shared" else h
            oslug = owner.rsplit("/", 1)[-1] if origin == "shared" else slug
            for variant, body in variants.items():
                if only and only.get("variant") and variant != only["variant"]:
                    continue
                if variant != rid and variant in explicit:
                    outkey = area + "/" + variant
                    table_replaces_existing = (table_recipe and origin == "set" and
                                               variant in base_outputs | set_outputs)
                    if not table_replaces_existing:
                        continue  # an explicit file with this name wins over the expansion
                body = copy.deepcopy(body)
                pose_when = body.pop("__poseWhen", None)
                misfit = tm.mismatches([pose_when], traits) if pose_when else []
                if misfit:  # v3a: an explicit pose `when` is binding; a pose without one reaches everyone
                    excluded["pose when"] += 1
                    continue
                filled = v3h.fill_set_defaults(root, key, variant, body, traits) if origin != "shared" else []
                hero_dir = lm.hero_dir_of(owner_h["identity"], oslug) if owner_h.get("identity") else "{HERO_DIR}"
                body = lm.denorm(body, slug, hero_dir, {})
                body = v3bd.pending_alias(body)  # v3b: decided Bound folder rename, not yet made in data
                body, fell_back = prefer_own(body, hero_dir)
                variant, body = v3h.apply_fallback_output(variant, body, fell_back)
                stem = pathlib.PurePosixPath(variant).stem
                artid = stem if stem.startswith(slug + "-") else slug + "-" + stem
                warnings, errors = tm.dependency_audit(body, traits) if h.get("identity") else ([], [])
                outkey = area + "/" + variant
                if outkey in outputs:
                    if origin in ("base", "set") and not table_recipe and outkey in table_outputs:
                        continue
                    if (origin == "set" and table_recipe and outkey not in table_outputs and
                            outputs[outkey]["origin"] in ("base", "set")):
                        del outputs[outkey]
                    else:
                        raise ValueError(f"Duplicate output: {key}: {outkey}")
                if origin == "set" and table_recipe:
                    table_outputs.add(outkey)
                outputs[outkey] = {
                    "id": artid, "recipe": posix(path.relative_to(ROOT)), "origin": origin,
                    "local": local, "card": body, "warnings": warnings, "errors": errors,
                    **({"heroDir": hero_dir} if h.get("identity") else {}),
                    **({"sharedFrom": owner} if owner else {}),
                    **({"setDefaultFilled": filled} if filled else {}),
                    **({"localCompatibilityWarning": reasons} if reasons else {}),
                    **({"unresolvedIdentity": True} if not h.get("identity") else {}),
                    **({"missingFill": missing_fill} if missing_fill else {}),
                    **({"missingPiece": fell_back} if fell_back and h.get("identity") else {}),
                }
    return outputs, excluded, info


def prefer_own(card, hero_dir="{HERO_DIR}"):
    """A component listing several pieces takes the first this character has: own piece first, shared last.

    v3a: `fell_back` lists the slots whose own (first) entry was absent, so the preview can say once per character
    that it uses the shared piece; a templated frame counts as present only where its design file exists."""
    comps, fell_back = card.get("components") or {}, []
    for k, v in comps.items():
        if isinstance(v, list):
            have = [p for p in v if v3h.piece_available(p, hero_dir)]
            comps[k] = have[0] if have else v[-1]
            if not have or have[0] != v[0]:
                fell_back.append(k)
    return card, fell_back


def classify_videos(manifest, chars):
    return v3r.classify_videos(manifest, chars)


# ---------- build ----------

def set_file_heroes(chars):
    """Heroes a set file declares (e.g. sovereign-test) exist even before they own any workflow file."""
    found = []
    for sf in sorted((ROOT / "data/art/_sets").glob("*/*.json")):
        obj, group = jload(sf), sf.parent.name
        if sf.stem != group or obj.get("kind") != "set":
            continue
        for slug, art in obj.get("heroes", {}).items():
            if f"{group}/{slug}" not in chars:
                found.append({"hrel": f"{group}/{slug}", "heroart": art, "base": obj["bases"][0]})
    return tm.characters(found) if found else {}


def build_tree(cards):
    chars = tm.characters(cards)
    chars.update(set_file_heroes(chars))
    tm.build_early()
    tm.build_later(cards, chars)
    nonhuman = tm.build_nonhuman_early(chars)
    outfits = HUMAN / "1_Alpha/4_Outfits/_defaults.json"
    obj = jload(outfits)
    obj["itemRecipe"] = "{item}/" + obj["itemRecipe"]  # the per-item folder is part of the recipe path
    write(outfits, obj)
    collapse_pose_siblings()
    pose_lists_to_all()
    collapse_families()
    restructure_sets(chars)
    demo_sharing()
    standardize(chars)
    v3_transforms()
    LOG["v3b"] = {}
    v3bd.apply(OUT, list(chars), LOG["v3b"], merge)  # v3b: female tags, Bound folder renames, base videos, notes
    tm.resolve_file.cache_clear()
    v3h.set_defaults_of.cache_clear()
    found = discover()  # v3a: characters come from _hero.json (overlay identities)
    found.update({k: v for k, v in chars.items() if v.get("proposalOnly")})
    v3b_tree_steps(found)
    LOG["v3e"] = v3e.tree_steps(sys.modules[__name__], found)  # v3e: drift rationalization, pose folding
    return found, nonhuman


def v3b_tree_steps(found):
    """Apply the proved v3b and v3c scratch-only scene transformations."""
    LOG["v3b"]["tableScenes"] = {}
    v3bs.convert(sys.modules[__name__], found, LOG["v3b"]["tableScenes"])
    tm.resolve_file.cache_clear()
    if os.environ.get("V3B_ABSORB", "1") != "0":
        import v3b_absorb
        LOG["v3b"]["absorption"] = {}
        v3b_absorb.absorb(sys.modules[__name__], found, LOG["v3b"]["absorption"])
        tm.resolve_file.cache_clear()
        v3h.set_defaults_of.cache_clear()
    if os.environ.get("V3C", "1") != "0":
        LOG["v3c"], LOG["v3cSummary"] = v3c_scenes.run(sys.modules[__name__], found, {})
    else:
        LOG["v3c"] = {}


def v3_transforms():
    """December 12 decisions applied to the converted tree (v3a)."""
    LOG["celestialReduction"] = {}
    v3h.celestial_reduction(OUT, LOG["celestialReduction"])
    v3r.split_sex_defaults(OUT, LOG["sexSplitDefaults"])
    LOG["outfitAudience"] = {}
    v3r.ungate_outfits(OUT, LOG["outfitAudience"])
    v3h.heels_split(HUMAN, LOG["heelsSplit"])
    v3h.declare_angel_set_defaults(OUT, LOG["setDefaults"])
    v3r.declare_required_traits(OUT, LOG["requiredTraits"])
    # v3e: the Evette/Kris rename (v3h.rename_generic_heroes) is dropped; production names stay.
    v3h.apply_identity_overlays(OUT, LOG["identityOverlays"])


# ---------- standardisation decisions (user Q&A, December 11) ----------

RETIRE_DIRS = {"ponytail-test"}
RETIRE_SUFFIX = re.compile(r"-(denoise|preserve|visibility|routing)$")
CELESTIAL = {  # item folder: (output stem, shared angelic piece, a character's own piece)
    "core": ("celestial-core", "angelic-skin-armor", "celestial-skin-armor"),
    "plate": ("celestial-plate", "angelic-plate-armor", "celestial-plate-armor"),
    "platefitted": ("celestial-plate-fitted", "angelic-plate-fitted", "celestial-plate-fitted"),
    "suit": ("celestial-suit", "angelic-skin-suit", "celestial-skin-suit"),
}
ELEMENT_KEEP_LOCAL = {"drakness": {"armor-bone-dagger", "armor-bone-scythe", "armor-raven", "clothing-gown"},
                      "draknora": {"clothing-gown"}}
CLASS_FLAVOURED = {"armor-totem-feather-regalia", "armor-songweaver-corset-armor", "armor-tempest-summoner-vestments",
                   "armor-aurora-mage-battle-gown", "armor-halo-priestess-armor", "armor-pyromancer-battle-robes",
                   "armor-alchemist-apron-harness", "armor-grave-warden-harness", "armor-ossuary-queen-armor"}


def prune_empty(d, stop):
    while d != stop and d.is_dir() and not any(d.iterdir()):
        d.rmdir()
        d = d.parent


def retire_experiments():
    for area in ("art", "animation"):
        for path in sorted((OUT / area).rglob("*.json")):
            rel = path.relative_to(OUT / area).parts
            if RETIRE_DIRS & set(rel[:-1]) or ("2_Studies" in rel and RETIRE_SUFFIX.search(path.stem)):
                path.unlink()
                LOG["retired"].append(posix(path.relative_to(OUT)))
                prune_empty(path.parent, OUT / area)


def standalone_card(path, piece_slot, own_piece):
    """A standalone production workflow becomes one shared card: own piece first, shared piece as fallback."""
    card = jload(path)
    for k in ("artId", "heroArt", "notes"):
        card.pop(k, None)
    shared = card["components"][piece_slot]
    card["components"][piece_slot] = ["{HERO_DIR}/" + own_piece, shared]
    # Standalone: the folder's reference defaults (template, keyDetails, studio) do not apply.
    posed = jload(path.with_name(path.stem + "-3qg.json"))["components"]
    posed = {k: v for k, v in posed.items() if k not in card["components"] and k != "view"}
    return {"inherit": False, "when": {"sex": ["female"]}, **card, "poses": "all", "posed": {"components": posed}}


def restore_shared_pieces():
    """Celestial and Bare-fed heels: one shared workflow each; a character's own piece wins when she has one."""
    prod = ROOT / "data/art/_sets/angel-primes/female/azaline/1_Alpha"
    for item, (stem, angelic, own) in CELESTIAL.items():
        src = prod / "4_Outfits/celestial" / item / f"azaline-alpha-outfit-{stem}.json"
        assert jload(src)["components"]["wearing"] == f"data/art/wardrobe/armor/celestial/{angelic}.json", item
        write(HUMAN / "1_Alpha/4_Outfits/celestial" / item / f"alpha-outfit-{stem}.json",
              standalone_card(src, "wearing", f"armor/{own}.json"))
        LOG["sharedPieces"].append({"workflow": f"celestial/{item}", "own": f"armor/{own}.json", "fallback": angelic})
    src = prod / "3_Footwear/heels/azaline-alpha-heels.json"
    write(HUMAN / "1_Alpha/3_Footwear/heels/signature/alpha-heels-signature.json",
          standalone_card(src, "footwear", "footwear/signature-heels.json"))
    LOG["sharedPieces"].append({"workflow": "heels/signature (Bare-fed)", "own": "footwear/signature-heels.json",
                                "fallback": "stiletto-pumps", "standardised": ["angelica", "generic female"]})
    # "heels" was a placeholder concept: name each workflow after the art it makes.
    heels = HUMAN / "1_Alpha/3_Footwear/heels"
    rename_workflow(heels / "prime", heels / "simple", "alpha-heels-prime", "alpha-heels-simple")
    barefoot = HUMAN / "1_Alpha/3_Footwear/barefoot"
    rename_workflow(barefoot / "prime", barefoot / "simple", "alpha-barefoot-prime", "alpha-barefoot-simple")
    if (heels / "_defaults.json").exists():  # the simple-high-heels default belongs to that workflow only
        write(heels / "simple/_defaults.json", {**jload(heels / "_defaults.json"), **jload(heels / "simple/_defaults.json")}
              if (heels / "simple/_defaults.json").exists() else jload(heels / "_defaults.json"))
        (heels / "_defaults.json").unlink()


def rename_workflow(old_dir, new_dir, old_stem, new_stem):
    for path in sorted(old_dir.glob("*.json")):
        name = path.name.replace(old_stem, new_stem, 1)
        write(new_dir / name, json.loads(json.dumps(jload(path)).replace(old_stem, new_stem)))
        path.unlink()
        LOG["renamed"].append({"from": posix(path.relative_to(OUT)), "to": posix((new_dir / name).relative_to(OUT))})
    prune_empty(old_dir, OUT)


def element_gate_sisters(chars):
    """Pieces only one Sister has become female-human base items selected by element.

    A stem every Sister has (e.g. armor-battle-gear) is a per-Sister slot each fills with her own design; it stays local.
    """
    sisters = {k: h for k, h in sorted(chars.items()) if k.startswith("drakn-sisters/") and not h.get("proposalOnly")}
    owners = collections.defaultdict(set)
    for key in sisters:
        slug = key.rsplit("/", 1)[-1]
        for family in ("armor", "clothing"):
            for path in (OUT / "art/_sets" / key / "4_Wardrobe" / family).glob(f"{slug}-*.json"):
                owners[(family, path.stem[len(slug) + 1:])].add(slug)
    LOG["perSisterSlots"] = sorted(f"{f}/{s}" for (f, s), o in owners.items() if len(o) > 1)
    for key, h in sisters.items():
        slug = key.rsplit("/", 1)[-1]
        element = h["traits"].get("element")
        hero_dir = lm.hero_dir_of(h["identity"], slug)
        for family in ("armor", "clothing"):
            folder = OUT / "art/_sets" / key / "4_Wardrobe" / family
            for path in sorted(folder.glob(f"{slug}-*.json")):
                stem = path.stem[len(slug) + 1:]
                obj = jload(path)
                if (len(owners[(family, stem)]) > 1 or stem in ELEMENT_KEEP_LOCAL.get(slug, set())
                        or "extends" in obj):
                    continue
                dest = HUMAN / "4_Wardrobe" / family / f"{stem}.json"
                assert not dest.exists(), dest
                body = json.loads(json.dumps(obj).replace("{HERO_DIR}", hero_dir))
                flavoured = stem in CLASS_FLAVOURED
                gate = {"class": [h["traits"]["class"]]} if flavoured else {"element": [element]}
                write(dest, {"when": {**gate, "sex": ["female"]}, **body})
                path.unlink()
                LOG["traitGated"].append({"item": f"4_Wardrobe/{family}/{stem}", "from": slug, **gate})


def flat_fields(obj):
    out = {}
    for k, v in obj.items():
        if k in SPECIAL or k in ("fill", "notes", "name", "aesthetic"):
            continue
        if k == "components" and isinstance(v, dict):
            out.update({f"components.{c}": cv for c, cv in v.items()})
        else:
            out[k] = v
    return out


def declare_fill(chars):
    """Fields every character changes leave the shared item as required per-character values (`fill`)."""
    for area in ("art", "animation"):
        sets = OUT / area / "_sets"
        files = [p for p in sets.rglob("*.json") if not p.name.startswith("_") and p.stem != p.parent.name]
        refs = collections.defaultdict(list)
        for p in files:
            obj = jload(p)
            if isinstance(obj.get("extends"), str):
                ext = obj["extends"].replace("\\", "/")
                if ext != obj["extends"]:
                    obj["extends"] = ext
                    write(p, obj)
                refs[ext].append((p, obj))
        for p in files:
            rel = p.relative_to(sets).parts
            if not re.match(r"^[0-7]_", rel[1]):
                continue  # set-level files only: <group>/<phase>/...
            group, rid = rel[0], "/".join(rel[1:])
            ext_key = posix(p.relative_to(OUT))
            extenders = refs.get(ext_key, [])
            members = [k for k, h in chars.items() if k.split("/")[0] == group and not h.get("proposalOnly")]
            holders = [k for k in members
                       if not (sets / k / folder_of(rid) / f"{k.rsplit('/', 1)[-1]}-{p.name}").exists()]
            if len(extenders) < 2 or len(holders) > 1:
                continue
            shared = jload(p)
            own = flat_fields(shared)
            fill = sorted(set.intersection(*(set(flat_fields(o)) for _, o in extenders)) & set(own))
            if not fill:
                continue
            for k in holders:
                slug = k.rsplit("/", 1)[-1]
                delta = {"extends": ext_key}
                for f in fill:
                    if f.startswith("components."):
                        delta.setdefault("components", {})[f.split(".", 1)[1]] = own[f]
                    else:
                        delta[f] = own[f]
                write(sets / k / folder_of(rid) / f"{slug}-{p.name}", delta)
            for f in fill:
                if f.startswith("components."):
                    shared["components"].pop(f.split(".", 1)[1])
                else:
                    shared.pop(f)
            shared["fill"] = fill
            write(p, shared)
            LOG["fill"].append({"shared": ext_key, "fill": fill, "extenders": len(extenders), "holderMoved": holders})


def move_tests_to_sovereign_test(chars):
    """sovereign-test is the permanent testing workspace: its own test files plus the generic heroes' experiments."""
    for key in [k for k in chars if k.startswith("sovereign-test/")]:
        for path in sorted((ROOT / "data/art/_sets" / key).rglob("*.json")):
            text = json.dumps(jload(path)).replace("data/art/_base_sets/female/", "art/_base_sets/human/")
            write(OUT / "art/_sets" / key / path.relative_to(ROOT / "data/art/_sets" / key), json.loads(text))
    dest_key = next(k for k in chars if k.startswith("sovereign-test/") and chars[k]["traits"].get("sex") == "female")
    slug = dest_key.rsplit("/", 1)[-1]
    src = ROOT / "data/art/_sets/sovereign-females/female/1_Alpha/1_Prime/custom"
    vid = ROOT / "data/animation/_sets/sovereign-females/female/7_Video/poses/female-video-prime-custom.json"
    for path in sorted(src.glob("*.json")) + [vid]:
        obj = json.loads(json.dumps(jload(path)).replace("female-alpha-prime", f"{slug}-alpha-prime")
                         .replace("female-video-prime", f"{slug}-video-prime"))
        for k in ("artId", "animId", "heroArt"):
            obj.pop(k, None)
        rel = path.relative_to(ROOT / "data").parts
        target = (OUT / rel[0] / "_sets" / dest_key / pathlib.Path(*rel[4:-1])
                  / path.name.replace("female-", f"{slug}-", 1))
        write(target, obj)
        LOG["movedToTest"].append({"from": posix(path.relative_to(ROOT)), "to": posix(target.relative_to(OUT))})
        stale = OUT / path.relative_to(ROOT / "data")
        if stale.exists():
            stale.unlink()


BRAND_KEY = "sovereign-territories/sovereign-territories"
ANGEL_CLASS_ARMOR = re.compile(r"(^|-)armor-(paladin-holy-plate|necromancer-vestments)$")


def subject_entry(key, obj):
    return {"directory": key, "identity": obj["identity"], "card": None, "traits": {}, "provenance": {},
            "subject": obj["kind"]}


def place_brand(chars):
    """The brand is its own subject: no character, traits, class or base set. Every file in its folder is a workflow."""
    for area in ("art", "animation"):
        if (OUT / area / "_base_sets/brand").exists():
            shutil.rmtree(OUT / area / "_base_sets/brand")
    src, dest = ROOT / "data/art/_sets" / BRAND_KEY, OUT / "art/_sets" / BRAND_KEY
    for path in sorted(src.rglob("*.json")):
        obj = {k: v for k, v in jload(path).items() if k not in ("artId", "heroArt", "kind")}
        write(dest / path.relative_to(src), obj)
    identity = jload(dest / "_hero.json")["identity"]
    (dest / "_hero.json").unlink()
    subject = {"kind": "brand", "identity": identity}
    write(dest / "_subject.json", subject)
    group = BRAND_KEY.split("/")[0]
    write(OUT / "art/_sets" / group / f"{group}.json", {"kind": "set", "subject": "brand"})
    chars[BRAND_KEY] = subject_entry(BRAND_KEY, subject)
    LOG["brand"] = {"subject": BRAND_KEY, "workflows": sum(
        len(list((ROOT / "data" / area / "_sets" / BRAND_KEY).rglob("*.json"))) for area in ("art", "animation"))}


def settle_angel_class_armor():
    """Angel class armour was a wardrobe test: retire the copies; the class owns the piece, so an Angel whose
    proposed class matches (Seraphine, Paladin) receives it through the class rule."""
    angels = OUT / "art/_sets/angel-primes"
    plate = angels / "4_Wardrobe/armor/wardrobe/armor-paladin-holy-plate.json"
    dest = HUMAN / "4_Wardrobe/armor/wardrobe/armor-paladin-holy-plate.json"
    assert not dest.exists(), dest
    write(dest, {**{k: v for k, v in jload(plate).items() if k != "when"}, "when": {"class": ["Paladin"]}})
    LOG["traitGated"].append({"item": "4_Wardrobe/armor/wardrobe/armor-paladin-holy-plate", "from": "angel-primes",
                              "class": ["Paladin"]})
    for path in sorted(angels.rglob("*.json")):
        if ANGEL_CLASS_ARMOR.search(path.stem):
            path.unlink()
            LOG["retired"].append(posix(path.relative_to(OUT)))
    prod = ROOT / "data/art/_sets/angel-primes"
    LOG["classSettled"] = [posix(p.relative_to(ROOT)) for p in sorted(prod.rglob("*.json"))
                           if ANGEL_CLASS_ARMOR.search(p.stem)]


def standardize(chars):
    retire_experiments()
    place_brand(chars)
    settle_angel_class_armor()
    restore_shared_pieces()
    element_gate_sisters(chars)
    declare_fill(chars)
    move_tests_to_sovereign_test(chars)


def discover(root=None):
    """Characters come from _hero.json files in the tree; no set-level hero map.

    v3a: no simulatedTraits; a simulated or test character's traits come from a labelled overlay identity."""
    root = root or OUT
    found = []
    for hp in sorted((root / "art/_sets").rglob("_hero.json")):
        key = hp.parent.relative_to(root / "art/_sets").as_posix()
        group = key.split("/")[0]
        base = jload(root / "art/_sets" / group / f"{group}.json")["bases"][0]
        h = jload(hp)
        # v3e: _hero.json names the production identity; a labelled overlay models a decided identity edit.
        found.append({"hrel": key, "heroart": v3h.overlay_for(root, key, h["identity"]), "base": base})
    chars = tm.characters(found)
    chars = {k: v for k, v in chars.items() if not v.get("proposalOnly")}
    for sp in sorted((root / "art/_sets").rglob("_subject.json")):
        key = sp.parent.relative_to(root / "art/_sets").as_posix()
        chars[key] = subject_entry(key, jload(sp))
    for key, h in chars.items():
        if h.get("identity") and "/" + v3h.IDENTITY_DIR + "/" in h["identity"]:
            h["overlay"] = tm.read(ROOT / h["identity"]).get("prototypeOverlay", {}).get("label")
            h["provenance"].update({k: "labelled prototype overlay identity" for k in
                                    tm.read(ROOT / h["identity"]).get("prototypeOverlay", {}).get("addedProfile", [])})
    return chars


def build_manifest(chars, sources, root=None):
    shares, share_errors = collect_shares(chars, root)
    manifest, skipped, info = {}, {}, {}
    for key, h in sorted(chars.items()):
        manifest[key], skipped[key], info[key] = expand_character(h, sources, shares, chars, root)
    not_applicable = classify_videos(manifest, chars)
    return {"manifest": manifest, "skipped": skipped, "info": info, "unavailable": not_applicable,
            "notApplicable": not_applicable, "shareErrors": share_errors}


class TempFiles:
    """Fixture files inside OUT for one proof; removed afterwards so the candidate tree stays clean."""

    def __init__(self):
        self.created, self.saved = [], {}

    def put(self, path, obj):
        if path.exists() and path not in self.saved and path not in self.created:
            self.saved[path] = path.read_bytes()
        elif not path.exists():
            self.created.append(path)
        write(path, obj)
        tm.resolve_file.cache_clear()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        for path in reversed(self.created):
            if path.exists():
                path.unlink()
            d = path.parent
            while d != OUT and d.exists() and not any(d.iterdir()):
                d.rmdir()
                d = d.parent
        for path, data in self.saved.items():
            path.write_bytes(data)
        tm.resolve_file.cache_clear()


# ---------- acceptance (fixtures removed after each proof) ----------

def acceptance(chars, sources, built):
    results = []
    man = built["manifest"]
    drak, nyx = "drakn-sisters/drakness", "angel-primes/female/nyxene"
    assert drak in chars and nyx in chars
    owner_root = OUT / "art/_sets" / drak
    shared = [v for k, v in man[nyx].items() if v.get("sharedFrom") == drak and k.startswith("art/")]
    sig = sorted(p for p in (owner_root / DEMO_SHARE["folder"]).glob("*.json") if not p.name.startswith("_"))
    own_sig = {re.sub(r"^nyxene-", "", p.stem) for p in
               (OUT / "art/_sets" / nyx / DEMO_SHARE["folder"]).glob("*.json")}
    expected = [p for p in sig if p.name != DEMO_SHARE["selfOnly"]]
    assert len(shared) == len(expected), (len(shared), [p.name for p in expected])
    assert all(v["id"].startswith("nyxene-") and v["id"].endswith("-as-drakness") for v in shared)
    hero_dir = lm.hero_dir_of(chars[drak]["identity"], "drakness")
    assert any(hero_dir in json.dumps(v["card"]) for v in shared), "owner {HERO_DIR} should resolve to Drakness"
    assert not any(v["id"].startswith("nyxene-scene-signature-holo") for v in man[nyx].values())
    same_named = sorted(re.sub(r"^drakness-", "", p.stem) for p in expected
                        if re.sub(r"^drakness-", "", p.stem) in own_sig)
    assert all(f"nyxene-{s}" in {v["id"] for v in man[nyx].values()} for s in same_named)
    results += ["named folder share reaches Nyxene with owner {HERO_DIR}",
                "borrowed outputs carry both names (nyxene-...-as-drakness)",
                "workflow-level self narrows one owner file back to Drakness",
                f"recipient's own same-named workflows coexist with borrowed ones: {same_named}"]
    with TempFiles() as t:
        borrowed = next(v for v in shared)
        rid = next(k for k, v in man[nyx].items() if v is borrowed)
        stem = pathlib.PurePosixPath(rid).stem
        t.put(OUT / "art/_sets" / nyx / folder_of(rid[4:]) / f"nyxene-{stem}.json", {"name": "Recipient override"})
        got = expand_character(chars[nyx], sources, collect_shares(chars)[0], chars)[0]
        assert got[rid]["origin"] == "local"
        results.append("a recipient-local file with the borrowed name overrides the borrowed workflow")
    with TempFiles() as t:
        hero = OUT / "art/_sets" / drak / "_hero.json"
        t.put(hero, {**jload(hero), "shareWith": ["sammara"]})
        other = owner_root / "5_Scenes/backstage" / "drakness-scene-backstage-fitting.json"
        sig_file = owner_root / DEMO_SHARE["folder"] / "drakness-scene-signature.json"
        assert declared_sharing(drak, "art", other)[0] == ["sammara"]
        assert declared_sharing(drak, "art", sig_file)[0] == ["nyxene"]
        assert declared_sharing(drak, "art", owner_root / DEMO_SHARE["folder"] / DEMO_SHARE["selfOnly"])[0] == []
        results.append("nearest declaration wins: _hero.json < folder _defaults < workflow")
    with TempFiles() as t:
        t.put(owner_root / "5_Scenes/story/_defaults.json", {"shareWith": ["nobody-at-all"]})
        errors = collect_shares(chars)[1]
        assert any(e["character"] == "nobody-at-all" and e["error"] == "unknown character" for e in errors)
        results.append("unknown shared name is an error")
    with TempFiles() as t:
        second = "drakn-sisters/drakneta"
        t.put(OUT / "art/_sets" / second / "5_Scenes/signature/drakneta-scene-lineup.json",
              {"shareWith": ["nyxene"], "name": "Second owner lineup"})
        shares, _ = collect_shares(chars)
        got = expand_character(chars[nyx], sources, shares, chars)
        ids = {v["id"] for v in got[0].values()}
        assert {"nyxene-scene-lineup-as-drakness", "nyxene-scene-lineup-as-drakneta"} <= ids, sorted(
            i for i in ids if "lineup" in i)
        results.append("two owners sharing same-named workflows yield distinct borrowed outputs")
    with TempFiles() as t:
        path = OUT / "animation/_base_sets/human/7_Video/proof"
        t.put(path / "video-proof-self.json", {"name": "Self-contained proof", "subject": "{Hero} walks a quiet hall."})
        t.put(path / "video-proof-missing.json", {"name": "Missing scene", "source": {"artCard": "{hero}-scene-never-made"}})
        nyx_only = sorted(v["id"] for v in man[nyx].values() if v["id"].startswith("nyxene-scene-")
                          and v["origin"] == "local" and v["id"].replace("nyxene-", "drakness-", 1)
                          not in {x["id"] for x in man[drak].values()})[0]
        t.put(path / "video-proof-other.json", {"name": "Other's scene",
                                                "source": {"artCard": nyx_only.replace("nyxene-", "{hero}-", 1)}})
        src = source_catalogs()
        both = {k: chars[k] for k in (drak, nyx)}
        b = build_manifest(both, src)
        d = b["manifest"][drak]
        selfv = d["animation/7_Video/proof/video-proof-self.json"]
        assert selfv.get("selfContained") and not selfv["errors"]
        assert d["animation/7_Video/proof/video-proof-missing.json"]["errors"][0]["error"] == \
            "referenced scene exists nowhere"
        assert "animation/7_Video/proof/video-proof-other.json" not in d
        assert any(u["output"].endswith("video-proof-other.json") for u in b["unavailable"][drak])
        assert "animation/7_Video/proof/video-proof-other.json" in b["manifest"][nyx]
        results += ["self-contained video needs no scene", "video naming a scene that exists nowhere is an error",
                    "video naming a scene unavailable to this character is skipped with info"]
    results += standardisation_proofs(chars, sources, man)
    return results


def standardisation_proofs(chars, sources, man):
    out = []
    core = "art/1_Alpha/4_Outfits/celestial/core/alpha-outfit-celestial-core.json"
    sis, ang = "drakn-sisters/draknora", "angel-primes/female/azaline"
    frames = LOG["celestialReduction"]["frames"]
    assert frames["skin-armor"].startswith("data/art/")  # v3e: the converted card names the repository home
    assert man[sis][core]["card"]["components"]["wearing"] == v3h.scratch_ref(frames["skin-armor"])  # one frame
    assert man[ang][core]["card"]["components"]["wearing"] == "data/art/wardrobe/armor/celestial/angelic-skin-armor.json"
    assert not any("celestial-experiment" in json.dumps(v["card"]) for k in man for v in man[k].values())

    def as_wrapper(card, hero_dir):  # the shared frame read with this Sister's design file = her old wrapper
        text = json.dumps(card)
        for piece, ref in frames.items():
            text = text.replace(v3h.scratch_ref(ref), f"{hero_dir}/armor/celestial-{piece}.json")
        return json.loads(text)
    for key in (sis, ang):
        slug = key.rsplit("/", 1)[-1]
        hero_dir = lm.hero_dir_of(chars[key]["identity"], slug)
        for item, (stem, _, _) in CELESTIAL.items():
            for pose in ("", "-a", "-3qg", "-3qr", "-crouch"):
                prod = jload(ROOT / f"data/art/_sets/{key}/1_Alpha/4_Outfits/celestial/{item}/{slug}-alpha-outfit-{stem}{pose}.json")
                v2 = as_wrapper(man[key][f"art/1_Alpha/4_Outfits/celestial/{item}/alpha-outfit-{stem}{pose}.json"]["card"],
                                hero_dir)
                assert (prod["components"], prod["template"]) == (v2["components"], v2["template"]), (key, item, pose)
    out.append("one shared celestial workflow; a Sister with a design file gets the shared frame read with her design, "
               "others the shared angelic piece")
    ember = "art/4_Wardrobe/armor/armor-ember-scale-halter.json"
    assert man[sis][ember]["origin"] == "base" and ember not in man["drakn-sisters/draknira"]
    gear = [man[k]["art/4_Wardrobe/armor/armor-battle-gear.json"] for k in (sis, "drakn-sisters/draknira")]
    assert all(g["origin"] != "base" for g in gear) and gear[0]["card"] != gear[1]["card"]
    out.append("Sister element pieces are base items selected by element (Fire reaches Draknora, not Draknira)")
    grave = "art/4_Wardrobe/armor/armor-grave-warden-harness.json"
    assert grave in man["drakn-sisters/drakness"] and grave not in man["angel-primes/female/nyxene"]
    out.append("class-flavoured Sister pieces follow class: Drakness's necromancer harness skips her element twin Nyxene")
    sig = "art/1_Alpha/3_Footwear/heels/signature/alpha-heels-signature.json"
    pumps = "art/1_Alpha/3_Footwear/heels/stiletto-pumps/alpha-heels-stiletto-pumps.json"
    assert man[sis][sig]["card"]["components"]["footwear"].endswith("draknora/footwear/signature-heels.json")
    assert sig not in man[ang] and pumps not in man[sis]
    assert man[ang][pumps]["card"]["components"]["footwear"] == "data/art/wardrobe/footwear/heels/stiletto-pumps.json"
    assert man[sis][sig]["id"] == "draknora-alpha-heels-signature"
    assert man[ang][pumps]["id"] == "azaline-alpha-heels-stiletto-pumps"
    owners = sorted(k for k in man if sig in man[k])
    assert len(owners) == 10 and all(k.startswith("drakn-sisters/") for k in owners), owners
    assert "art/1_Alpha/3_Footwear/heels/simple/alpha-heels-simple.json" in man[ang]
    out.append("heels: signature only for the 10 Sisters who own signature heels; everyone else gets "
               "heels/stiletto-pumps (no name hides a generic fallback)")
    test = [k for k in man if k.startswith("sovereign-test/")]
    assert len(test) == 2 and any("1_Prime/custom/" in o for k in test for o in man[k])
    assert not any("1_Prime/custom/" in o for o in man["sovereign-females/female"])
    out.append("Sovereign Test (Sarazin, Nizaras) is discovered from its set file and owns the test experiments")
    assert "animation/7_Video/poses/video-prime-custom.json" in man["sovereign-test/sarazin"]
    plate = "art/4_Wardrobe/armor/wardrobe/armor-paladin-holy-plate.json"
    paladins = [k for k, h in chars.items() if h["traits"].get("class") == "Paladin" and not h.get("proposalOnly")]
    assert paladins and all(plate in man[k] for k in paladins)
    assert "angel-primes/female/seraphine" in paladins
    necro = [k for k, h in chars.items() if h["traits"].get("class") == "Necromancer"]
    assert not any((plate in man[k] and k not in paladins)
                   or (o.endswith("necromancer-vestments.json") and k not in necro)
                   for k in man if k.startswith("angel-primes/") for o in man[k])
    out.append("class armour belongs to the class: Paladins (incl. Seraphine) get holy plate; other Angels get none")
    brand = man[BRAND_KEY]
    assert len(brand) == LOG["brand"]["workflows"] if LOG.get("brand") else brand, \
        (len(brand), collections.Counter(v["origin"] for v in brand.values()), sorted(brand)[:8])
    assert all(v["origin"] == "local" for v in brand.values()) and not (OUT / "art/_base_sets/brand").exists()
    out.append("the brand is its own subject: only its own workflows, no traits or base set")
    assert "art/1_Alpha/3_Footwear/barefoot/simple/alpha-barefoot-simple.json" in man[ang]
    out.append("barefoot/prime is named after its art: barefoot/simple")
    bad = [k for c in man for k in man[c] if "ponytail-test" in k or RETIRE_SUFFIX.search(pathlib.PurePosixPath(k).stem)
           and "/2_Studies/" in k]
    assert not bad, bad[:5]
    out.append("finished experiments are retired (ponytail-test, 2_Studies tuning variants)")
    lair = jload(OUT / "art/_sets/elder-dragons/5_Scenes/scene-lair.json")
    assert lair.get("fill"), "the lair should declare its per-dragon values"
    newcomer = {**copy.deepcopy(chars["elder-dragons/aquaria"]), "directory": "elder-dragons/newcomer"}
    got = expand_character(newcomer, sources)[0]
    assert set(got["art/5_Scenes/scene-lair.json"].get("missingFill", [])) == set(lair["fill"])
    assert not man["elder-dragons/aquaria"]["art/5_Scenes/scene-lair.json"].get("missingFill")
    out.append("a shared item declares the values every character fills; a newcomer without them is warned")
    return out


def celestial_parity(manifest):
    """Production celestial cards (21 characters x 4 pieces) rendered against the shared v2 workflow."""
    cards = []
    for path in sorted((ROOT / "data/art/_sets").glob("**/1_Alpha/4_Outfits/celestial/*/*.json")):
        rel = path.relative_to(ROOT / "data/art/_sets")
        slug = path.parents[4].name
        hrel = rel.parent.parent.parent.parent.parent.as_posix()
        if not RETIRE_SUFFIX.search(path.stem) and re.search(r"-(3qg|3qr|crouch|a)$", path.stem) is None:
            orig = jload(path)
            cards.append({"area": "art", "hrel": hrel, "folder": "/".join(rel.parts[-5:-1]),
                          "stem": path.stem.replace(slug, "{hero}", 1), "file": path.name,
                          "heroart": orig.get("heroArt"), "orig": orig})
    return prompt_parity(cards, manifest)


# ---------- parity ----------

def early_parity(sources):
    expected = items.resolve(OLD_ITEMS, jload(OLD_ITEMS / "poses.json"))
    prefix = "art/_base_sets/human/"
    log = LOG["renamed"] or jload(OUT / "_analysis/transforms.json").get("renamed", [])
    renamed = {r["from"][len(prefix):]: r["to"][len(prefix):] for r in log if r["from"].startswith(prefix)}
    def moved(rel, card):
        if rel not in renamed:
            return rel, card
        old, new = pathlib.PurePosixPath(rel).stem, pathlib.PurePosixPath(renamed[rel]).stem
        return renamed[rel], json.loads(json.dumps(card).replace(re.sub(r"-(3qg|3qr|crouch|a)$", "", old),
                                                                 re.sub(r"-(3qg|3qr|crouch|a)$", "", new)))
    expected = {sex: dict(moved(rel, card) for rel, card in by.items()) for sex, by in expected.items()}
    result = {}
    for sex in SEXES:
        h = {"directory": "parity/" + sex, "identity": None, "traits": {"sex": sex, "bodyType": "humanoid"}}
        got = expand_character(h, sources)[0]
        got = {k[4:]: v for k, v in got.items() if k.startswith("art/") and re.match(r"^[0-3]_", k[4:])}
        missing, different, retired = [], [], []
        for rel, card in expected[sex].items():
            clean = lm.denorm({k: v for k, v in card.items() if k != "kind"}, sex, "{HERO_DIR}", {})
            clean = v3e.approved_expected(sex, rel, clean)  # v3e: the one approved negative cleanup
            p = pathlib.PurePosixPath(rel)
            if rel not in got and (RETIRE_DIRS & set(p.parts) or RETIRE_SUFFIX.search(p.stem)):
                retired.append(rel)
            elif rel not in got:
                missing.append(rel)
            elif not m.same(clean, got[rel]["card"]):
                different.append(rel)
        added = sorted(set(got) - set(expected[sex]))
        result[sex] = {"expected": len(expected[sex]), "candidate": len(got), "missing": missing,
                       "different": different, "retired": retired, "addedCount": len(added), "added": added}
    return result


def prompt_parity(cards, manifest):
    sys.path.insert(0, str(ROOT / "tools/generators"))
    import gen_animation
    import gen_prompt
    v2 = {}
    rows = []
    moved_log = LOG["movedToTest"] or jload(OUT / "_analysis/transforms.json").get("movedToTest", [])
    moved = {m["from"]: m["to"] for m in moved_log}
    settled = set(LOG.get("classSettled") or jload(OUT / "_analysis/transforms.json").get("classSettled", []))
    for c in cards:
        rid = c["area"] + "/" + c["folder"] + "/" + lm.base_stem(c["stem"]) + ".json"
        got = manifest.get(v3h.GENERIC_RENAME.get(c["hrel"], c["hrel"]), {}).get(rid)
        path = f"data/{c['area']}/_sets/{c['hrel']}/{c['folder']}/{c['file']}"
        if got is not None:
            idk = "artId" if c["area"] == "art" else "animId"
            v2[path] = {idk: c["orig"][idk], "heroArt": c["heroart"], **copy.deepcopy(got["card"])}
        rows.append((c, path, got))
    captured, mode = {}, {"v2": False, "frame": None}
    saved = (gen_prompt.load_card, gen_prompt.write_prompt, gen_animation.load, gen_prompt.load_json)

    def load_card(p):
        k = posix(p)
        return copy.deepcopy(v2[k]) if mode["v2"] and k in v2 else saved[0](p)

    def write_prompt(prompt, text, dry_run=False, note=""):
        captured["text"] = text
        return "captured"

    def anim_load(p):
        k = posix(p)
        return copy.deepcopy(v2[k]) if mode["v2"] and k in v2 else saved[2](p)

    def load_json(p):  # v3a: the shared celestial frame read for the hero being rendered
        if mode["frame"] and "/hero-frame/" in posix(p):
            return v3h.frame_text(p, *mode["frame"])
        return saved[3](p)

    gen_prompt.load_card, gen_prompt.write_prompt, gen_animation.load = load_card, write_prompt, anim_load
    gen_prompt.load_json = load_json
    art_sources = gen_animation.art_source_paths()
    # v3a rename: the candidate's evette-/kris- artCard stems name the same production art as female-/male- (harness
    # alias in memory; production paths are unchanged, so the rendered video prompt is comparable).
    for old_key, new_key in v3h.GENERIC_RENAME.items():
        old_slug, new_slug = old_key.rsplit("/", 1)[1], new_key.rsplit("/", 1)[1]
        for stem, path in list(art_sources.items()):
            if stem.startswith(old_slug + "-") and f"/_sets/{old_key}/" in str(path).replace("\\", "/"):
                art_sources.setdefault(new_slug + stem[len(old_slug):], path)

    def render(c, path):
        captured.clear()
        try:
            if c["area"] == "art":
                gen_prompt.generate(path)
            else:
                gen_animation.generate(path, art_sources=art_sources)
            return captured.get("text")
        except SystemExit as e:
            return f"ERROR {e}"

    counts, samples, causes = collections.Counter(), collections.defaultdict(list), collections.Counter()
    try:
        for c, path, got in rows:
            if got is None and path in settled:
                counts["classSettled"] += 1
                samples["classSettled"].append(path)
                continue
            if got is None and path in moved:
                counts["movedToTest"] += 1
                samples["movedToTest"].append(f"{path} -> {moved[path]}")
                continue
            if got is None:
                counts["notSelected"] += 1
                samples["notSelected"].append(path)
                continue
            mode["v2"], mode["frame"] = False, None
            a = render(c, path)
            mode["v2"] = True
            mode["frame"] = (got.get("heroDir", "{HERO_DIR}"), got.get("heroDir", "{hero}").rsplit("/", 1)[-1])
            b = render(c, path)
            if a == b:
                counts["identical"] += 1
                continue
            if sorted(a.splitlines()) == sorted(b.splitlines()):
                kind = "lineOrderOnly"
            elif str(b).startswith("ERROR"):
                kind = "candidateError"
            else:
                kind = "contentDiffers"
            counts[kind] += 1
            orig = {k: v for k, v in c["orig"].items() if k not in {"heroArt", "artId", "animId"}}
            fields = sorted(k for k in orig.keys() | got["card"].keys() if orig.get(k) != got["card"].get(k))
            first = next((i for i, (x, y) in enumerate(zip(a.splitlines(), b.splitlines())) if x != y), None)
            la, lb = set(a.splitlines()), set(b.splitlines())
            cause = v3r.parity_cause(c, orig, got, v3h.GENERIC_RENAME, LOG)
            causes[cause] += 1
            samples[kind].append({"card": path, "fields": fields, "cause": cause,
                                  "componentOrderChanged": m.order_of(orig) != m.order_of(got["card"]),
                                  "firstDiff": None if first is None else
                                  [a.splitlines()[first][:200], b.splitlines()[first][:200]],
                                  "removed": sorted(x[:200] for x in la - lb),
                                  "added": sorted(x[:200] for x in lb - la)})
    finally:
        gen_prompt.load_card, gen_prompt.write_prompt, gen_animation.load = saved[:3]
        gen_prompt.load_json = saved[3]
    return {"counts": dict(counts), "differenceCauses": dict(causes),
            "samples": {k: [{x: y for x, y in s.items() if x not in {"removed", "added"}}
                            if isinstance(s, dict) else s for s in v[:40]] for k, v in samples.items()},
            "sampleTotals": {k: len(v) for k, v in samples.items()},
            "all": {k: v for k, v in samples.items() if k in {"contentDiffers", "lineOrderOnly", "candidateError"}}}


# ---------- simulations ----------

def totals(built):
    return {k: len(v) for k, v in built["manifest"].items()}


def phase_counts(outs):
    return dict(collections.Counter(k.split("/")[1] for k in outs))


def simulations(chars, sources, base_built):
    sims = {}
    before = totals(base_built)
    humanoids = [k for k, h in chars.items() if h["traits"].get("bodyType") == "humanoid" and not h.get("proposalOnly")]
    # 1. One new pose catalog entry; v3a: its explicit when is binding (the female-only entry skips males).
    CATALOG_OVERLAY["kneel"] = {"suffix": "-kneel", "components": {"view": "data/art/studio/views/body/standing-a-pose.json"},
                                "fields": {"edit_name": "Studio kneel (simulated)"}, "when": {"sex": ["female"]}}
    try:
        after = build_manifest(chars, sources)
    finally:
        CATALOG_OVERLAY.clear()
    gained = {k: after_n - before[k] for k, after_n in totals(after).items() if after_n != before[k]}
    by_sex = collections.Counter(str(chars[k]["traits"].get("sex")).lower() for k in gained)
    males = [k for k in humanoids if str(chars[k]["traits"].get("sex")).lower() == "male"]
    sims["addPose"] = {"editsNeeded": 1, "edit": "one entry in art/_base_sets/human/poses.json",
                       "charactersGaining": len(gained), "humanoids": len(humanoids),
                       "newWorkflowsTotal": sum(gained.values()),
                       "perCharacter": sorted(set(gained.values())), "gainingBySex": dict(by_sex),
                       "malesSkippedByBindingWhen": sum(1 for k in males if k not in gained),
                       "note": "Every 'poses': 'all' primary gains the pose where its when fits; a pose without "
                               "when reaches everyone (misfits warn through the piece audit)."}
    # 2. Background: no family selects backgrounds; adding one reaches nothing until a workflow names it.
    pinned = collections.Counter()
    for area in ("art", "animation"):
        for p in (OUT / area).rglob("*.json"):
            if '"background"' in p.read_text(encoding="utf-8"):
                pinned[area] += 1
    sims["addBackground"] = {"editsNeeded": 1, "reaches": 0, "filesNamingBackgroundExplicitly": dict(pinned),
                             "proposal": "only a family that declares 'items' over a backgrounds folder (e.g. a "
                                         "studio-backdrop study) would cascade; scenes keep pinned backgrounds"}
    # 3. A new athletic wardrobe item.
    item = OUT / "_analysis/fixtures/items/simulated-racer-two-piece.json"
    write(item, {"name": "Simulated racer two-piece", "kind": "wearing", "tags": ["female"],
                 "description": "simulated fixture item"})
    ITEM_OVERLAY["data/art/wardrobe/swimwear/athletic"] = [item]
    try:
        after = build_manifest(chars, source_catalogs())
    finally:
        ITEM_OVERLAY.clear()
    gained = {k: n - before[k] for k, n in totals(after).items() if n != before[k]}
    new_outputs = sorted({o for outs in after["manifest"].values() for o, v in outs.items()
                          if "simulated-racer" in o})
    sims["addWardrobeItem"] = {"editsNeeded": 1, "edit": "one item file in data/art/wardrobe/swimwear/athletic",
                               "charactersGaining": len(gained), "newWorkflowsTotal": sum(gained.values()),
                               "outputs": new_outputs}
    # 4/6. A new set with two characters, a shared set scene and one owner-only signature.
    group = "sovereign-rivals"
    female = next(k for k in humanoids if chars[k]["traits"].get("sex", "").lower() == "female"
                  and k.startswith("sovereign-females"))
    male = next(k for k in humanoids if chars[k]["traits"].get("sex", "").lower() == "male"
                and k.startswith("drakn-bound"))
    vaela, vaela_ident = v3h.overlay_identity(OUT, f"{group}/female/vaela", chars[female]["identity"],
                                              {"race": "Human", "class": "Paladin", "sex": "Female"},
                                              "simulated character (no card)")
    morvith, morvith_ident = v3h.overlay_identity(OUT, f"{group}/male/morvith", chars[male]["identity"],
                                                  {"race": "Dark Elf", "class": "Necromancer", "sex": "Male"},
                                                  "simulated character (no card)")
    files = {
        f"art/_sets/{group}/{group}.json": {"kind": "set", "bases": ["human"]},
        posix(vaela.relative_to(OUT)): vaela_ident,
        posix(morvith.relative_to(OUT)): morvith_ident,
        f"art/_sets/{group}/female/vaela/_hero.json": {"identity": posix(vaela.relative_to(ROOT))},
        f"art/_sets/{group}/male/morvith/_hero.json": {"identity": posix(morvith.relative_to(ROOT))},
        f"art/_sets/{group}/5_Scenes/rivals/scene-rival-standoff.json": {
            "name": "Rival standoff",
            "components": {"background": "data/art/backgrounds/studio/light-grey-seamless.json"}},
        f"art/_sets/{group}/5_Scenes/rivals/scene-oath-of-light.json": {
            "when": {"class": ["Paladin"]}, "name": "Oath of light"},
        f"art/_sets/{group}/female/vaela/5_Scenes/signature/vaela-scene-signature-blade.json": {
            "name": "Vaela signature blade"},
        f"animation/_sets/{group}/7_Video/rivals/video-rival-standoff.json": {
            "name": "Rival standoff video", "source": {"artCard": "{hero}-scene-rival-standoff"}},
    }
    with TempFiles() as t:
        for rel, obj in files.items():
            t.put(OUT / rel, obj)
        all_chars = discover()
        all_chars.update({k: v for k, v in chars.items() if v.get("proposalOnly")})
        new = {k: v for k, v in all_chars.items() if k.startswith(group + "/")}
        built = build_manifest(all_chars, source_catalogs())
        report = {}
        for k in sorted(new):
            outs = built["manifest"][k]
            report[k] = {"traits": new[k]["traits"], "workflows": len(outs), "phases": phase_counts(outs),
                         "origins": dict(collections.Counter(v["origin"] for v in outs.values())),
                         "setScenes": sorted(o for o in outs if "/rivals/" in o),
                         "local": sorted(o for o, v in outs.items() if v["origin"] == "local"),
                         "errors": sum(bool(v["errors"]) for v in outs.values()),
                         "warnings": sum(bool(v["warnings"]) for v in outs.values())}
        unchanged = all(len(built["manifest"][k]) == before[k] for k in before)
    sims["newSet"] = {"filesAdded": len(files), "files": list(files), "characters": report,
                      "existingCharactersUnchanged": unchanged,
                      "note": "Traits come from labelled scratch overlay identities (no simulatedTraits)."}
    return sims


def drift_report():
    rows = collections.Counter()
    examples = collections.defaultdict(list)
    for area in ("art", "animation"):
        for p in sorted((OUT / area / "_sets").rglob("*.json")):
            rel = p.relative_to(OUT / area / "_sets")
            if p.name.startswith("_") or len(rel.parts) < 3:
                continue
            obj = jload(p)
            if "extends" not in obj:
                continue
            level = "set" if re.match(r"^[0-7]_", rel.parts[1]) else "character"
            phase = next(x for x in rel.parts if re.match(r"^[0-7]_", x))
            for k, v in obj.items():
                if k in ("extends", "shareWith"):
                    continue
                for k2, v2 in (v.items() if isinstance(v, dict) else [(None, v)]):
                    key = (k,) if k2 is None else (k, k2)
                    kind = lm.classify(key, lm.NULL if v2 is None else json.dumps(v2))
                    rows[(level, phase, kind)] += 1
                    if len(examples[(level, kind)]) < 5:
                        examples[(level, kind)].append(posix(p.relative_to(OUT)))
    return {"deviationsFromBase": [{"level": a, "phase": b, "kind": c, "fields": n}
                                   for (a, b, c), n in sorted(rows.items())],
            "examples": {f"{a}:{b}": v for (a, b), v in sorted(examples.items())}}


def count_tree(root, areas=("art", "animation")):
    counts = collections.Counter()
    for base in ([root / a for a in areas if (root / a).exists()] if areas else [root]):
        for p in base.rglob("*.json"):
            phase = next((x for x in p.relative_to(base).parts if re.match(r"^[0-7]_", x)), "other")
            counts[phase] += 1
    return dict(sorted(counts.items()))


def comparison(sims):
    prod = collections.Counter()
    for sub in ("data/art/_sets", "data/art/_base_sets", "data/animation/_sets", "data/animation/_base_sets"):
        root = ROOT / sub
        if root.exists():
            for phase, n in count_tree(root, ()).items():
                prod[phase] += n
    sib = sum(1 for p in (ROOT / "data/art").rglob("*.json")
              if re.search(r"-(3qg|3qr|crouch)\.json$", p.name) and "_sets" in p.parts)
    return {
        "sourceFilesByPhase": {
            "production": dict(sorted(prod.items())),
            "subscriptionPrototype": {"early(out_items)": count_tree(SCRATCH / "out_items", ()),
                                      "later(out_later)": count_tree(SCRATCH / "out_later")},
            "traitV1": count_tree(SCRATCH / "out_compatibility"),
            "pipelineV2": count_tree(OUT)},
        "editsToAdd": {
            "pose": {"production": f"a sibling file per primary per set/hero (today {sib} -3qg/-3qr/-crouch files)",
                     "subscriptionPrototype": "edit each poses list that should include it (14 lists, drifted)",
                     "traitV1": "same as subscription: lists and sibling files remain",
                     "pipelineV2": "1 catalog entry; " + str(sims["addPose"]["newWorkflowsTotal"]) + " workflows appear"},
            "wardrobeItem": {"production": "a recipe copy per hero folder",
                             "subscriptionPrototype": "1 item file for 4_Outfits; 3_Layers still hand-listed",
                             "traitV1": "same as subscription",
                             "pipelineV2": "1 item file; " + str(sims["addWardrobeItem"]["newWorkflowsTotal"])
                                           + " workflows across 4_Outfits and 3_Layers"},
            "character": {"production": "copy every phase tree into the new hero folder",
                          "subscriptionPrototype": "_hero.json include list per hero",
                          "traitV1": "add to the set's heroes map; traits select the rest",
                          "pipelineV2": "1 _hero.json (identity) in the new character folder"},
            "rivalShare": {"production": "copy files into the recipient's folder",
                           "subscriptionPrototype": "not supported",
                           "traitV1": "not supported (owner-only)",
                           "pipelineV2": "1 'shareWith' line on _hero.json, a folder _defaults.json or one workflow"},
        },
    }


# ---------- main ----------

def evaluate(chars, cards, nonhuman):
    sources = source_catalogs()
    discovered = discover()
    observed = {k: v for k, v in chars.items() if not v.get("proposalOnly")}
    assert {k: v for k, v in discovered.items() if not v.get("proposalOnly")} == observed, \
        "_hero.json discovery must reproduce the observed characters"
    built = build_manifest(chars, sources)
    man = built["manifest"]
    tests = acceptance(chars, sources, built)
    parity = early_parity(sources)
    for sex, r in parity.items():
        assert not r["missing"] and not r["different"], {sex: {k: r[k][:5] for k in ("missing", "different")}}
    print("v3a: diagnostics, orphan scan and proofs...")
    v3 = v3_reports(chars, sources, built)
    report = []
    for key, h in sorted(chars.items()):
        outs = man[key]
        write(OUT / "_analysis/selections" / (key + ".json"), {
            "character": h, "excludedReasons": dict(built["skipped"][key]), "info": built["info"][key],
            "notApplicableVideos": built["notApplicable"].get(key, []),
            "diagnosticsByCause": v3["diagnostics"]["perCharacter"].get(key, {}),
            "selected": [{"output": k, **{a: b for a, b in v.items() if a != "card"}} for k, v in outs.items()]})
        report.append({"character": key, "proposalOnly": h.get("proposalOnly", False), "phases": phase_counts(outs),
                       "selected": len(outs), "local": sum(v["origin"] == "local" for v in outs.values()),
                       "shared": sum(v["origin"] == "shared" for v in outs.values()),
                       "selfContainedVideos": sum(bool(v.get("selfContained")) for v in outs.values()),
                       "warnings": sum(bool(v["warnings"]) for v in outs.values()),
                       "errors": sum(bool(v["errors"]) for v in outs.values())})
    def renamed(c):  # v3a generic-hero rename: production female/male keys and stems map to evette/kris
        key, stem = c["hrel"], c["file"][:-5]
        if key in v3h.GENERIC_RENAME:
            old_slug, new_key = key.rsplit("/", 1)[1], v3h.GENERIC_RENAME[key]
            key, stem = new_key, re.sub(rf"^{old_slug}-", new_key.rsplit("/", 1)[1] + "-", stem)
        return key, c["area"], c["folder"], stem

    old = {renamed(c) for c in cards}
    new = {(key, rid.split("/", 1)[0], rid.split("/", 1)[1].rsplit("/", 1)[0], v["id"])
           for key, outs in man.items() if not key.startswith("proposed/") for rid, v in outs.items()
           if v["origin"] != "shared" and rid.split("/")[1] in lm.PHASES}
    write(OUT / "_analysis/coverage-diff.json", {
        "baseline": len(old), "candidate": len(new), "added": len(new - old), "removed": len(old - new),
        "removedSources": [list(x) for x in sorted(old - new)][:200]})
    print("prompt parity: rendering production and candidate prompts in memory...")
    prompts = prompt_parity(cards, man)
    write(OUT / "_analysis/prompt-parity.json", prompts)
    celestial = celestial_parity(man)
    write(OUT / "_analysis/celestial-parity.json", celestial)
    print("celestial parity:", celestial["counts"])
    print("v3b: reports and explained parity...")
    v3b = v3b_reports.run(sys.modules[__name__], chars, cards, built, prompts, v3["diagnostics"])
    print("v3e: reports and proofs...")
    v3e_summary = v3e.report(sys.modules[__name__], chars, sources, built)
    sims = simulations(chars, sources, built)
    write(OUT / "_analysis/simulations.json", sims)
    write(OUT / "_analysis/drift.json", drift_report())
    comp = comparison(sims)
    write(OUT / "_analysis/comparison.json", comp)
    write(OUT / "_analysis/transforms.json", LOG)
    result = {"acceptance": tests, "earlyParity": {s: {k: (v if not isinstance(v, list) else len(v))
                                                       for k, v in r.items()} for s, r in parity.items()},
              "promptParity": prompts["counts"], "promptDifferenceCauses": prompts["differenceCauses"],
              "celestialParity": celestial["counts"], "celestialDifferenceCauses": celestial["differenceCauses"],
              "coverage": {"baseline": len(old), "candidate": len(new),
                           "added": len(new - old), "removed": len(old - new)},
              "shareErrors": built["shareErrors"], "nonhumanEarlyLocal": nonhuman,
              "v3a": v3["summary"], "v3b": v3b, "v3e": v3e_summary,
              "selected": sum(r["selected"] for r in report), "characters": report,
              "sourceFiles": comp["sourceFilesByPhase"]["pipelineV2"]}
    write(OUT / "_analysis/report.json", result)
    write(OUT / "_analysis/early-parity.json", parity)
    print(json.dumps({k: v for k, v in result.items() if k != "characters"}, indent=1)[:9000])
    failed = [p["proof"] for p in v3["proofs"] if not p["holds"]]
    assert not failed, f"v3a proofs failed: {failed}"
    assert not v3["diagnostics"]["checkProblems"], v3["diagnostics"]["checkProblems"]
    assert not prompts["counts"].get("candidateError"), f"{prompts['counts']['candidateError']} candidate prompts fail to render"
    return result


def outfit_item_review(manifest, chars):
    """Outfit items by audience after the folder gates went: which reach males and which no longer reach females.
    The audience follows piece tags, so an untagged female-looking item reaching males is a data-tagging review item."""
    by_sex = collections.defaultdict(set)
    for key, outs in manifest.items():
        sex = str(chars[key]["traits"].get("sex") or "").lower()
        if sex in SEXES:
            by_sex[sex] |= {k.split("/")[4] for k in outs if k.startswith("art/1_Alpha/4_Outfits/") and k.count("/") >= 5}
    v2 = SCRATCH.parent / "prototype-final/out_pipeline/_analysis/selections"
    v2_female = set()
    for path in (v2.rglob("*.json") if v2.is_dir() else []):
        d = jload(path)
        if str(d["character"]["traits"].get("sex") or "").lower() == "female":
            v2_female |= {s["output"].split("/")[4] for s in d["selected"]
                          if s["output"].startswith("art/1_Alpha/4_Outfits/") and s["output"].count("/") >= 5}
    pieces = {p.stem: p for p in (ROOT / "data/art/wardrobe").rglob("*.json")}
    tags = lambda name: sorted(v3r.piece_tags(v3h.rel_root(pieces[name]))) if name in pieces else None  # noqa: E731
    return {"outfitItemsReachingMales": {n: tags(n) for n in sorted(by_sex["male"])},
            "outfitItemsNoLongerReachingFemales": {n: tags(n) for n in sorted(v2_female - by_sex["female"])}}


def v3_reports(chars, sources, built):
    """v3a reports written to _analysis: diagnostics by cause, proofs, rename map, orphans, element variety."""
    import v3_proofs
    retired = LOG["celestialReduction"]["retired"]
    diagnostics = v3r.diagnose(OUT, chars, built, retired, v3b_reports.extra_diagnostics(built))
    write(OUT / "_analysis/diagnostics.json", diagnostics)
    proofs = v3_proofs.run(sys.modules[__name__], chars, sources, built)
    proofs += v3_proofs.rules(sys.modules[__name__], chars, sources, built)
    write(OUT / "_analysis/v3a-proofs.json", proofs)
    rows = v3h.rename_map(LOG, OUT) + LOG["v3b"]["boundRenames"]["files"]  # v3b: Bound folders -> slugs
    renames = {"map": rows, **v3h.apply_rename_map(rows)}
    write(OUT / "_analysis/rename-map.json", renames)
    write(OUT / "_analysis/element-variety.json", v3h.element_variety(built, chars, LOG["traitGated"]))
    write(OUT / "_analysis/video-scope.json", {
        "notApplicableByCharacter": {k: len(v) for k, v in built["notApplicable"].items() if v},
        "notApplicableTotal": sum(len(v) for v in built["notApplicable"].values()),
        "baseVideosRelyingOnLocalScenes": v3r.scene_local_base_videos(built["manifest"], built["notApplicable"]),
        "borrowedVideos": sum(1 for outs in built["manifest"].values() for v in outs.values()
                              if v.get("followsScene") == "borrowed"),
        "scenesThatExistNowhere": sum(1 for outs in built["manifest"].values() for v in outs.values()
                                      for e in v["errors"] if e["error"] == "referenced scene exists nowhere")})
    before = v3r.alpha_outfit_counts(SCRATCH.parent / "prototype-final/out_pipeline/_analysis/selections") \
        if (SCRATCH.parent / "prototype-final/out_pipeline/_analysis/selections").is_dir() else {}
    after = collections.defaultdict(lambda: {"characters": 0, "alpha": 0, "outfits": 0})
    for key, outs in built["manifest"].items():
        h = chars[key]
        sex = str(h["traits"].get("sex") or "").lower()
        if sex in SEXES and h["traits"].get("bodyType") == "humanoid" and not h.get("proposalOnly"):
            after[sex]["characters"] += 1
            after[sex]["alpha"] += sum(k.startswith("art/1_Alpha/") for k in outs)
            after[sex]["outfits"] += sum(k.startswith("art/1_Alpha/4_Outfits/") for k in outs)
    audience = {"v2(prototype-final)": before, "v3a": dict(after), "transform": LOG["outfitAudience"],
                **outfit_item_review(built["manifest"], chars)}
    write(OUT / "_analysis/outfit-audience.json", audience)
    summary = {
        "diagnostics": diagnostics["bySeverity"],
        "proofs": {p["proof"]: {"holds": p["holds"], "characterFiles": p["filesTouched"]["characterFiles"]}
                   for p in proofs},
        "outfitAudience": {"v2": before, "v3a": dict(after)},
        "orphans": {k: v for k, v in diagnostics["orphans"].items() if not isinstance(v, list)},
        "nizaras": diagnostics["slugs"]["nizaras"],
        "renameMap": {k: v for k, v in renames.items() if k != "map"},
        "celestialReduction": {k: v for k, v in LOG["celestialReduction"].items() if k != "retired"},
        "setDefaultRepetition": v3h.set_default_repetition(OUT),
        "checkProblems": diagnostics["checkProblems"],
    }
    write(OUT / "_analysis/v3a-summary.json", summary)
    return {"diagnostics": diagnostics, "proofs": proofs, "summary": summary}


def check():
    before = tm.fingerprint()
    if jload(OUT / "_analysis/input-fingerprint.json") != before:
        raise ValueError("Inputs changed; preserved output belongs to another input revision")
    chars = jload(OUT / "_analysis/characters.json")
    for p in OUT.rglob("*.json"):
        jload(p)
    sources = source_catalogs()
    built = build_manifest(chars, sources)
    total = 0
    for key, outs in built["manifest"].items():
        saved = jload(OUT / "_analysis/selections" / (key + ".json"))
        assert {k: v["id"] for k, v in outs.items()} == {v["output"]: v["id"] for v in saved["selected"]}, key
        total += len(outs)
    parity = early_parity(sources)
    assert all(not r["missing"] and not r["different"] for r in parity.values())
    retired = jload(OUT / "_analysis/transforms.json")["celestialReduction"]["retired"]
    diagnostics = v3r.diagnose(OUT, chars, built, retired, v3b_reports.extra_diagnostics(built))
    saved_causes = {(c["severity"], c["cause"]): c["count"] for c in jload(OUT / "_analysis/diagnostics.json")["causes"]}
    now_causes = {(c["severity"], c["cause"]): c["count"] for c in diagnostics["causes"]}
    assert saved_causes == now_causes, "diagnostics differ from the preserved build"
    assert tm.fingerprint() == before
    if diagnostics["checkProblems"]:
        raise SystemExit("Check failed: " + "; ".join(diagnostics["checkProblems"]))
    print(f"Read-only check passed: {total} selections reproduced; early parity holds; inputs unchanged; "
          f"diagnostics reproduced ({diagnostics['bySeverity'].get('ERROR', {}) or 'no'} errors).")


def main():
    if "--check" in sys.argv:
        check()
        return
    before = tm.fingerprint()
    if OUT.exists():
        raise FileExistsError(f"Preserving existing evidence: {OUT}; use --check")
    cards, _ = lm.load_cards()
    chars, nonhuman = build_tree(cards)
    write(OUT / "_analysis/characters.json", chars)
    evaluate(chars, cards, nonhuman)
    assert tm.fingerprint() == before, "Repository data or earlier scratch evidence changed"
    write(OUT / "_analysis/input-fingerprint.json", before)


if __name__ == "__main__":
    main()
