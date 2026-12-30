"""Prototype stage 2 (scratch, read-only on data/art): item lists and label defaults for 1_Alpha/4_Outfits.

Builds tmp/base_model/out_items from model.py's proven tree, replacing the 4_Outfits subtree with:
- 4_Outfits/_defaults.json: the majority outfit frame (slot order declared once), "itemRecipe": "alpha-outfit-{item}".
- <category>/_defaults.json: majority deltas plus "items": "<wardrobe dir>/*" and, in parity mode, "exclude": [...].
- Recipe files only where a garment differs from its category (refinement) or is not a wardrobe item (standalone).

Rules prototyped:
- "items" is folder-local (does not cascade). Each matching item, minus "exclude", becomes a virtual recipe at
  <category>/<item>/<itemRecipe>.json with components.wearing = the item. A file at that path refines it (extends).
  A file elsewhere is a standalone recipe.
- Label default: a recipe with components.wearing and no edit_name takes the item's "name" (before pose labels).
- Majority defaults: a folder default is the most common value among its recipes, so one odd garment no longer
  pushes the frame down into every sibling.
Then an independent resolver expands the tree and compares every female and male recipe with today's.
"""
import collections
import copy
import json
import pathlib
import shutil
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import SCRATCH  # noqa: E402

import model as m

OUT = SCRATCH / "out_items"
OUTFITS = "1_Alpha/4_Outfits"
SPECIAL = ("items", "exclude", "itemRecipe", "inherit")
WARDROBE = "data/art/wardrobe/"


def item_name(path):
    return json.loads((m.ROOT / path).read_text(encoding="utf-8")).get("name")


def item_tags(path):
    return {str(t).lower() for t in json.loads((m.ROOT / path).read_text(encoding="utf-8")).get("tags", [])}


# ---------- resolver ----------
def chain_levels(tree, folder):
    levels, d = [], tree / folder if folder else tree
    while True:
        if (d / "_defaults.json").exists():
            levels.append(json.loads((d / "_defaults.json").read_text(encoding="utf-8")))
        if d == tree:
            break
        d = d.parent
    return list(reversed(levels))


def plain(level):
    return {k: v for k, v in level.items() if k not in SPECIAL}


def finish_labeled(state, labeled):
    card = m.finish(state)
    wearing = card.get("components", {}).get("wearing")
    if labeled and "edit_name" not in card and wearing and wearing.startswith("data/art/"):
        card["edit_name"] = item_name(wearing)
    return card


def resolve(tree, catalog):
    sources = {}
    for p in sorted(tree.rglob("*.json")):
        if p.name in ("_defaults.json", "poses.json"):
            continue
        sources[p.relative_to(tree).as_posix()] = [json.loads(p.read_text(encoding="utf-8"))]
    for d in sorted(tree.rglob("_defaults.json")):
        spec = json.loads(d.read_text(encoding="utf-8"))
        if "items" not in spec:
            continue
        folder = d.parent.relative_to(tree).as_posix()
        pattern = next(lv["itemRecipe"] for lv in reversed(chain_levels(tree, folder)) if "itemRecipe" in lv)
        glob_dir = spec["items"].rstrip("/*")
        for item in sorted((m.ROOT / glob_dir).glob("*.json")):
            if item.stem in spec.get("exclude", []):
                continue
            rel = f"{folder}/{item.stem}/{pattern.replace('{item}', item.stem)}.json"
            own = sources.get(rel, [])
            sources[rel] = [{"components": {"wearing": f"{glob_dir}/{item.name}"}}] + own
    result = {s: {} for s in m.SEXES}
    for rel, own_levels in sources.items():
        folder = rel.rsplit("/", 1)[0]
        chain = chain_levels(tree, folder)
        labeled = any("itemRecipe" in lv for lv in chain)
        all_levels = chain + own_levels
        for sex in m.SEXES:
            st = m.new_state()
            for lv in all_levels:
                if lv.get("inherit") is False:
                    st = m.new_state()
                m.apply_level(st, plain(lv), sex)
            if sex in st["elig"]:
                result[sex].update(m.expand_poses(rel, finish_labeled(st, labeled), catalog))
    return result


# ---------- builder ----------
def majority(cards):
    """cards: list of as_target dicts. Most common value per field/slot; ABSENT winning drops the key."""
    out = {"fields": {}, "comps": {}}
    for part in ("fields", "comps"):
        keys = {k for c in cards for k in c[part]}
        for k in keys:
            cnt = collections.Counter(json.dumps(c[part].get(k, m.ABSENT)) for c in cards)
            top, n = cnt.most_common(1)[0]
            val = json.loads(top)
            if val != m.ABSENT and n * 2 > len(cards):
                out[part][k] = val
    return out


