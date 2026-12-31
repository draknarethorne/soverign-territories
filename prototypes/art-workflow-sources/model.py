"""Prototype (scratch, read-only on data/art): factor today's _base_sets into one human tree with sex sections, folder
_defaults.json files and a pose catalog, then resolve it back per sex and prove the recipes match today's.

Resolution rules (the design being prototyped):
- Levels: root _defaults.json, each folder's _defaults.json down to the recipe, then the recipe.
- At each level the shared fields apply, then that sex's section. A later level wins. components keep the first-declared
  position; a new slot is appended; a null slot is removed at the end. A null field is removed.
- Eligibility: the nearest level that has any sex section decides which sexes get the recipe (absent section excludes).
- "poses": [names] expands one recipe into its pose files from poses.json (suffix, fields, component overrides);
  each non-primary pose gets poseSource "{hero}-<recipe stem>".
"""
import collections
import copy
import json
import pathlib
import re
import shutil
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import SCRATCH  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
BASES = ROOT / "data/art/_base_sets"
OUT = SCRATCH / "out"
SEXES = ("female", "male")
SUFFIXES = ("-3qg", "-3qr", "-crouch", "-a")
MIN_RECIPES_FOR_DEFAULTS = 3
ABSENT = "<absent>"


def load_tree(base):
    return {p.relative_to(BASES / base).as_posix(): json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((BASES / base).rglob("*.json"))}


def effective():
    human = load_tree("human")
    eff = {}
    for sex in SEXES:
        cards = dict(human)
        cards.update(load_tree(sex))
        eff[sex] = cards
    return eff


# ---------- resolver ----------
def new_state():
    return {"fields": {}, "order": [], "comps": {}, "elig": set(SEXES)}


def apply_level(state, level, sex):
    sections = [s for s in SEXES if s in level]
    if sections:
        state["elig"] = set(sections)
    parts = [{k: v for k, v in level.items() if k not in SEXES}]
    if sex in level:
        parts.append(level[sex])
    for part in parts:
        for k, v in part.items():
            if k == "components":
                for ck, cv in v.items():
                    if ck not in state["comps"]:
                        state["order"].append(ck)
                    state["comps"][ck] = cv
            else:
                state["fields"][k] = copy.deepcopy(v)
    return state


def finish(state):
    card = {k: v for k, v in state["fields"].items() if v is not None}
    comps = {k: state["comps"][k] for k in state["order"] if state["comps"][k] is not None}
    if comps:
        card["components"] = comps
    return card


def expand_poses(rel, card, catalog):
    poses = card.pop("poses", None)
    if not poses:
        return {rel: card}
    stem = rel[:-5]
    out = {}
    for name in poses:
        entry = catalog[name]
        c = copy.deepcopy(card)
        c.update(entry.get("fields", {}))
        if entry.get("components"):
            c.setdefault("components", {}).update(entry["components"])
        if name != "primary":
            c["poseSource"] = "{hero}-" + stem.rsplit("/", 1)[-1]
        out[stem + entry["suffix"] + ".json"] = c
    return out


def resolve(tree_root, catalog):
    result = {s: {} for s in SEXES}
    for p in sorted(tree_root.rglob("*.json")):
        if p.name in ("_defaults.json", "poses.json"):
            continue
        rel = p.relative_to(tree_root).as_posix()
        chain, d = [], p.parent
        while True:
            if (d / "_defaults.json").exists():
                chain.append(d / "_defaults.json")
            if d == tree_root:
                break
            d = d.parent
        levels = [json.loads(x.read_text(encoding="utf-8")) for x in reversed(chain)] + [json.loads(p.read_text(encoding="utf-8"))]
        for sex in SEXES:
            st = new_state()
            for lv in levels:
                apply_level(st, lv, sex)
            if sex in st["elig"]:
                result[sex].update(expand_poses(rel, finish(st), catalog))
    return result


# ---------- converter ----------
def split_variant(rel):
    m = re.match(r"(.*?)(-3qg|-3qr|-crouch|-a)\.json$", rel)
    return (m.group(1) + ".json", m.group(2)) if m else (None, None)


def delta(primary, variant):
    pc, vc = primary.get("components", {}), variant.get("components", {})
    if list(pc) != list(vc):
        return None
    return {"fields": {k: variant.get(k) for k in set(primary) | set(variant)
                       if k not in ("components", "poseSource") and primary.get(k) != variant.get(k)},
            "components": {k: vc[k] for k in pc if pc[k] != vc[k]}}


