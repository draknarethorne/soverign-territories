"""Read-only end-to-end prototype for phases 4_Wardrobe, 5_Scenes, 6_Finish (art) and 7_Video (animation).

Factors today's cards into tmp/base_model/out_later/<area>/ with three layers (base -> set -> hero):
  _base_sets/<base>/<phase>/.../_defaults.json   cascading folder defaults (null removes an inherited value)
  _base_sets/<base>/<phase>/.../<recipe>.json     base recipe: a role used by heroes of 2+ sets ({hero} tokens)
  _sets/<group>/<group>.json                      set file: bases + heroes (identity), as proven in BS1a
  _sets/<group>/<phase>/.../<recipe>.json         set recipe: the set's version of a role used by 2+ of its heroes
                                                  ("extends" the base with changes only, or the set's own recipe)
  _sets/<group>/.../<hero>/_hero.json             hero file: canonical hero card + include lists per phase
  _sets/<group>/.../<hero>/<phase>/...            hero recipe: "extends" a set/base recipe (changes only) or hero-only
Then expands the factored tree independently and checks exact parity with every current card.
Ids come from file names, heroArt from the set file, video source.artCard from the video name when it follows the rule.

Usage: python prototypes/art-workflow-sources/later_model.py [--trait-tokens]
  --trait-tokens  also write the hero's class (from her hero card) as {class} in shared text (not supported by the
                  generator today; measured as an option).
"""
import collections
import json
import pathlib
import re
import shutil
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scratch import SCRATCH  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import later  # noqa: E402
from model import dump  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools/generators"))
import base_sets  # noqa: E402

ROOT = later.ROOT
OUT = SCRATCH / "out_later"
AREAS = {"art": (ROOT / "data/art/_sets", ("4_Wardrobe", "5_Scenes", "6_Finish")),
         "animation": (ROOT / "data/animation/_sets", ("7_Video",))}
PHASES = [p for _, ph in AREAS.values() for p in ph]
GENERIC = {"female", "male"}  # slugs that are also ordinary words: only their folder is tokenized
BASE_OF_GROUP = {"elder-dragons": "dragon", "sovereign-territories": "brand"}
TRAIT_TOKENS = ("class",) if "--trait-tokens" in sys.argv else ()
ABSENT = "<absent>"
NULL = object()
KEY_ORDER = {}


def base_of(group):
    return BASE_OF_GROUP.get(group, "human")


def hero_cards():
    """artIdentity -> (card path, card)."""
    m = {}
    for p in (ROOT / "data/cards").rglob("hero-*.json"):
        d = json.loads(p.read_text(encoding="utf-8-sig"))
        ident = (d.get("art") or {}).get("artIdentity")
        if ident:
            m[ident] = (p.relative_to(ROOT).as_posix(), d)
    return m


CARDS = hero_cards()


def trait_values(card):
    return {t: card[t] for t in TRAIT_TOKENS if card.get(t)}


def norm(value, slug, hero_dir, traits):
    s = json.dumps(value, ensure_ascii=False)
    s = s.replace(hero_dir, "{HERO_DIR}")
    if slug not in GENERIC:
        s = re.sub(rf"\b{re.escape(slug)}\b", "{hero}", s)
        s = re.sub(rf"\b{re.escape(slug.capitalize())}\b", "{Hero}", s)
    for t, v in traits.items():
        s = re.sub(rf"\b{re.escape(v)}\b", "{" + t + "}", s)
    return s


def denorm(obj, slug, hero_dir, traits):
    s = json.dumps(obj, ensure_ascii=False)
    for t, v in traits.items():
        s = s.replace("{" + t + "}", v)
    s = s.replace("{HERO_DIR}", hero_dir).replace("{Hero}", slug.capitalize()).replace("{hero}", slug)
    return json.loads(s)


def hero_dir_of(heroart, slug):
    return heroart.rsplit("/", 1)[0] + "/" + slug


def derived_art_card(stem):
    return stem.replace("-video-", "-scene-", 1)


def base_stem(stem):
    return stem[len("{hero}-"):] if stem.startswith("{hero}-") else stem


def prefixes(folder):
    parts = folder.split("/")
    return ["/".join(parts[:i]) for i in range(1, len(parts) + 1)]


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dump(obj), encoding="utf-8")


def load_json(p):
    return json.loads(p.read_text(encoding="utf-8"))


# ---------- read today's cards ----------

