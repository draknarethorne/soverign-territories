"""v3e: the December 14 Phase 1 decisions applied to the scratch candidate tree, with their proofs.

Tree steps (called from pipeline_model.build_tree after the v3b/v3c steps):
  * drift rationalization (item 11): pure spelling aliases of one trait value in `when` rules get one canonical spelling;
    anything that could change meaning or eligibility is only listed as a question;
  * pose folding (item 5): a -3qg/-3qr/-crouch file is folded into its primary through `poses` plus `posed` (shared
    re-pose delta, and per-pose overrides `posed.<pose>`) only where every output's id and card stay exactly equal; the
    one approved card change (male alpha-prime-ordered-crouch drops eye_neg/skin_neg) is applied here.
Both are verified by rebuilding the full manifest before and after; a primary whose outputs differ is reverted.

Reports (called from pipeline_model.evaluate): leaked scratch paths (item 2), verbatim notes (item 3), the negatives list
rule (item 6), propagation and single-choice proofs (item 7), kit/scaffold recheck (item 8), the drift report (item 11),
all written to _analysis and summarised in v3e-summary.json. Read-only for the repository."""
import collections
import copy
import json
import pathlib
import re
import sys

import model as m
import traits_model as tm
import v3_heroes as v3h
import v3_proofs

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "generators"))
V3D = ROOT / "tmp" / "prototype-v3d" / "out_pipeline"  # previous evidence, read-only
POSE_FILE = re.compile(r"-(3qg|3qr|crouch)\.json$")
APPROVED = {"output": "art/1_Alpha/1_Prime/ordered/alpha-prime-ordered-crouch.json",
            "primary": "1_Alpha/1_Prime/ordered/alpha-prime-ordered.json", "pose": "crouch", "sex": "male",
            "drop": ("eye_neg", "skin_neg"),
            "cause": "approved negative cleanup (v3e): male alpha-prime-ordered-crouch drops eye_neg/skin_neg"}
LOG = {}