def state_after(inh, level):
    st = {s: copy.deepcopy(inh[s]) for s in m.SEXES}
    for s in m.SEXES:
        m.apply_level(st[s], plain(level), s)
    return st


def wardrobe_dir(cards):
    dirs = collections.Counter(c["comps"]["wearing"].rsplit("/", 1)[0] for c in cards
                               if str(c["comps"].get("wearing", "")).startswith(WARDROBE))
    return dirs.most_common(1)[0][0] if dirs else None


def recipe_level(inh, by_sex, folder_state_order_declared=True):
    sexset = sorted(by_sex, key=m.SEXES.index)
    target = {s: m.as_target(by_sex[s]) for s in sexset}
    for s in sexset:
        for k, v in inh[s]["fields"].items():
            if k not in target[s]["fields"] and v is not None:
                target[s]["fields"][k] = None
        for k, v in inh[s]["comps"].items():
            if k not in target[s]["comps"] and v is not None:
                target[s]["comps"][k] = None
    return m.emit(inh, target, sexset, inh[m.SEXES[0]]["elig"], None)


def build_outfits(recipes):
    outfit = {r[len(OUTFITS) + 1:]: v for r, v in recipes.items() if r.startswith(OUTFITS + "/")}
    base_tree = m.OUT
    inh = {s: m.new_state() for s in m.SEXES}
    for lv in chain_levels(base_tree, "1_Alpha"):
        inh = state_after(inh, lv)
    old_top = json.loads((base_tree / OUTFITS / "_defaults.json").read_text(encoding="utf-8"))
    sexes = sorted({s for v in outfit.values() for s in v}, key=m.SEXES.index)
    all_cards = {s: [m.as_target(v[s]) for v in outfit.values() if s in v] for s in sexes}
    order, conflicting = None, set()
    by_order = collections.defaultdict(list)
    for r, v in outfit.items():
        for s in v:
            by_order[tuple(m.order_of(v[s]))].append(r)
    for o, rels in sorted(by_order.items(), key=lambda kv: -len(kv[1])):
        trial = m.mergeable_order(([order] if order else []) + [list(o)])
        if trial is None:
            conflicting.update(rels)
        else:
            order = trial
    framed = {r: v for r, v in outfit.items() if r not in conflicting}
    all_cards = {s: [m.as_target(v[s]) for v in framed.values() if s in v] for s in sexes}
    top = m.emit(inh, {s: majority(all_cards[s]) for s in sexes}, sexes, inh[m.SEXES[0]]["elig"], order)
    top = {"itemRecipe": "alpha-outfit-{item}", **{k: v for k, v in old_top.items() if k not in top and k not in m.SEXES}, **top}
    files = {"_defaults.json": top}
    top_state = state_after(inh, top)
    report = {"order_declared_once": order is not None, "inherit_false": sorted(conflicting), "categories": {}}
    for cat in sorted({r.split("/")[0] for r in outfit}):
        members = {r: v for r, v in outfit.items() if r.split("/")[0] == cat}
        cards = {s: [m.as_target(v[s]) for r, v in members.items() if s in v and r not in conflicting] for s in sexes}
        level = m.emit(top_state, {s: majority(cards[s]) for s in sexes if cards[s]}, [s for s in sexes if cards[s]],
                       top_state[m.SEXES[0]]["elig"], None)
        wd = wardrobe_dir([c for s in sexes for c in cards[s]])
        generated = {}
        if wd:
            pattern = top["itemRecipe"]
            generated = {f"{cat}/{p.stem}/{pattern.replace('{item}', p.stem)}.json": f"{wd}/{p.name}"
                         for p in sorted((m.ROOT / wd).glob("*.json"))}
            exclude = sorted(pathlib.PurePosixPath(i).stem for r, i in generated.items() if r not in members)
            level = {"items": wd + "/*", **({"exclude": exclude} if exclude else {}), **level}
            generated = {r: i for r, i in generated.items() if r in members}
        if level:
            files[f"{cat}/_defaults.json"] = level
        cat_state = state_after(top_state, level)
        refine = standalone = dropped = 0
        kinds = collections.Counter()
        for rel, by_sex in sorted(members.items()):
            if rel in conflicting:
                fresh = {s: m.new_state() for s in m.SEXES}
                files[rel] = {"inherit": False, **recipe_level(fresh, by_sex)}
                standalone += 1
                kinds.update(["inherit:false"])
                continue
            lv = recipe_level(cat_state, by_sex)
            if rel in generated:
                lv = copy.deepcopy(lv)
                comps = lv.get("components", {})
                if comps.get("wearing") == generated[rel]:
                    comps.pop("wearing")
                if not comps:
                    lv.pop("components", None)
            label_from = by_sex[sorted(by_sex)[0]].get("components", {}).get("wearing")
            if label_from and lv.get("edit_name") is not None and lv.get("edit_name") == item_name(label_from):
                lv.pop("edit_name")
            if rel in generated and not lv:
                dropped += 1
                continue
            if rel in generated:
                refine += 1
            else:
                standalone += 1
            kinds.update(sorted(set(lv) - {"components"}) + [f"slot:{k}" for k in lv.get("components", {})])
            files[rel] = lv
        report["categories"][cat] = {"wardrobe": wd, "recipes": len(members), "no_file": dropped,
                                     "refinements": refine, "standalone": standalone,
                                     "excluded": len(level.get("exclude", [])), "refinement_keys": dict(kinds.most_common(6))}
    return files, report