def load_cards():
    cards, stats = [], collections.Counter()
    for area, (root, phases) in AREAS.items():
        for hdir in sorted(set(later.heroes(root))):
            slug = hdir.name
            for p in sorted(hdir.rglob("*.json")):
                rel = p.relative_to(hdir)
                if rel.parts[0] not in phases or p.name.startswith("_"):
                    continue
                d = load_json(p)
                if area == "art" and "extends" in d:
                    # Since BS5a most set cards extend a base recipe; compare their effective content.
                    d = base_sets.resolve(ROOT, p, d)
                idk = "artId" if "artId" in d else "animId"
                assert d[idk] == p.stem, p
                heroart = d["heroArt"]
                hdirs = hero_dir_of(heroart, slug)
                traits = trait_values(CARDS.get(heroart, (None, {}))[1])
                body = {k: v for k, v in d.items() if k not in (idk, "heroArt")}
                if area == "animation" and body.get("source") == {"artCard": derived_art_card(p.stem)}:
                    del body["source"]
                flat = {}
                for k, v in body.items():
                    if isinstance(v, dict) and v:
                        for k2, v2 in v.items():
                            flat[(k, k2)] = norm(v2, slug, hdirs, traits)
                            KEY_ORDER.setdefault((k, k2), len(KEY_ORDER))
                    else:
                        stats["empty dict"] += isinstance(v, dict)
                        stats["null value"] += v is None
                        flat[(k,)] = norm(v, slug, hdirs, traits)
                        KEY_ORDER.setdefault((k,), len(KEY_ORDER))
                group = hdir.relative_to(root).parts[0]
                cards.append({"area": area, "group": group, "base": base_of(group), "slug": slug,
                              "hrel": hdir.relative_to(root).as_posix(), "heroart": heroart,
                              "phase": rel.parts[0], "folder": "/".join(rel.parts[:-1]),
                              "stem": re.sub(rf"\b{re.escape(slug)}\b", "{hero}", p.stem),
                              "file": p.name, "flat": flat, "orig": d, "bytes": p.stat().st_size})
    verbatim_notes(cards, stats)
    return cards, stats


def verbatim_notes(cards, stats):
    """v3e: free-form notes are documentation, copied verbatim. A tokenized note ({hero}/{Hero}/{HERO_DIR}) is kept
    only where the same tokenized text is shared by two or more cards of one role, so one shared recipe can carry it
    and every character still reads its own original note; a note naming a path (prompts/...) is never tokenized."""
    roles = collections.Counter((c["area"], c["base"], c["folder"], c["stem"], c["flat"][("notes",)])
                                for c in cards if ("notes",) in c["flat"])
    for c in cards:
        tokenized = c["flat"].get(("notes",))
        if tokenized is None or "notes" not in c["orig"]:
            continue
        original = json.dumps(c["orig"]["notes"], ensure_ascii=False)
        if tokenized == original:
            continue
        shared = roles[(c["area"], c["base"], c["folder"], c["stem"], tokenized)] >= 2
        if shared and "prompts/" not in original:
            stats["notes tokenized (shared by role)"] += 1
            continue
        c["flat"][("notes",)] = original
        stats["notes kept verbatim (would have been tokenized)"] += 1


# ---------- factor ----------

def unflatten(flat):
    out = {}
    for key in sorted(flat, key=lambda k: KEY_ORDER.get(k, 1e9)):
        v = None if flat[key] is NULL else json.loads(flat[key])
        if len(key) == 1:
            out[key[0]] = v
        else:
            out.setdefault(key[0], {})[key[1]] = v
    return out


def diff(full, against):
    """Flat changes that turn `against` into `full` (NULL removes)."""
    keys = list(full) + [k for k in against if k not in full]
    return {k: (full[k] if k in full else NULL) for k in keys if full.get(k, ABSENT) != against.get(k, ABSENT)}


def majority(flats):
    full = {}
    for k in dict.fromkeys(k for f in flats for k in f):
        top = collections.Counter(f.get(k, ABSENT) for f in flats).most_common(1)[0][0]
        if top != ABSENT:
            full[k] = top
    return full