def jload(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def clear_caches(pm):
    tm.resolve_file.cache_clear()
    v3h.set_defaults_of.cache_clear()
    if hasattr(tm.read, "cache_clear"):
        tm.read.cache_clear()


# ---------- approved negative cleanup (item 6) ----------

def approved_expected(sex, rel, card):
    """early_parity: the out_items expectation with the one approved card change applied."""
    if sex == APPROVED["sex"] and "art/" + rel == APPROVED["output"]:
        return {k: v for k, v in card.items() if k not in APPROVED["drop"]}
    return card


def approved_cause(c, orig, card):
    """prompt parity: the approved change explains a male production ordered-crouch prompt that lost its overrides."""
    import later_model as lm
    rid = c["area"] + "/" + c["folder"] + "/" + lm.base_stem(c["stem"]) + ".json"
    if rid == APPROVED["output"] and any(k in orig and k not in card for k in APPROVED["drop"]):
        return APPROVED["cause"]
    return None


# ---------- manifest comparison ----------

def manifest_delta(before, after):
    """Rows where an output appears, disappears, or its id/card/metadata differ (recipe excluded: a folded variant's
    recipe is its primary's)."""
    rows = []
    for key in sorted(set(before) | set(after)):
        b, a = before.get(key, {}), after.get(key, {})
        for out in sorted(set(b) | set(a)):
            x, y = b.get(out), a.get(out)
            if x is None or y is None:
                rows.append({"character": key, "output": out, "kind": "added" if x is None else "removed"})
                continue
            meta = lambda v: {k: w for k, w in v.items() if k not in ("card", "recipe")}  # noqa: E731
            if x["id"] != y["id"] or meta(x) != meta(y):
                rows.append({"character": key, "output": out, "kind": "metadata"})
            elif not m.same(x["card"], y["card"]):
                approved = {k: v for k, v in x["card"].items() if k not in APPROVED["drop"]}
                if out == APPROVED["output"] and m.same(approved, y["card"]) and approved != x["card"]:
                    rows.append({"character": key, "output": out, "kind": "approved"})
                else:
                    rows.append({"character": key, "output": out, "kind": "card",
                                 "orderOnly": x["card"] == y["card"]})
    return rows


# ---------- drift rationalization (item 11) ----------

def tree_files(out, areas=("art", "animation")):
    for area in areas:
        base = out / area
        if base.is_dir():
            yield from sorted(base.rglob("*.json"))


def when_rules(obj):
    """Every `when` dict in a converted file (top level and sex sections)."""
    found = []
    if isinstance(obj, dict):
        if isinstance(obj.get("when"), dict):
            found.append(obj["when"])
        for s in ("female", "male"):
            if isinstance(obj.get(s), dict) and isinstance(obj[s].get("when"), dict):
                found.append(obj[s]["when"])
    return found


def normalise_trait_spellings(pm, log):
    """`when` values are matched case-insensitively (traits_model.mismatches), so "Female" and "female" are one value
    spelled two ways: write the canonical (most used) spelling. Values differing in more than case are questions."""
    spellings = collections.defaultdict(collections.Counter)
    files = collections.defaultdict(list)
    for p in tree_files(pm.OUT):
        for rule in when_rules(jload(p)):
            for axis, vals in rule.items():
                for v in vals if isinstance(vals, list) else [vals]:
                    spellings[(axis, str(v).casefold())][str(v)] += 1
                    files[(axis, str(v))].append(pm.posix(p.relative_to(pm.OUT)))
    canonical = {k: c.most_common(1)[0][0] for k, c in spellings.items()}
    rows = []
    for (axis, fold), c in sorted(spellings.items()):
        if len(c) < 2:
            continue
        canon = canonical[(axis, fold)]
        for old in sorted(x for x in c if x != canon):
            rows.append({"what": f"when.{axis} value", "old": old, "canonical": canon, "count": c[old],
                         "files": sorted(set(files[(axis, old)])), "promptEffect": "none",
                         "eligibilityEffect": "none (when values match case-insensitively)"})
    changed = set()
    for p in tree_files(pm.OUT):
        obj = jload(p)
        hit = False
        for rule in when_rules(obj):
            for axis, vals in rule.items():
                if isinstance(vals, list):
                    new = [canonical.get((axis, str(v).casefold()), v) for v in vals]
                    if new != vals:
                        rule[axis], hit = new, True
        if hit:
            pm.write(p, obj)
            changed.add(pm.posix(p.relative_to(pm.OUT)))
    log["normalised"] = rows
    log["filesEdited"] = sorted(changed)
    clear_caches(pm)


def drift_questions(pm, chars):
    """Spelling or key drift that is NOT obviously the same meaning: listed, never normalised."""
    import gen_prompt
    keys, comps = collections.Counter(), collections.Counter()
    key_files = collections.defaultdict(set)
    inline = collections.defaultdict(set)
    holders = []
    for p in tree_files(pm.OUT):
        obj = jload(p)
        if not isinstance(obj, dict):
            continue
        rel = pm.posix(p.relative_to(pm.OUT))
        for holder in [obj] + [obj[s] for s in ("female", "male") if isinstance(obj.get(s), dict)]:
            holders.append((rel, holder))
            for k, v in holder.items():
                keys[k] += 1
                key_files[k].add(rel)
                if k == "components" and isinstance(v, dict):
                    comps.update(v.keys())
    for rel, holder in holders:
        for k, v in holder.items():
            if isinstance(v, str) and k in comps and k != "component":
                inline[k].add(rel)

    def groups(counter):
        by = collections.defaultdict(list)
        for k in counter:
            by[re.sub(r"[-_ ]", "", k.lstrip("_")).casefold()].append(k)
        return {g: {k: counter[k] for k in v} for g, v in by.items() if len(v) > 1}

    questions = []
    for g, spell in sorted(groups(keys).items()):
        why = ("'_notes' is a settings-table comment in art/_settings/scene-recipes.json; 'notes' there could be read "
               "as a table section, so it is not renamed" if "_notes" in spell
               else "keys are read by name (a different key can mean a different token or field)")
        questions.append({"what": "file key spelled two ways", "spellings": spell,
                          "files": {k: sorted(key_files[k])[:10] for k in spell}, "why": why})
    for g, spell in sorted(groups(comps).items()):
        questions.append({"what": "component slot spelled two ways", "spellings": spell,
                          "why": "a slot name is a prompt token name; renaming changes which token is filled"})
    for k in sorted(inline):
        if k in comps:
            questions.append({"what": f"'{k}' given as inline text and as a component slot", "files": sorted(inline[k]),
                              "why": "inline text (card string key -> token) and a piece reference are two mechanisms "
                                     "for one slot; merging them changes which text renders"})
    if "component" in keys:
        questions.append({"what": "'component' (single reusable piece) beside 'components'", "count": keys["component"],
                          "why": "not drift: gen_prompt.resolve_component_tokens reads 'component' as its own mechanism"})
    questions.append({"what": "generator field aliases", "aliases": dict(gen_prompt._FIELD_ALIASES),
                      "why": "defaultGaze/defaultExpression already alias gaze/expression in tools/generators; the "
                             "pieces using them live in data/ (not converted), so nothing is normalised here"})
    trait_values = collections.defaultdict(collections.Counter)
    for h in chars.values():
        for axis, v in (h.get("traits") or {}).items():
            if isinstance(v, str):
                trait_values[axis][v] += 1
    for axis, c in sorted(trait_values.items()):
        for g, spell in groups(c).items():
            questions.append({"what": f"character trait {axis} spelled two ways", "spellings": spell,
                              "why": "identity data (data/) is not edited by the prototype"})
    tag_counts = collections.Counter()
    for p in (ROOT / "data/art").rglob("*.json"):
        try:
            obj = jload(p)
        except (ValueError, UnicodeDecodeError):
            continue
        if isinstance(obj, dict) and isinstance(obj.get("tags"), list):
            tag_counts.update(str(t) for t in obj["tags"])
    for g, spell in groups(tag_counts).items():
        questions.append({"what": "piece tag spelled two ways", "spellings": spell,
                          "why": "tags live in data/ (not converted); tag reads are exact"})
    return {"questions": questions,
            "inventory": {"fileKeys": len(keys), "componentSlots": len(comps), "pieceTags": len(tag_counts),
                          "traitAxes": {a: dict(c) for a, c in trait_values.items() if a in ("sex", "element", "class",
                                                                                              "bodyType", "race")}}}


# ---------- pose folding (item 5) ----------

def strip_pose(card):
    return {k: v for k, v in card.items() if k not in ("poses", "posed")}


def flatten_posed(posed, sex, catalog):
    """The shared part of a posed block as it applies to one sex (components merged in order)."""
    flat = {}
    for part in ({k: v for k, v in (posed or {}).items() if k not in ("female", "male") and k not in catalog},
                 (posed or {}).get(sex, {})):
        for k, v in part.items():
            if k == "components":
                flat.setdefault("components", {}).update(copy.deepcopy(v))
            elif k not in catalog:
                flat[k] = copy.deepcopy(v)
    return flat


def add_delta(flat, delta):
    out = copy.deepcopy(flat)
    for k, v in delta.items():
        if k == "components":
            out.setdefault("components", {}).update(copy.deepcopy(v))
        else:
            out[k] = copy.deepcopy(v)
    return out


def common_delta(deltas):
    """Keys every pose's delta shares with the same value."""
    if not deltas:
        return {}
    first, common = deltas[0], {}
    for k, v in first.items():
        if k == "components":
            cc = {ck: cv for ck, cv in v.items()
                  if all(ck in d.get("components", {}) and d["components"][ck] == cv for d in deltas[1:])}
            if cc:
                common["components"] = cc
        elif all(k in d and d[k] == v for d in deltas[1:]):
            common[k] = v
    return common


def minus(delta, common):
    out = {}
    for k, v in delta.items():
        if k == "components":
            cc = {ck: cv for ck, cv in v.items() if common.get("components", {}).get(ck, pm_absent) != cv}
            if cc:
                out["components"] = cc
        elif common.get(k, pm_absent) != v:
            out[k] = v
    return out


pm_absent = object()


def pose_groups(pm):
    """{primary path: {pose: variant path}} for every pose-variant file whose primary is a file or an item output."""
    catalog = jload(pm.HUMAN / "poses.json")
    sources = pm.load_catalog(pm.HUMAN)[0]
    groups = collections.defaultdict(dict)
    files = []
    for path in tree_files(pm.OUT, ("art",)):
        rel = pm.posix(path.relative_to(pm.OUT / "art"))
        if not POSE_FILE.search(path.name) or rel.startswith("_settings/"):
            continue
        files.append(path)
        code = POSE_FILE.search(path.name).group(1)
        primary = path.with_name(path.name[:-len(catalog[code]["suffix"] + ".json")] + ".json")
        base_rel = pm.posix(primary.relative_to(pm.HUMAN)) if pm.HUMAN in primary.parents else None
        if primary.exists() or (base_rel and base_rel in sources):
            groups[primary][code] = path
    return catalog, sources, groups, files


def char_of(pm, path):
    d = path.parent
    while d != pm.OUT:
        if (d / "_hero.json").exists():
            return d
        d = d.parent
    return None


def plan_fold(pm, catalog, sources, primary, variants):
    """The rewritten primary for one group, or a reason it cannot fold exactly."""
    base = pm.HUMAN in primary.parents
    if base:
        rel_p = pm.posix(primary.relative_to(pm.HUMAN))
        lp = sources[rel_p][0]
        levels = {code: sources[pm.posix(v.relative_to(pm.HUMAN))][0] for code, v in variants.items()}
        slug = None
        rid = rel_p
    else:
        lp = tm.resolve_file(str(primary))
        levels = {code: tm.resolve_file(str(v)) for code, v in variants.items()}
        cdir = char_of(pm, primary)
        if cdir is None:
            return None, {c: "local file outside a character folder" for c in variants}
        slug = cdir.name
        rel = pm.posix(primary.relative_to(cdir))
        rid = pm.folder_of(rel) + "/" + re.sub(rf"^{re.escape(slug)}-", "", primary.stem) + ".json"
    rules_p = {json.dumps({a: v for a, v in r.items() if a != "sex"}, sort_keys=True) for r in tm.conditions(lp)}
    reasons = {}
    for code, lv in levels.items():
        extra = {json.dumps({a: v for a, v in r.items() if a != "sex"}, sort_keys=True)
                 for r in tm.conditions(lv)} - rules_p - {"{}"}
        if extra:
            reasons[code] = "variant has its own non-sex when rule (a pose cannot carry it)"

    def eligible(lv, sex):
        return (not base) or tm.selected(tm.conditions(lv), {"sex": sex, "bodyType": "humanoid"})[0]

    sexes = [s for s in pm.SEXES if eligible(lp, s)]
    stem = rid[:-5].rsplit("/", 1)[-1]
    pose_source = {"{hero}-" + stem, f"{slug}-{stem}" if slug else None}
    cp = {s: pm.merge(lp, s) for s in sexes}
    wanted, targets, deltas = {}, {}, {}
    for code, lv in levels.items():
        for s in pm.SEXES:
            if eligible(lv, s) and s not in sexes:
                reasons[code] = "variant reaches a sex the primary does not (audience differs)"
        if code not in reasons:
            cv = {s: pm.merge(lv, s) for s in sexes if eligible(lv, s)}
            if any(c.get("poses") for c in cv.values()):
                reasons[code] = ("variant file is itself expanded into poses (a poses default reaches it); folding "
                                 "would drop its own pose outputs")
            elif any(c.get("poseSource") not in pose_source for c in cv.values()):
                reasons[code] = "variant is not a re-pose of this primary (poseSource differs)"
            targets[code] = cv
    codes = [c for c in variants if c not in reasons]
    if not codes:
        return None, reasons
    for s in sexes:
        poses = cp[s].get("poses")
        have = list(catalog) if poses == "all" else list(poses or [])
        add = [c for c in codes if s in targets[c]]
        want = set(have) | set(add) | ({"primary"} if add else set())
        wanted[s] = [c for c in catalog if c in want]
        old_posed = cp[s].get("posed") or {}
        deltas[s] = {}
        for code in wanted[s]:
            if code == "primary":
                continue
            b = pm.apply_posed(pm.apply_entry(strip_pose(cp[s]), catalog[code]), old_posed, s, code, catalog)
            if code in targets and s in targets[code]:
                t = {k: v for k, v in targets[code][s].items() if k not in ("poses", "posed")}
            else:
                t = b
            if base and rel_p == APPROVED["primary"] and code == APPROVED["pose"] and s == APPROVED["sex"]:
                t = {k: v for k, v in t.items() if k not in APPROVED["drop"]}
            deltas[s][code] = pm.delta_of(b, t)
    shared, per_pose = {}, collections.defaultdict(dict)
    for s in sexes:
        codes_s = [c for c in wanted[s] if c != "primary"]
        common = common_delta([deltas[s][c] for c in codes_s])
        shared[s] = add_delta(flatten_posed(cp[s].get("posed"), s, catalog), common)
        for c in codes_s:
            rest = minus(deltas[s][c], common)
            per_pose[c][s] = rest
    posed = pm.sectioned(shared) if len(sexes) > 1 else shared[sexes[0]]
    for c, per in per_pose.items():
        if any(per.values()):
            posed[c] = pm.sectioned(per) if len(per) > 1 else next(iter(per.values()))
    same_poses = len({json.dumps(wanted[s]) for s in sexes}) == 1
    as_value = lambda w: "all" if w == list(catalog) else w  # noqa: E731
    # Local check before the manifest check: the folded expansion reproduces every target exactly.
    for s in sexes:
        card = {**strip_pose(cp[s]), "poses": as_value(wanted[s]), **({"posed": posed} if posed else {})}
        got = pm.expand_poses(rid, copy.deepcopy(card), catalog, s)
        for code in [c for c in wanted[s] if c != "primary"]:
            key = rid[:-5] + catalog[code]["suffix"] + ".json"
            g = {k: v for k, v in got[key].items() if k not in ("poseSource", "__poseWhen")}
            if code in targets and s in targets[code]:
                t = {k: v for k, v in targets[code][s].items() if k not in ("poseSource", "poses", "posed")}
            else:
                t = {k: v for k, v in pm.apply_posed(pm.apply_entry(strip_pose(cp[s]), catalog[code]),
                                                     cp[s].get("posed") or {}, s, code, catalog).items()}
            if base and rel_p == APPROVED["primary"] and code == APPROVED["pose"] and s == APPROVED["sex"]:
                t = {k: v for k, v in t.items() if k not in APPROVED["drop"]}
            if not m.same(g, t):
                why = ("component order would change" if g == t else "folded expansion differs from the file")
                if code in variants:
                    reasons[code] = why
                else:
                    return None, {c: f"{why} (for an existing {code} expansion)" for c in variants}
    if any(c in reasons for c in codes):
        return None, {c: reasons.get(c, "another pose of this primary cannot fold") for c in variants}
    raw = jload(primary) if primary.exists() else {}
    new = {k: v for k, v in raw.items() if k not in ("poses", "posed")}
    for s in ("female", "male"):
        if isinstance(new.get(s), dict):
            new[s] = {k: v for k, v in new[s].items() if k not in ("poses", "posed")}
    if same_poses:
        new["poses"] = as_value(wanted[sexes[0]])
    else:
        for s in sexes:
            if wanted[s]:
                new.setdefault(s, {})["poses"] = as_value(wanted[s])
    if posed:
        new["posed"] = posed
    return new, reasons


def fold_pose_variants(pm, found, log):
    catalog, sources, groups, files = pose_groups(pm)
    log["poseFilesBefore"] = sorted(pm.posix(p.relative_to(pm.OUT)) for p in files)
    plans, unfolded = {}, {}
    for primary, variants in sorted(groups.items()):
        new, reasons = plan_fold(pm, catalog, sources, primary, variants)
        for code, why in reasons.items():
            unfolded[pm.posix(variants[code].relative_to(pm.OUT))] = why
        if new is not None:
            plans[primary] = (new, {c: v for c, v in variants.items() if c not in reasons})
    grouped = {p for vs in groups.values() for p in vs.values()}
    for p in files:
        if p not in grouped:
            unfolded[pm.posix(p.relative_to(pm.OUT))] = "no primary file or catalogue output beside it"
    return catalog, plans, unfolded


def apply_plans(pm, plans):
    saved = {}
    for primary, (new, variants) in plans.items():
        saved[primary] = (primary.read_bytes() if primary.exists() else None,
                          {c: (v, v.read_bytes()) for c, v in variants.items()})
        pm.write(primary, new)
        for v in variants.values():
            v.unlink()
    return saved


def revert(pm, primary, saved):
    data, variants = saved
    if data is None:
        primary.unlink()
    else:
        primary.write_bytes(data)
    for v, b in variants.values():
        v.write_bytes(b)


def owner_of(pm, plans, row, catalog):
    out = row["output"]
    folder, stem = out.rsplit("/", 1)
    suffixes = [e["suffix"] for e in pm.pose_catalog(catalog).values()]
    for primary, (_, variants) in plans.items():
        if pm.HUMAN in primary.parents:
            pfolder = "art/" + pm.folder_of(pm.posix(primary.relative_to(pm.HUMAN)))
            pstem = primary.stem
        else:
            cdir = char_of(pm, primary)
            pfolder = "art/" + pm.folder_of(pm.posix(primary.relative_to(cdir)))
            pstem = re.sub(rf"^{re.escape(cdir.name)}-", "", primary.stem)
        stems = {pstem} | {pstem + catalog[c]["suffix"] for c in variants}  # a variant's own expansions too
        if folder.rstrip("/") == pfolder.rstrip("/") and stem in {s + x + ".json" for s in stems for x in suffixes}:
            return primary
    return None


def tree_steps(pm, found):
    """v3e tree steps, verified against a full manifest rebuild (outputs must stay equal but for the approved change)."""
    log = LOG.setdefault("tree", {})
    print("v3e: manifest before drift rationalization and pose folding...")
    before = pm.build_manifest(found, pm.source_catalogs())["manifest"]
    log["drift"] = {}
    normalise_trait_spellings(pm, log["drift"])
    catalog, plans, unfolded = fold_pose_variants(pm, found, log)
    saved = apply_plans(pm, plans)
    clear_caches(pm)
    rounds = []
    while True:
        after = pm.build_manifest(found, pm.source_catalogs())["manifest"]
        rows = [r for r in manifest_delta(before, after) if r["kind"] != "approved"]
        rounds.append(len(rows))
        if not rows:
            break
        bad = collections.defaultdict(list)
        for r in rows:
            bad[owner_of(pm, plans, r, catalog)].append(r)
        assert None not in bad, f"v3e tree steps changed outputs outside any folded group: {bad[None][:5]}"
        for primary, rs in bad.items():
            revert(pm, primary, saved.pop(primary))
            why = ("component order would change (manifest)" if all(r.get("orderOnly") for r in rs)
                   else f"manifest differs after folding ({rs[0]['kind']}: {rs[0]['output']})")
            for c, v in plans.pop(primary)[1].items():
                unfolded[pm.posix(v.relative_to(pm.OUT))] = why
        clear_caches(pm)
        assert len(rounds) < 6, rounds
    approved = [r for r in manifest_delta(before, after) if r["kind"] == "approved"]
    log["verification"] = {"rounds": rounds, "outputsCompared": sum(len(v) for v in before.values()),
                           "unexplained": 0, "approvedChanges": len(approved),
                           "approvedCharacters": sorted(r["character"] for r in approved)}
    males = sorted(k for k, outs in before.items() if APPROVED["output"] in outs
                   and str(found[k]["traits"].get("sex")).lower() == "male")
    assert approved and sorted(r["character"] for r in approved) == males, (len(approved), len(males))
    log["folded"] = [{"primary": pm.posix(p.relative_to(pm.OUT)),
                      "variantsRemoved": sorted(pm.posix(v.relative_to(pm.OUT)) for v in vs.values()),
                      "poses": new.get("poses") or {s: new[s].get("poses") for s in pm.SEXES if s in new},
                      "posed": new.get("posed")} for p, (new, vs) in sorted(plans.items())]
    log["unfolded"] = [{"file": f, "reason": r} for f, r in sorted(unfolded.items())]
    after_files = sorted(pm.posix(p.relative_to(pm.OUT)) for p in tree_files(pm.OUT, ("art",))
                         if POSE_FILE.search(p.name) and not p.relative_to(pm.OUT).as_posix().startswith("art/_settings"))
    log["poseFilesAfter"] = after_files
    assert set(after_files) == set(unfolded), "every remaining pose file must carry a reason"
    print(f"v3e: pose files {len(log['poseFilesBefore'])} -> {len(after_files)}; "
          f"{sum(len(f['variantsRemoved']) for f in log['folded'])} folded; verification rounds {rounds}")
    return log


# ---------- reports ----------

def scan_leaks(out):
    rows = []
    if not out.is_dir():
        return None
    for p in sorted(out.rglob("*.json")):
        rel = p.relative_to(out).as_posix()
        if rel.startswith("_analysis/"):
            continue
        text = p.read_text(encoding="utf-8-sig")
        hits = sorted(set(re.findall(r"tmp/[^\"\s]*|[^\"\s]*prototype-v3[^\"\s]*", text)))
        if hits:
            rows.append({"file": rel, "paths": hits[:5]})
    return rows


def approved_evidence(pm, man, keys):
    """Prompt effect of the one approved change: each male production ordered-crouch rendered from production and from
    the candidate card; the only lines removed must be the dropped overrides' text."""
    import difflib
    rows = []
    for key in keys:
        got = man.get(key, {}).get(APPROVED["output"])
        path = f"data/art/_sets/{key}/1_Alpha/1_Prime/ordered/{got['id']}.json" if got else None
        if not got or not (ROOT / path).exists():
            rows.append({"character": key, "production": None})
            continue
        orig = jload(ROOT / path)
        dropped = {str(orig[k]).strip().rstrip(",") for k in APPROVED["drop"] if isinstance(orig.get(k), str)}
        a = render_prompt(pm, path, orig)
        b = render_prompt(pm, path, {"artId": orig.get("artId"), "heroArt": orig.get("heroArt"), **got["card"]})
        diff = [x for x in difflib.unified_diff(str(a).splitlines(), str(b).splitlines(), lineterm="", n=0)
                if x[:1] in "+-" and not x.startswith(("+++", "---"))]
        removed = [x[1:].strip().rstrip(",") for x in diff if x.startswith("-")]
        rows.append({"character": key, "production": path, "hadOverrides": sorted(dropped),
                     "removedLines": removed, "addedLines": [x[1:].strip() for x in diff if x.startswith("+")],
                     "onlyNegativesChanged": set(removed) <= dropped})
    return rows


def leak_report(pm):
    before, after = scan_leaks(V3D), scan_leaks(pm.OUT)
    homes = dict(sorted(v3h.SCRATCH_HOMES.items()))
    return {"v3d": {"files": len(before) if before is not None else None, "samples": (before or [])[:10]},
            "v3e": {"files": len(after), "rows": after},
            "dataHomes": {"count": len(homes), "map": homes,
                          "rule": "cards name data/art/<rel>; the prototype reads scratch out_pipeline/art/<rel> "
                                  "while the repository file does not exist"}}


def note_texts(root, areas=("art", "animation")):
    for area in areas:
        for sub in ("_sets", "_base_sets"):
            base = root / area / sub
            if not base.is_dir():
                continue
            for p in base.rglob("*.json"):
                obj = jload(p)
                if not isinstance(obj, dict):
                    continue
                for holder in [obj] + [obj[s] for s in ("female", "male") if isinstance(obj.get(s), dict)]:
                    if isinstance(holder.get("notes"), str):
                        yield p, holder["notes"]


def notes_report(pm, later_stats=None):
    production = {n for _, n in note_texts(ROOT / "data")}

    def classify(root):
        c, bad = collections.Counter(), []
        for p, n in note_texts(root):
            if n in production:
                c["verbatim"] += 1
            elif re.search(r"\{(hero|Hero|HERO_DIR)\}", n):
                c["sharedTokenised"] += 1
            else:
                c["prototypeAuthored"] += 1
            if n not in production and re.search(r"prompts/[^\s\"]*\{(hero|Hero|HERO|HERO_DIR)\}", n):
                bad.append({"file": p.relative_to(root).as_posix(), "note": n[:160]})
        return {"counts": dict(c), "rewrittenArchivePaths": len(bad), "samples": bad[:10]}
    before = classify(V3D) if V3D.is_dir() else None
    after = classify(pm.OUT)
    assert after["rewrittenArchivePaths"] == 0, after["samples"]
    return {"v3d": before, "v3e": after,
            "rule": "notes are copied verbatim; a note is tokenised only when several characters' copies of one "
                    "shared recipe carry the same tokenised text and it names no prompts/ path"}


def negatives_report(pm):
    """Item 6 list rule on the data pieces: absent inherits, plain list replaces, [] clears, "{{BASE}}" splices.
    Converted copies (scratch only) write "{{BASE}}" where today's append is relied on; every piece resolves the same."""
    import gen_prompt
    conv_root = pm.OUT / "_v3e" / "piece-negatives"
    pieces = {}
    for p in sorted((ROOT / "data").rglob("*.json")):
        try:
            obj = jload(p)
        except (ValueError, UnicodeDecodeError):
            continue
        if isinstance(obj, dict) and ("negatives" in obj or "extends" in obj):
            pieces[pm.posix(p.relative_to(ROOT))] = obj
    today, broken = {}, {}
    for rel in pieces:
        try:
            today[rel] = list(gen_prompt._load_chain(ROOT / rel).get("negatives", []))
        except SystemExit as e:
            broken[rel] = str(e)
    converted, candidates = {}, collections.defaultdict(list)
    for rel, obj in pieces.items():
        if rel not in today or "negatives" not in obj or not obj.get("extends") or obj["extends"] not in today:
            continue
        base = today[obj["extends"]]
        own = list(obj["negatives"])
        if base:
            converted[rel] = ["{{BASE}}", *own]
            if not own:
                candidates["emptyListWasNoOp"].append({"piece": rel, "note": "[] appended nothing; written as "
                                                       "[\"{{BASE}}\"] to keep today's result"})
            dup = [n for n in own if n in base]
            if dup:
                candidates["ownRepeatsInherited"].append({"piece": rel, "repeats": dup})
    for rel, negs in converted.items():
        pm.write(conv_root / rel, {**pieces[rel], "negatives": negs})

    def resolve(rel, seen=()):
        obj = jload(conv_root / rel) if (conv_root / rel).exists() else pieces.get(rel) or jload(ROOT / rel)
        parent = obj.get("extends")
        base = resolve(parent, seen + (rel,)) if parent and parent not in seen else []
        if "negatives" not in obj:
            return base
        own = obj["negatives"]
        if "{{BASE}}" not in own:
            return list(own)
        out = []
        for n in own:
            out.extend(base if n == "{{BASE}}" else [n])
        return list(dict.fromkeys(out))
    mismatches = [rel for rel in today if resolve(rel) != today[rel]]
    assert not mismatches, mismatches[:10]
    card_overrides = []
    for p in tree_files(pm.OUT, ("art",)):
        obj = jload(p)
        for where, holder in [("", obj)] + [(s + ".", obj[s]) for s in ("female", "male") if isinstance(obj.get(s), dict)]:
            keys = [k for k in ("eye_neg", "skin_neg") if isinstance(holder.get(k), str)]
            if keys:
                card_overrides.append({"file": pm.posix(p.relative_to(pm.OUT)), "keys": [where + k for k in keys]})
    candidates["cardLevelEyeSkinNegOverrides"] = card_overrides
    with_negs = sum(1 for o in pieces.values() if "negatives" in o)
    return {"rule": "absent inherits; a plain list replaces; [] clears; \"{{BASE}}\" splices the inherited list",
            "piecesWithNegatives": with_negs, "piecesResolved": len(today), "unresolvable": broken,
            "convertedToBase": len(converted), "convertedFiles": sorted(converted),
            "plainListsUnchanged": with_negs - len(converted),
            "parity": {"compared": len(today), "mismatches": len(mismatches)},
            "approvedChange": {k: v for k, v in APPROVED.items() if k != "primary"},
            "candidates": {k: {"count": len(v), "rows": v} for k, v in candidates.items()},
            "note": "candidates are reported only; the single approved change is the male ordered-crouch card"}


def kit_scaffold_recheck(pm):
    now = jload(pm.OUT / "_analysis/retirement-checks.json")
    prev = jload(V3D / "_analysis/retirement-checks.json") if (V3D / "_analysis/retirement-checks.json").exists() else {}
    kv = now["kitValues"]
    assert kv["kits"] == 32, kv["kits"]
    assert kv["found"] + kv["stale"] == kv["values"], kv
    assert sum(kv["staleByReason"].values()) == kv["stale"]
    pick = lambda r: {"kits": r["kitValues"]["kits"], "values": r["kitValues"]["values"],  # noqa: E731
                      "found": r["kitValues"]["found"], "stale": r["kitValues"]["stale"],
                      "scaffoldHeroPieces": r["scaffoldHeroPieces"]["count"],
                      "scaffoldInventoryFiles": r["scaffoldInventory"]["files"]} if r else None
    return {"v3e": pick(now), "v3d": pick(prev), "reconciles": True,
            "staleByReason": kv["staleByReason"],
            "changedSinceV3d": {k: [pick(prev)[k], pick(now)[k]] for k in pick(now)
                                if prev and pick(prev)[k] != pick(now)[k]}}


def render_prompt(pm, path, card):
    import gen_prompt
    saved = gen_prompt.load_card, gen_prompt.write_prompt
    captured = {}
    gen_prompt.load_card = lambda p: copy.deepcopy(card) if pm.posix(p) == path else saved[0](p)

    def write_prompt(prompt, text, dry_run=False, note=""):
        captured["text"] = text
        return "captured"
    gen_prompt.write_prompt = write_prompt
    try:
        gen_prompt.generate(path)
    except SystemExit as e:
        return f"ERROR {e}"
    finally:
        gen_prompt.load_card, gen_prompt.write_prompt = saved
    return captured.get("text")


def single_choice(pm, chars, sources, man, folded):
    """One recipe + pose for one character resolves to the batch's card, prompt and render path."""
    import source_naming as sn
    shares = pm.collect_shares(chars)[0]
    candidates = []
    for f in folded:
        if not f["primary"].startswith("art/_base_sets/human/"):
            continue
        rid = f["primary"][len("art/_base_sets/human/"):]
        for v in f["variantsRemoved"]:
            candidates.append((rid, v[len("art/_base_sets/human/"):]))
    for key in sorted(chars):
        h = chars[key]
        if h.get("proposalOnly") or not h.get("identity"):
            continue
        for rid, variant in candidates:
            out = "art/" + variant
            batch = man[key].get(out)
            if not batch or batch["origin"] != "base" or batch.get("missingPiece"):
                continue
            path = f"data/art/_sets/{key}/{pm.folder_of(variant)}/{batch['id']}.json"
            if not (ROOT / path).exists():
                continue
            one = pm.expand_character(h, sources, shares, chars, only={"area": "art", "rid": rid, "variant": variant})[0]
            assert list(one) == [out], list(one)
            orig = jload(ROOT / path)
            wrap = lambda c: {"artId": orig.get("artId"), "heroArt": orig.get("heroArt"), **c}  # noqa: E731
            prompt_batch = render_prompt(pm, path, wrap(batch["card"]))
            prompt_one = render_prompt(pm, path, wrap(one[out]["card"]))
            folder = pm.folder_of(variant)
            siblings = [f"data/art/_sets/{key}/{pm.folder_of(o[4:])}/{v['id']}.json"
                        for o, v in man[key].items() if o.startswith("art/") and pm.folder_of(o[4:]) == folder]
            names = [sn.parse(p) for p in siblings]
            name = sn.parse(path)
            wf = name.workflow("qwen")
            batch_prefix = sn.render_prefixes(names, "qwen")[wf]
            # The single choice places itself among the full declared sibling set of its folder (every recipe and
            # pose declared there for this character), computed without the batch.
            declared = pm.expand_character(h, sources, shares, chars, only={"area": "art", "folder": folder})[0]
            sibling_set = sorted(f"data/art/_sets/{key}/{pm.folder_of(o[4:])}/{v['id']}.json"
                                 for o, v in declared.items())
            one_prefix = sn.render_prefixes([sn.parse(p) for p in sibling_set], "qwen")[wf]
            lone_prefix = sn.render_prefixes([name], "qwen")[wf]
            holds = (m.same(batch["card"], one[out]["card"]) and one[out]["id"] == batch["id"]
                     and prompt_batch == prompt_one and not str(prompt_one).startswith("ERROR")
                     and batch_prefix == one_prefix and sorted(siblings) == sibling_set)
            return {"holds": holds, "character": key, "recipe": rid, "pose": variant, "output": out,
                    "id": batch["id"], "productionPath": path, "cardEqual": m.same(batch["card"], one[out]["card"]),
                    "promptEqual": prompt_batch == prompt_one, "promptChars": len(prompt_one or ""),
                    "renderPrefix": {"batch": batch_prefix, "singleChoice": one_prefix,
                                     "loneWithoutSiblings": lone_prefix,
                                     "siblingsInFolder": len(sibling_set),
                                     "siblingRuleMatters": lone_prefix != batch_prefix}}
    return {"holds": False, "error": "no folded base pose output with a production file to compare"}


def propagation_proofs(pm, chars, sources, built):
    man = built["manifest"]
    before = {k: set(v) for k, v in man.items()}
    humanoids = sorted(k for k, h in chars.items() if h["traits"].get("bodyType") == "humanoid"
                       and not h.get("proposalOnly"))
    results = []
    # (a) a new shared recipe in _base_sets reaches every eligible character.
    rel = "1_Alpha/1_Prime/v3e-proof/alpha-prime-v3e-proof.json"
    with pm.TempFiles() as t:
        t.put(pm.HUMAN / rel, {"name": "v3e propagation proof", "edit_name": "v3e proof"})
        src = pm.source_catalogs()
        levels = src[("art", "human")][0][rel][0]
        eligible = set()
        for k in humanoids:
            set_root = pm.OUT / "art/_sets" / k.split("/")[0]
            lv = levels + pm.folder_overlays(set_root, rel) + pm.folder_overlays(pm.OUT / "art/_sets" / k, rel)
            if tm.selected(tm.conditions(lv), chars[k]["traits"])[0]:
                eligible.add(k)
        after = pm.build_manifest(chars, src)["manifest"]
        files = v3_proofs.touched(pm, t.created + list(t.saved))
    gained = {k: sorted(set(after[k]) - before[k]) for k in after if set(after[k]) != before[k]}
    lost = {k: sorted(before[k] - set(after[k])) for k in after if before[k] - set(after[k])}
    target = "art/" + rel
    holds = (set(gained) == eligible and all(v == [target] for v in gained.values()) and not lost
             and files["characterFiles"] == 0)
    results.append(v3_proofs.proof("v3e 7a a new shared recipe in _base_sets reaches every eligible character", holds,
                                   files, recipe="art/_base_sets/human/" + rel, eligible=len(eligible),
                                   gaining=len(gained), humanoids=len(humanoids), lost=lost))
    # (b) a new character = identity + one-line _hero.json gets the full eligible catalogue.
    like = "sovereign-females/female"
    new_key = "sovereign-females/v3enewcomer"
    with pm.TempFiles() as t:
        ref = chars[like]
        traits = {k: v for k, v in ref["traits"].items() if k in ("race", "class", "sex", "element")}
        ipath, ident = v3h.overlay_identity(pm.OUT, new_key, ref["identity"], traits, "v3e proof 7b new character")
        t.put(ipath, ident)
        hero = {"identity": pm.posix(ipath.relative_to(pm.ROOT))}
        t.put(pm.OUT / "art/_sets" / new_key / "_hero.json", hero)
        clear_caches(pm)
        found = pm.discover()
        b = pm.build_manifest({**chars, new_key: found[new_key]}, sources)
        outs = b["manifest"][new_key]
        na = {e["output"] for e in b["notApplicable"].get(new_key, [])}
        na |= {e["output"] for e in b["info"].get(new_key, []) if isinstance(e, dict) and e.get("notApplicable")}
        files = v3_proofs.touched(pm, t.created)
    clear_caches(pm)
    catalogue = {k for k, v in man[like].items() if v["origin"] in ("base", "set")}
    local_overrides = {k for k, v in man[like].items() if v["origin"] == "local"}
    missing = sorted(catalogue - set(outs) - na)
    beyond = sorted(set(outs) - catalogue - local_overrides)
    holds = not missing and not beyond and files["characterFiles"] == 0 and len(json.dumps(hero).splitlines()) == 1
    results.append(v3_proofs.proof("v3e 7b a new character (identity + one-line _hero.json) gets the full eligible "
                                   "catalogue", holds, files, character=new_key, heroJson=hero, reference=like,
                                   workflows=len(outs), referenceCatalogue=len(catalogue), missing=missing[:10],
                                   notApplicable=len(na & catalogue), beyondCatalogue=beyond[:10],
                                   referenceLocalOverridesReachedAsShared=len(set(outs) & local_overrides)))
    # (c) a new pose in poses.json reaches every folder declaring poses "all".
    all_rids = collections.defaultdict(set)
    current, moved = {}, {}
    orig_expand, orig_char, orig_fallback = pm.expand_poses, pm.expand_character, v3h.apply_fallback_output

    def expand_poses(rid, card, catalog, sex):
        if card.get("poses") == "all":
            all_rids[current["key"]].add(rid)
        return orig_expand(rid, card, catalog, sex)

    def expand_character(h, *a, **k):
        current["key"] = h["directory"]
        return orig_char(h, *a, **k)

    def apply_fallback_output(variant, body, fell_back):  # the honest heels rename moves an output (v3a item 9)
        new, body = orig_fallback(variant, body, fell_back)
        if new != variant:
            moved[(current["key"], variant)] = new
        return new, body
    with pm.TempFiles() as t:
        cat = jload(pm.HUMAN / "poses.json")
        t.put(pm.HUMAN / "poses.json", {**cat, "v3eproof": {"suffix": "-v3eproof", "fields": {"edit_name": "v3e proof"}}})
        pm.expand_poses, pm.expand_character, v3h.apply_fallback_output = (expand_poses, expand_character,
                                                                           apply_fallback_output)
        try:
            after = pm.build_manifest(chars, pm.source_catalogs())["manifest"]
        finally:
            pm.expand_poses, pm.expand_character, v3h.apply_fallback_output = orig_expand, orig_char, orig_fallback
        files = v3_proofs.touched(pm, t.created + list(t.saved))
    clear_caches(pm)
    gained = {(k, o) for k in after for o in set(after[k]) - before[k]}
    lost = {(k, o) for k in after for o in before[k] - set(after[k])}
    # Each "all" recipe yields one new output, in whichever area it was expanded (moved where the heels rename
    # moves every pose of that recipe).
    proof_out = lambda k, rid: moved.get((k, rid[:-5] + "-v3eproof.json"), rid[:-5] + "-v3eproof.json")  # noqa: E731
    per_recipe = {(k, rid): {a + "/" + proof_out(k, rid) for a in ("art", "animation")}
                  for k, rids in all_rids.items() for rid in rids}
    reached = {kr for kr, outs in per_recipe.items() if any((kr[0], o) in gained for o in outs)}
    expected = {(kr[0], o) for kr, outs in per_recipe.items() for o in outs}
    unexpected = gained - expected
    holds = bool(gained) and reached == set(per_recipe) and not unexpected and not lost \
        and files["characterFiles"] == 0
    results.append(v3_proofs.proof("v3e 7c a new pose in poses.json reaches every folder declaring poses \"all\"",
                                   holds, files, edit="art/_base_sets/human/poses.json (+1 entry)",
                                   recipesDeclaringAll=len({rid for rids in all_rids.values() for rid in rids}),
                                   characterRecipePairs=len(per_recipe), newOutputs=len(gained),
                                   movedByHeelsRename=len(moved),
                                   charactersGaining=len({k for k, _ in gained}),
                                   unexpected=sorted(map(list, unexpected))[:10],
                                   notReached=sorted(map(list, set(per_recipe) - reached))[:10]))
    return results


def report(pm, chars, sources, built, later_stats=None):
    a = pm.OUT / "_analysis"
    tree = LOG.get("tree", {})
    leaks = leak_report(pm)
    assert leaks["v3e"]["files"] == 0, leaks["v3e"]["rows"][:5]
    notes = notes_report(pm, later_stats)
    negatives = negatives_report(pm)
    evidence = approved_evidence(pm, built["manifest"], tree.get("verification", {}).get("approvedCharacters", []))
    assert all(r["onlyNegativesChanged"] for r in evidence if r.get("hadOverrides")), evidence
    negatives["approvedChange"]["promptEvidence"] = {
        "characters": len(evidence), "withProductionFile": sum(1 for r in evidence if r.get("production")),
        "productionHadOverrides": sum(1 for r in evidence if r.get("hadOverrides")),
        "onlyNegativeLinesChanged": sum(1 for r in evidence if r.get("hadOverrides") and r["onlyNegativesChanged"]),
        "note": "where production carried the overrides, the only prompt lines removed are their text and the palette "
                "negatives render instead; a production file without them (Angelo) already differed before v3e",
        "rows": evidence}
    kits = kit_scaffold_recheck(pm)
    proofs = propagation_proofs(pm, chars, sources, built)
    single = single_choice(pm, chars, sources, built["manifest"], tree.get("folded", []))
    proofs.append(v3_proofs.proof("v3e 7 single choice equals the static batch (card, prompt, render path)",
                                  single["holds"], v3_proofs.touched(pm, []),
                                  **{k: v for k, v in single.items() if k != "holds"}))
    drift = {"normalised": tree.get("drift", {}).get("normalised", []),
             "filesEdited": tree.get("drift", {}).get("filesEdited", []),
             **drift_questions(pm, chars),
             "rule": "normalise only a pure spelling/alias of one meaning (prompt effect none or explained); anything "
                     "that could change meaning or eligibility is a question; prompt wording is never de-duplicated"}
    share = {"key": "shareWith", "selfMeansOwnerOnly": True,
             "convertedFilesWithShareWith": sorted(pm.posix(p.relative_to(pm.OUT)) for p in tree_files(pm.OUT)
                                                   if "shareWith" in jload(p)),
             "convertedFilesWithCharacterKey": sorted(pm.posix(p.relative_to(pm.OUT)) for p in tree_files(pm.OUT)
                                                      if isinstance(jload(p), dict) and "character" in jload(p))}
    assert share["convertedFilesWithShareWith"] and not share["convertedFilesWithCharacterKey"], share
    rename = {"evetteKrisDropped": not v3h.GENERIC_RENAME, "dropped": v3h.DROPPED_GENERIC_RENAME,
              "characterFoldersPresent": sorted(k for k in chars if k in v3h.DROPPED_GENERIC_RENAME),
              "renamedFoldersPresent": sorted(k for k in chars if k in v3h.DROPPED_GENERIC_RENAME.values())}
    assert rename["evetteKrisDropped"] and not rename["renamedFoldersPresent"] and rename["characterFoldersPresent"]
    poses = {"before": len(tree.get("poseFilesBefore", [])), "after": len(tree.get("poseFilesAfter", [])),
             "folded": tree.get("folded", []), "unfolded": tree.get("unfolded", []),
             "verification": tree.get("verification", {}),
             "byReason": dict(collections.Counter(r["reason"] for r in tree.get("unfolded", []))),
             "v3dHumanAndSarazin": {"human": sum(1 for p in tree.get("poseFilesBefore", [])
                                                 if p.startswith("art/_base_sets/human/")),
                                    "sets": sum(1 for p in tree.get("poseFilesBefore", []) if p.startswith("art/_sets/"))}}
    pm.write(a / "v3e-pose-folds.json", poses)
    pm.write(a / "v3e-leaks.json", leaks)
    pm.write(a / "v3e-notes.json", notes)
    pm.write(a / "v3e-negatives.json", negatives)
    pm.write(a / "v3e-proofs.json", proofs)
    pm.write(a / "drift-rationalization.json", drift)
    summary = {
        "shareWith": {k: (len(v) if isinstance(v, list) else v) for k, v in share.items()},
        "evetteKris": rename,
        "leakedScratchPaths": {"v3d": leaks["v3d"]["files"], "v3e": leaks["v3e"]["files"],
                               "dataHomes": leaks["dataHomes"]["count"]},
        "notes": {"v3d": notes["v3d"], "v3e": notes["v3e"]["counts"],
                  "rewrittenArchivePaths": notes["v3e"]["rewrittenArchivePaths"]},
        "poseFiles": {k: poses[k] for k in ("before", "after", "byReason", "v3dHumanAndSarazin")} | {
            "foldedFiles": sum(len(f["variantsRemoved"]) for f in poses["folded"]),
            "primariesRewritten": len(poses["folded"]), "verification": poses["verification"]},
        "negatives": {k: negatives[k] for k in ("piecesWithNegatives", "piecesResolved", "convertedToBase",
                                               "plainListsUnchanged", "parity")}
                     | {"candidates": {k: v["count"] for k, v in negatives["candidates"].items()},
                        "approvedChanges": tree.get("verification", {}).get("approvedChanges"),
                        "approvedPromptEvidence": {k: v for k, v in negatives["approvedChange"]["promptEvidence"].items()
                                                   if k != "rows"}},
        "proofs": {p["proof"]: {"holds": p["holds"], "characterFiles": p["filesTouched"]["characterFiles"]}
                   for p in proofs},
        "kitsAndScaffolds": kits,
        "drift": {"normalised": [{k: r[k] for k in ("what", "old", "canonical", "count", "promptEffect")}
                                 for r in drift["normalised"]],
                  "filesEdited": len(drift["filesEdited"]), "questions": len(drift["questions"])},
    }
    pm.write(a / "v3e-summary.json", summary)
    failed = [p["proof"] for p in proofs if not p["holds"]]
    assert not failed, f"v3e proofs failed: {failed}"
    return summary