def full_catalog_report(files):
    """What turning exclusions off would add, split by the item's tag audience."""
    rows = {}
    for rel, lv in files.items():
        if not rel.endswith("_defaults.json") or "items" not in lv:
            continue
        wd = lv["items"].rstrip("/*")
        c = collections.Counter()
        for stem in lv.get("exclude", []):
            t = item_tags(f"{wd}/{stem}.json")
            c["unisex" if "unisex" in t else "female" if "female" in t else "male" if "male" in t else "untagged"] += 1
        rows[rel.split("/")[0]] = dict(c)
    return rows


def main():
    eff = m.effective()
    catalog = m.learn_catalog(eff)
    collapsed = {s: m.collapse_poses(eff[s], catalog) for s in m.SEXES}
    recipes = collections.defaultdict(dict)
    for s in m.SEXES:
        for rel, card in collapsed[s].items():
            recipes[rel][s] = card
    m.build(recipes, catalog)
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(m.OUT, OUT)
    shutil.rmtree(OUT / OUTFITS)
    files, report = build_outfits(recipes)
    for rel, lv in files.items():
        p = OUT / OUTFITS / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(m.dump(lv), encoding="utf-8")
    back = resolve(OUT, catalog)
    bad = [(s, rel, "missing" if rel not in back[s] else "extra" if rel not in eff[s] else "differs")
           for s in m.SEXES for rel in sorted(set(eff[s]) | set(back[s]))
           if rel not in back[s] or rel not in eff[s] or not m.same(eff[s][rel], back[s][rel])]
    print(f"resolved: female {len(back['female'])}/{len(eff['female'])}, male {len(back['male'])}/{len(eff['male'])}; mismatches {len(bad)}")
    for row in bad[:20]:
        print("   ", row)
    for s, rel, why in [b for b in bad if b[2] == "differs"][:2]:
        a, b = eff[s][rel], back[s][rel]
        print("    ", rel)
        print("    want", {k: v for k, v in a.items() if k != "components"}, m.order_of(a))
        print("    got ", {k: v for k, v in b.items() if k != "components"}, m.order_of(b))
        print("    comp diffs", {k: (a.get("components", {}).get(k), b.get("components", {}).get(k))
                                 for k in set(a.get("components", {})) | set(b.get("components", {}))
                                 if a.get("components", {}).get(k) != b.get("components", {}).get(k)})

    def count(tree, sub=""):
        ps = [p for p in (tree / sub).rglob("*.json")]
        return len(ps), sum(len(p.read_text(encoding="utf-8").splitlines()) for p in ps)
    print("whole tree (files, lines): stage1", count(m.OUT), "stage2", count(OUT), "| _base_sets today",
          (sum(1 for _ in m.BASES.rglob('*.json')), sum(len(p.read_text(encoding='utf-8').splitlines()) for p in m.BASES.rglob('*.json'))))
    print("4_Outfits (files, lines): today", count(m.BASES / "female", OUTFITS), "stage1", count(m.OUT, OUTFITS), "stage2", count(OUT, OUTFITS))
    print("slot order declared once at 4_Outfits:", report["order_declared_once"], "| inherit:false recipes:", report["inherit_false"])
    for cat, row in report["categories"].items():
        print(f"  {cat}: {row}")
    print("full catalog (exclusions off) would add, by item tag:", full_catalog_report(files))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