def factor(cards):
    roles = collections.defaultdict(list)
    for c in cards:
        roles[(c["area"], c["base"], c["folder"], c["stem"])].append(c)
    base_recipes, set_recipes = {}, {}
    entries = collections.defaultdict(list)  # (area, base) -> [(folder, flat)] feeding the folder defaults
    for key, cs in roles.items():
        if len(cs) < 2:
            entries[key[:2]].append((key[2], cs[0]["flat"]))
            continue
        bygroup = collections.defaultdict(list)
        for c in cs:
            bygroup[c["group"]].append(c["flat"])
        if len(bygroup) >= 2:
            base_recipes[key] = majority([c["flat"] for c in cs])
            entries[key[:2]].append((key[2], base_recipes[key]))
        for g, flats in bygroup.items():
            if len(flats) < 2:
                continue
            full = majority(flats)
            if base_recipes.get(key) == full:
                continue
            set_recipes[(key, g)] = full
            if key not in base_recipes:
                entries[key[:2]].append((key[2], full))

    defaults = {}  # (area, base, prefix) -> flat (NULL removes)

    def inherited(area, base, folder):
        eff = {}
        for p in prefixes(folder):
            for k, v in defaults.get((area, base, p), {}).items():
                if v is NULL:
                    eff.pop(k, None)
                else:
                    eff[k] = v
        return eff

    for (area, base), es in entries.items():
        for p in sorted({p for f, _ in es for p in prefixes(f)}, key=lambda p: (p.count("/"), p)):
            under = [fl for f, fl in es if f == p or f.startswith(p + "/")]
            inh = inherited(area, base, p.rsplit("/", 1)[0]) if "/" in p else {}
            level = {}
            for k in dict.fromkeys(list(inh) + [k for fl in under for k in fl]):
                if k == ("name",):  # every recipe keeps its own name, for readability
                    continue
                top, n = collections.Counter(fl.get(k, ABSENT) for fl in under).most_common(1)[0]
                if top != inh.get(k, ABSENT) and n >= 3 and n * 2 > len(under):
                    level[k] = NULL if top == ABSENT else top
            if level:
                defaults[(area, base, p)] = level
    return base_recipes, set_recipes, defaults, inherited


def classify(key, value):
    if value is NULL:
        return "removal"
    if value.startswith('"data/'):
        return "her own piece" if "{HERO_DIR}" in value else "library pick"
    if key[0] == "components":
        return "inline text"
    return f"field {key[0]}"


def build(cards):
    if OUT.exists():
        shutil.rmtree(OUT)
    base_recipes, set_recipes, defaults, inherited = factor(cards)
    counts, kinds, converge = collections.Counter(), collections.Counter(), collections.Counter()
    for (area, base, p), level in defaults.items():
        write(OUT / area / "_base_sets" / base / p / "_defaults.json", unflatten(level))
        counts[(p.split("/")[0], "defaults")] += 1
    base_path = {}
    for key, full in base_recipes.items():
        area, base, folder, stem = key
        base_path[key] = f"data/{area}/_base_sets/{base}/{folder}/{base_stem(stem)}.json"
        write(OUT / area / "_base_sets" / base / folder / f"{base_stem(stem)}.json",
              unflatten(diff(full, inherited(area, base, folder))))
        counts[(folder.split("/")[0], "base")] += 1
    set_path = {}
    for (key, g), full in set_recipes.items():
        area, base, folder, stem = key
        set_path[(key, g)] = f"data/{area}/_sets/{g}/{folder}/{base_stem(stem)}.json"
        if key in base_recipes:
            obj = {"extends": base_path[key], **unflatten(diff(full, base_recipes[key]))}
        else:
            obj = unflatten(diff(full, inherited(area, base, folder)))
        write(OUT / area / "_sets" / g / folder / f"{base_stem(stem)}.json", obj)
        counts[(folder.split("/")[0], "set")] += 1

    heroes = collections.defaultdict(lambda: {"taken": collections.defaultdict(set), "same": set()})
    sets = collections.defaultdict(dict)
    for c in cards:
        h = heroes[(c["area"], c["hrel"])]
        h["c"] = c
        sets[(c["area"], c["group"])][c["slug"]] = c["heroart"]
        key = (c["area"], c["base"], c["folder"], c["stem"])
        dest = OUT / c["area"] / "_sets" / c["hrel"] / c["folder"] / c["file"]
        role_id = "/".join(c["folder"].split("/")[1:] + [base_stem(c["stem"])])
        if (key, c["group"]) in set_recipes:
            parent, ppath = set_recipes[(key, c["group"])], set_path[(key, c["group"])]
        elif key in base_recipes:
            parent, ppath = base_recipes[key], base_path[key]
        else:
            write(dest, unflatten(diff(c["flat"], inherited(c["area"], c["base"], c["folder"]))))
            counts[(c["phase"], "own")] += 1
            continue
        h["taken"][c["phase"]].add(role_id)
        change = diff(c["flat"], parent)
        if not change:
            h["same"].add((c["phase"], role_id))
            counts[(c["phase"], "same")] += 1
            continue
        write(dest, {"extends": ppath, **unflatten(change)})
        counts[(c["phase"], "extends")] += 1
        counts[(c["phase"], "changed")] += len(change)
        ks = {classify(k, v) for k, v in change.items()}
        kinds.update((c["phase"], k) for k in ks)
        converge[(c["phase"], ks <= {"library pick", "removal"})] += 1

    available = collections.defaultdict(set)  # (area, group, phase) -> role ids a hero of the set may include
    for (area, base, folder, stem) in base_recipes:
        for g in {g for (a, g) in sets if a == area and base_of(g) == base}:
            available[(area, g, folder.split("/")[0])].add("/".join(folder.split("/")[1:] + [base_stem(stem)]))
    for ((area, base, folder, stem), g) in set_recipes:
        available[(area, g, folder.split("/")[0])].add("/".join(folder.split("/")[1:] + [base_stem(stem)]))
    for (area, hrel), h in heroes.items():
        c = h["c"]
        include = {}
        for phase, taken in sorted(h["taken"].items()):
            same = {r for p, r in h["same"] if p == phase}
            lst = compress(taken, available[(area, c["group"], phase)], same)
            if lst:
                include[phase] = lst
                counts[(phase, "include")] += len(lst)
        obj = {"kind": "hero"}
        if c["heroart"] in CARDS:
            obj["card"] = CARDS[c["heroart"]][0]
        obj["include"] = include
        write(OUT / area / "_sets" / hrel / "_hero.json", obj)
    for (area, group), hs in sets.items():
        write(OUT / area / "_sets" / group / f"{group}.json",
              {"kind": "set", "bases": [base_of(group)], "heroes": dict(sorted(hs.items()))})
    return counts, kinds, converge