def learn_catalog(eff):
    counts = collections.defaultdict(collections.Counter)
    for sex in SEXES:
        cards = eff[sex]
        for rel, card in cards.items():
            prim, suf = split_variant(rel)
            if prim and prim in cards:
                d = delta(cards[prim], card)
                if d is not None:
                    counts[suf][json.dumps(d, sort_keys=True)] += 1
    catalog = {"primary": {"suffix": ""}}
    for suf in SUFFIXES:
        if counts[suf]:
            d = json.loads(counts[suf].most_common(1)[0][0])
            catalog[suf[1:]] = {"suffix": suf, **{k: v for k, v in d.items() if v}}
    return catalog


def order_of(card):
    return list(card.get("components", {}))


def same(a, b):
    return a == b and order_of(a) == order_of(b)


def collapse_poses(cards, catalog):
    out = dict(cards)
    by_suffix = {v["suffix"]: k for k, v in catalog.items()}
    folded = collections.defaultdict(list)
    for rel, card in cards.items():
        prim, suf = split_variant(rel)
        if not prim or prim not in cards or suf not in by_suffix:
            continue
        expect = expand_poses(prim, dict(copy.deepcopy(cards[prim]), poses=[by_suffix[suf]]), catalog)[rel]
        if same(expect, card):
            folded[prim].append(by_suffix[suf])
            del out[rel]
    for prim, names in folded.items():
        out[prim] = dict(out[prim], poses=["primary"] + sorted(names, key=lambda n: SUFFIXES.index(catalog[n]["suffix"])))
    return out


def mergeable_order(orders):
    merged = []
    for order in orders:
        pos = -1
        for k in order:
            if k in merged:
                pos = max(pos, merged.index(k))
            else:
                merged.insert(pos + 1, k)
                pos += 1
    for order in orders:
        idx = [merged.index(k) for k in order]
        if idx != sorted(idx):
            return None
    return merged



def dump(level):
    """Readable key order: setup fields, edit_name, components, keyDetails, the rest, then sex sections (same order inside)."""
    def order(d):
        if not isinstance(d, dict):
            return d
        tail = ("edit_name", "components", "keyDetails")
        sexes = [k for k in SEXES if k in d]
        head = [k for k in d if k not in tail and k not in sexes and k != "notes"]
        keys = head + [k for k in tail if k in d] + (["notes"] if "notes" in d else []) + sexes
        return {k: (order(d[k]) if k in sexes else d[k]) for k in keys}
    return json.dumps(order(level), indent=2, ensure_ascii=False) + "\n"

def emit(inh, target, sexes, inherited_elig, declare_order):
    """Level content so that applying it to each sex's inherited state gives target's fields and slots."""
    level, sec = {}, {s: {} for s in sexes}
    for k in sorted({k for s in sexes for k in target[s]["fields"]}):
        vals = {s: target[s]["fields"].get(k, ABSENT) for s in sexes}
        need = {s: v for s, v in vals.items() if v != ABSENT and inh[s]["fields"].get(k, ABSENT) != v}
        if not need:
            continue
        if ABSENT not in vals.values() and len({json.dumps(v, sort_keys=True) for v in vals.values()}) == 1:
            level[k] = vals[sexes[0]]
        else:
            for s, v in need.items():
                sec[s][k] = v
    ckeys = list(declare_order or [])
    for s in sexes:
        ckeys += [k for k in target[s]["comps"] if k not in ckeys]
    comps, sec_comps = {}, {s: {} for s in sexes}
    # Undeclared, conflicting per-sex orders: shared slots would be applied first and reorder one sex, so keep every
    # slot in its sex section.
    split = declare_order is None and len(sexes) > 1 and \
        mergeable_order([list(target[s]["comps"]) for s in sexes]) is None
    for ck in ckeys:
        vals = {s: target[s]["comps"].get(ck, ABSENT) for s in sexes}
        need = {s: v for s, v in vals.items() if v != ABSENT and inh[s]["comps"].get(ck, ABSENT) != v}
        declared = declare_order is not None and ck in declare_order
        if not split and ABSENT not in vals.values() and len({json.dumps(v) for v in vals.values()}) == 1 \
                and (need or declared):
            comps[ck] = vals[sexes[0]]
            continue
        if declared:
            comps[ck] = None
        for s, v in need.items():
            sec_comps[s][ck] = v
    if comps:
        level["components"] = comps
    for s in sexes:
        if sec_comps[s]:
            own = list(target[s]["comps"])
            sec[s]["components"] = {k: sec_comps[s][k] for k in sorted(sec_comps[s], key=own.index)}
    if set(sexes) != set(inherited_elig) or any(sec[s] for s in sexes):
        for s in sexes:
            level[s] = sec[s]
    return level