def compress(taken, available, same):
    """Shortest include list: 'folder/*' when the hero takes every recipe under that folder; other recipes are
    listed only when she has no extends file for them (an extends file implies the include)."""
    out, covered = [], set()
    folders = sorted({"/".join(r.split("/")[:i]) for r in available for i in range(0, r.count("/") + 1)},
                     key=lambda f: (f.count("/") if f else -1, f))
    for f in folders:
        under = {r for r in available if not f or r.startswith(f + "/")}
        if under and under <= taken and not under <= covered:
            out.append(f"{f}/*" if f else "*")
            covered |= under
    return out + sorted((taken - covered) & same)


# ---------- independent expansion of the factored tree ----------

def merge(a, b):
    a = {k: (dict(v) if isinstance(v, dict) else v) for k, v in a.items()}
    for k, v in b.items():
        if v is None:
            a.pop(k, None)
        elif isinstance(v, dict):
            cur = a.get(k) if isinstance(a.get(k), dict) else {}
            for k2, v2 in v.items():
                if v2 is None:
                    cur.pop(k2, None)
                else:
                    cur[k2] = v2
            a[k] = cur
        else:
            a[k] = v
    return {k: v for k, v in a.items() if not (isinstance(v, dict) and not v)}


def expand():
    out = {}
    for area, (_, phases) in AREAS.items():
        aroot = OUT / area
        for setf in sorted((aroot / "_sets").glob("*/*.json")):
            group, sdir = setf.parent.name, setf.parent
            if setf.stem != group:
                continue
            s = load_json(setf)
            broot = aroot / "_base_sets" / s["bases"][0]
            base_files = {r.relative_to(broot).with_suffix("").as_posix(): r
                          for r in broot.rglob("*.json") if r.name != "_defaults.json"}
            set_files = {r.relative_to(sdir).with_suffix("").as_posix(): r
                         for ph in phases if (sdir / ph).is_dir() for r in (sdir / ph).rglob("*.json")}

            def defaults_for(folder):
                eff = {}
                for p in prefixes(folder):
                    f = broot / p / "_defaults.json"
                    if f.exists():
                        eff = merge(eff, load_json(f))
                return eff

            def resolve_base(rid):
                return merge(defaults_for(rid.rsplit("/", 1)[0]), load_json(base_files[rid]))

            def resolve(rid):
                if rid not in set_files:
                    return resolve_base(rid)
                d = load_json(set_files[rid])
                if "extends" in d:
                    return merge(resolve_base(d.pop("extends").split("/_base_sets/", 1)[1].split("/", 1)[1]
                                              .removesuffix(".json")), d)
                return merge(defaults_for(rid.rsplit("/", 1)[0]), d)

            roles = set(base_files) | set(set_files)
            for hfile in sorted(sdir.rglob("_hero.json")):
                hdir, slug = hfile.parent, hfile.parent.name
                heroart = s["heroes"][slug]
                hero = load_json(hfile)
                traits = trait_values(json.loads((ROOT / hero["card"]).read_text(encoding="utf-8-sig"))) \
                    if "card" in hero else {}
                taken = set()
                for phase, pats in hero["include"].items():
                    for pat in pats:
                        pre = f"{phase}/{pat[:-1]}" if pat.endswith("*") else None
                        taken |= {r for r in roles if (r.startswith(pre) if pre else r == f"{phase}/{pat}")}
                results = {}
                for f in sorted(hdir.rglob("*.json")):
                    if f.name == "_hero.json":
                        continue
                    rel = f.relative_to(hdir)
                    d = load_json(f)
                    if "extends" in d:
                        ext = d.pop("extends").removesuffix(".json")
                        rid = ext.split(f"/_sets/{group}/", 1)[1] if "/_sets/" in ext else \
                            ext.split("/_base_sets/", 1)[1].split("/", 1)[1]
                        taken.discard(rid)
                        card = merge(resolve(rid) if "/_sets/" in ext else resolve_base(rid), d)
                    else:
                        card = merge(defaults_for("/".join(rel.parts[:-1])), d)
                    results[rel.as_posix()] = card
                for rid in taken:
                    folder, bstem = rid.rsplit("/", 1)
                    stem = bstem.replace("{hero}", slug) if "{hero}" in bstem else f"{slug}-{bstem}"
                    results[f"{folder}/{stem}.json"] = resolve(rid)
                for rel, card in results.items():
                    card = denorm(card, slug, hero_dir_of(heroart, slug), traits)
                    stem = pathlib.PurePosixPath(rel).stem
                    full = {("animId" if area == "animation" else "artId"): stem, "heroArt": heroart, **card}
                    if area == "animation" and "source" not in card:
                        full["source"] = {"artCard": derived_art_card(stem)}
                    out[(area, hdir.relative_to(aroot / "_sets").as_posix(), rel)] = full
    return out


def main():
    cards, stats = load_cards()
    print("trait tokens:", TRAIT_TOKENS or "off", "| cards:", len(cards),
          "| heroes with a hero card:", len({c["heroart"] for c in cards if c["heroart"] in CARDS}),
          "of", len({c["heroart"] for c in cards}), "| empty dicts/nulls:", dict(stats) or 0)
    counts, kinds, converge = build(cards)
    got = expand()
    want = {(c["area"], c["hrel"], f"{c['folder']}/{c['file']}"): c["orig"] for c in cards}
    missing = [k for k in want if k not in got]
    extra = [k for k in got if k not in want]
    wrong = [k for k in want if k in got and got[k] != want[k]]
    print(f"parity: {len(want)} cards, missing {len(missing)}, extra {len(extra)}, mismatched {len(wrong)}")
    for k in (missing + extra + wrong)[:5]:
        print("  ", k)

    before = collections.Counter()
    for c in cards:
        before[(c["phase"], "files")] += 1
        before[(c["phase"], "bytes")] += c["bytes"]
    after = collections.Counter()
    for f in OUT.rglob("*.json"):
        ph = next((x for x in f.relative_to(OUT).parts if x in PHASES), "set+hero files")
        after[(ph, "files")] += 1
        after[(ph, "bytes")] += f.stat().st_size
    cols = ("phase", "cards", "KB", "files", "KB after", "defaults", "base", "set", "same", "extends", "avg chg",
            "own", "include")
    print("\n" + " ".join(f"{h:>10}" for h in cols))
    for ph in PHASES:
        ext = counts[(ph, "extends")]
        row = (ph, before[(ph, "files")], before[(ph, "bytes")] // 1024, after[(ph, "files")],
               after[(ph, "bytes")] // 1024, counts[(ph, "defaults")], counts[(ph, "base")], counts[(ph, "set")],
               counts[(ph, "same")], ext, f"{counts[(ph, 'changed')] / max(ext, 1):.1f}", counts[(ph, "own")],
               counts[(ph, "include")])
        print(" ".join(f"{v:>10}" for v in row))
    print(f"set+hero files: {after[('set+hero files', 'files')]} ({after[('set+hero files', 'bytes')] // 1024} KB)")
    tf, tb = sum(v for k, v in after.items() if k[1] == "files"), sum(v for k, v in after.items() if k[1] == "bytes")
    print(f"total: {len(cards)} files, {sum(c['bytes'] for c in cards) // 1024} KB -> {tf} files, {tb // 1024} KB")
    print("\nextends files by kind of change (a file can count in several):")
    for ph in PHASES:
        print(f"  {ph}: " + ", ".join(f"{k} {v}" for (p, k), v in kinds.most_common() if p == ph))
    print("extends files whose changes are only library picks or removals (would vanish if rotation converges):")
    print("  " + ", ".join(f"{ph} {converge[(ph, True)]}/{converge[(ph, True)] + converge[(ph, False)]}"
                           for ph in PHASES))


if __name__ == "__main__":
    main()