def as_target(card):
    return {"fields": {k: v for k, v in card.items() if k != "components"}, "comps": dict(card.get("components", {}))}


def build(recipes, catalog):
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "poses.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    folders = sorted({""} | {"/".join(r.split("/")[:i]) for r in recipes for i in range(1, r.count("/") + 1)},
                     key=lambda f: (f.count("/") if f else -1, f))
    states, declared, written = {}, {}, []
    for folder in folders:
        parent = folder.rsplit("/", 1)[0] if "/" in folder else ""
        inh = states[parent] if folder else {s: new_state() for s in SEXES}
        has_declared = declared[parent] if folder else False
        st = {s: copy.deepcopy(inh[s]) for s in SEXES}
        sub = {r: v for r, v in recipes.items() if not folder or r.startswith(folder + "/")}
        if len(sub) >= MIN_RECIPES_FOR_DEFAULTS:
            sexset = sorted({s for v in sub.values() for s in v}, key=SEXES.index)
            order = None if has_declared else mergeable_order([order_of(v[s]) for v in sub.values() for s in v])
            common = {}
            for s in sexset:
                cards = [as_target(v[s]) for v in sub.values() if s in v]
                f0, c0 = cards[0]["fields"], cards[0]["comps"]
                f = {k: f0[k] for k in f0 if all(c["fields"].get(k, ABSENT) == f0[k] for c in cards)}
                cm = {k: c0[k] for k in c0 if all(c["comps"].get(k, ABSENT) == c0[k] for c in cards)}
                if order is None and not has_declared:
                    cm = {}  # never fix slot positions before an order is declared
                common[s] = {"fields": f, "comps": cm}
            level = emit(inh, common, sexset, inh[SEXES[0]]["elig"], order)
            if level:
                (OUT / folder).mkdir(parents=True, exist_ok=True)
                path = OUT / folder / "_defaults.json"
                path.write_text(dump(level), encoding="utf-8")
                written.append(path)
                for s in SEXES:
                    apply_level(st[s], level, s)
                has_declared = has_declared or bool(order)
        states[folder], declared[folder] = st, has_declared
    for rel, by_sex in sorted(recipes.items()):
        folder = rel.rsplit("/", 1)[0] if "/" in rel else ""
        inh = states[folder]
        sexset = sorted(by_sex, key=SEXES.index)
        target = {s: as_target(by_sex[s]) for s in sexset}
        for s in sexset:
            for k, v in inh[s]["fields"].items():
                if k not in target[s]["fields"] and v is not None:
                    target[s]["fields"][k] = None
            for k, v in inh[s]["comps"].items():
                if k not in target[s]["comps"] and v is not None:
                    target[s]["comps"][k] = None
        order = None if declared[folder] else mergeable_order([order_of(by_sex[s]) for s in sexset])
        level = emit(inh, target, sexset, inh[SEXES[0]]["elig"], order)
        path = OUT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(dump(level), encoding="utf-8")
        written.append(path)
    return written


def main():
    eff = effective()
    catalog = learn_catalog(eff)
    collapsed = {s: collapse_poses(eff[s], catalog) for s in SEXES}
    recipes = collections.defaultdict(dict)
    for s in SEXES:
        for rel, card in collapsed[s].items():
            recipes[rel][s] = card
    written = build(recipes, catalog)
    back = resolve(OUT, catalog)
    bad = [(s, rel, "missing" if rel not in back[s] else "extra" if rel not in eff[s] else "differs")
           for s in SEXES for rel in sorted(set(eff[s]) | set(back[s]))
           if rel not in back[s] or rel not in eff[s] or not same(eff[s][rel], back[s][rel])]
    before = sum(1 for _ in BASES.rglob("*.json"))
    defaults = [p for p in written if p.name == "_defaults.json"]
    print(f"before: {before} files in _base_sets; after: {len(written)} files ({len(defaults)} _defaults.json) + poses.json")
    print(f"resolved: female {len(back['female'])}/{len(eff['female'])}, male {len(back['male'])}/{len(eff['male'])}; mismatches {len(bad)}")
    for row in bad[:15]:
        print("   ", row)
    print("after by phase:", dict(sorted(collections.Counter(p.relative_to(OUT).parts[0] for p in written).items())))
    sec = collections.Counter()
    for p in written:
        if p.name != "_defaults.json":
            d = json.loads(p.read_text(encoding="utf-8"))
            sec[",".join(s for s in SEXES if s in d) or "both (no section)"] += 1
    print("recipe files by sections:", dict(sec))
    variants_left = sum(1 for p in written if split_variant(p.relative_to(OUT).as_posix())[0])
    print("pose variant files still separate:", variants_left)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
