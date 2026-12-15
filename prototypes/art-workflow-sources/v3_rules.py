"""v3a selection and diagnostic rules (December 12 decisions) used by pipeline_model.py.

Disposable prototype code. Every function edits only the scratch candidate tree (out_pipeline) or returns
reports; nothing here writes repository data. pipeline_model passes itself in where a function needs its
helpers, so this module never imports pipeline_model (it runs as __main__).

Rules covered here:
- Sex-split wardrobe defaults: female-coded default slots move into a "female" section (item 1).
- Outfit audience: no folder-wide sex gates in 1_Alpha/4_Outfits; piece tags decide (item 2).
- Binding pose `when` (item 3) lives in pipeline_model.expand_character; pose_binding() reports it.
- Videos follow their scene, including borrowed -as-<owner> scenes (item 4).
- Trait vocabulary: a `when` value outside the known vocabulary is an ERROR (item 6).
- Required traits per base and set; non-required absent traits are quiet "not applicable" (items 8, 11).
- Honest output names: no recipe output name may hide a generic fallback (item 9).
- Diagnostics grouped by cause with counts (item 10).
"""
import collections
import json
import pathlib
import re

import items
import traits_model as tm

ROOT = tm.ROOT
SEXES = tm.SEXES
FEMALE_FOOTWEAR = re.compile(r"(barefoot|heels|anklet|stiletto)")
SPLIT_PHASES = ("4_Wardrobe", "5_Scenes", "6_Finish", "7_Video", "1_Alpha/4_Outfits")
# Male footwear where a female-coded default moved out: the piece the data itself names as the male default
# ("Default footwear for male heroes across all three archetype groups"; compatibleStages armor, scene). It is
# also the majority non-female male footwear across production male cards (31). Proposal; the user confirms.
MALE_FOOTWEAR_DEFAULT = "data/art/wardrobe/footwear/boots/combat-boots.json"
MALE_FOOTWEAR_PHASES = ("4_Wardrobe", "5_Scenes", "6_Finish", "7_Video")
HUMAN_REQUIRED = ["sex"]  # race joins once every human identity fills it (design: "plus race once filled")
SET_REQUIRED = {"angel-primes": ["element", "class"], "drakn-sisters": ["element", "class"]}
# Cast sets: every character must carry its required traits; a gap fails --check. The sovereign-* generic,
# test and brand sets are workspaces (prototype choice; open question for the user).
NON_CAST_SETS = {"sovereign-females", "sovereign-males", "sovereign-test", "sovereign-territories"}
SPECIFIC_NAME_TOKENS = {"signature", "own", "personal"}


def jload(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def piece_tags(ref):
    try:
        return items.item_tags(ref)
    except (OSError, ValueError):
        return set()


def female_coded(slot, value):
    """A default value that describes a female figure or female dress: bust, jewellery, bare feet and heels."""
    if not isinstance(value, str) or not value.startswith("data/"):
        return False
    tags = piece_tags(value)
    if slot == "bust" or slot == "jewelry":
        return True
    if slot in ("legs_feet", "footwear") and FEMALE_FOOTWEAR.search(value):
        return True
    return "female" in tags and "unisex" not in tags and "male" not in tags


# ---------- item 1: sex-split defaults ----------

def split_sex_defaults(out, log):
    """Base wardrobe defaults were set by majority from Angel cards; female-coded slots move to a female section.

    The shared part keeps the slot as null so a female card keeps its component order."""
    for area in ("art", "animation"):
        human = out / area / "_base_sets/human"
        for phase in SPLIT_PHASES:
            top = human / phase
            if not top.is_dir():
                continue
            for path in sorted(top.rglob("_defaults.json")):
                obj = jload(path)
                comps = obj.get("components") or {}
                moved, male_filled = {}, {}
                for slot, value in list(comps.items()):
                    if not female_coded(slot, value):
                        continue
                    female = obj.setdefault("female", {}).setdefault("components", {})
                    if slot in female:
                        continue
                    female[slot] = value
                    comps[slot] = None
                    moved[slot] = value
                    if slot in ("legs_feet", "footwear") and phase in MALE_FOOTWEAR_PHASES:
                        male = obj.setdefault("male", {}).setdefault("components", {})
                        male.setdefault(slot, MALE_FOOTWEAR_DEFAULT)
                        male_filled[slot] = male[slot]
                if moved:
                    tm.write(path, obj)
                    log.append({"defaults": path.relative_to(out).as_posix(), "movedToFemale": moved,
                                "maleProposedDefault": male_filled})


# ---------- item 2: outfit audience ----------

def item_audience(ref):
    tags = piece_tags(ref)
    if "unisex" in tags:
        return list(SEXES)
    return [s for s in SEXES if s in tags] or list(SEXES)


def ungate_outfits(out, log):
    """4_Outfits carries no folder-wide sex gate. Item families take the item's tags (itemAudience);
    an explicit recipe takes the tags of the piece it wears (the last entry of a fallback list)."""
    root = out / "art/_base_sets/human/1_Alpha/4_Outfits"
    removed, tagged, untagged = [], [], []
    for path in sorted(root.rglob("*.json")):
        obj = jload(path)
        when = obj.get("when") or {}
        had = when.pop("sex", None)
        if not when:
            obj.pop("when", None)
        rel = path.relative_to(out).as_posix()
        if path.name == "_defaults.json":
            if path.parent == root:
                obj["itemAudience"] = True
            if had:
                removed.append({"defaults": rel, "sex": had})
            tm.write(path, obj)
            continue
        wearing = (obj.get("components") or {}).get("wearing")
        ref = wearing[-1] if isinstance(wearing, list) else wearing
        aud = item_audience(ref) if isinstance(ref, str) and ref.startswith("data/") else list(SEXES)
        if len(aud) == 1:
            obj["when"] = {**obj.get("when", {}), "sex": aud}
            tagged.append({"recipe": rel, "piece": ref, "sex": aud})
        elif had:
            untagged.append({"recipe": rel, "piece": ref, "before": had})
        tm.write(path, obj)
    log.update({"folderGatesRemoved": removed, "explicitRecipesKeptByPieceTag": tagged,
                "explicitRecipesNowBothSexes": untagged})


def alpha_outfit_counts(selection_dir):
    """Per sex: characters and 1_Alpha/4_Outfits workflows, read from a selections folder."""
    counts = collections.defaultdict(lambda: {"characters": 0, "alpha": 0, "outfits": 0})
    for path in sorted(pathlib.Path(selection_dir).rglob("*.json")):
        data = jload(path)
        h = data["character"]
        sex = str((h.get("traits") or {}).get("sex") or "").lower()
        if sex not in SEXES or h.get("proposalOnly") or (h.get("traits") or {}).get("bodyType") != "humanoid":
            continue
        row = counts[sex]
        row["characters"] += 1
        outs = [s["output"] for s in data["selected"]]
        row["alpha"] += sum(o.startswith("art/1_Alpha/") for o in outs)
        row["outfits"] += sum(o.startswith("art/1_Alpha/4_Outfits/") for o in outs)
    return dict(counts)


# ---------- item 4: videos follow their scene ----------

def owner_scene_index(out, owner_key, slug):
    """Owner-local art files by produced id stem ("drakness-scene-signature")."""
    base = out / "art/_sets" / owner_key
    found = {}
    if base.is_dir():
        for path in base.glob("[0-7]_*/**/*.json"):
            if not path.name.startswith("_"):
                stem = path.stem if path.stem.startswith(slug + "-") else f"{slug}-{path.stem}"
                found[stem] = path
    return found


def video_scene_targets(pm, owner_key, path, root):
    """A video without its own sharing declaration goes wherever the owner's scene it names goes."""
    obj = jload(path)
    ref = (obj.get("source") or {}).get("artCard")
    if not isinstance(ref, str):
        return [], None
    slug = owner_key.rsplit("/", 1)[-1]
    scene = owner_scene_index(root, owner_key, slug).get(ref.replace("{hero}", slug))
    if scene is None:
        return [], None
    targets, where = pm.declared_sharing(owner_key, "art", scene, root)
    return targets, (f"follows scene {pm.posix(scene.relative_to(root))}" if targets else None)


def classify_videos(manifest, chars):
    """A video goes where its scene goes (own, set, base or borrowed); elsewhere it is not applicable (info).

    A borrowed video points at the recipient's borrowed scene (-as-<owner>). A scene produced for nobody is an error."""
    produced = set()
    for key, outs in manifest.items():
        slug = key.rsplit("/", 1)[-1]
        produced |= {re.sub(rf"^{re.escape(slug)}-", "", v["id"]) for k, v in outs.items() if k.startswith("art/")}
    not_applicable = collections.defaultdict(list)
    for key, outs in manifest.items():
        slug = key.rsplit("/", 1)[-1]
        own = {v["id"] for k, v in outs.items() if k.startswith("art/")}
        for k in [k for k in outs if k.startswith("animation/")]:
            v = outs[k]
            source = v["card"].get("source") or {}
            ref = source.get("artCard")
            if not ref:
                v["selfContained"] = True
                continue
            owner = v.get("sharedFrom")
            if owner:
                borrowed = f"{ref}-as-{owner.rsplit('/', 1)[-1]}"
                if borrowed in own:
                    source["artCard"] = borrowed
                    v["followsScene"] = "borrowed"
                    continue
            if ref in own:
                continue
            if re.sub(rf"^{re.escape(slug)}-", "", ref) in produced:
                not_applicable[key].append({"output": k, "artCard": ref, "origin": v["origin"]})
                del outs[k]
            else:
                v["errors"].append({"error": "referenced scene exists nowhere", "artCard": ref})
    return not_applicable


def scene_local_base_videos(manifest, not_applicable):
    """Base videos whose scene only exists where a character happens to own a same-named local scene."""
    owners = collections.defaultdict(set)
    for key, outs in manifest.items():
        for k, v in outs.items():
            if k.startswith("animation/"):
                ref = (v["card"].get("source") or {}).get("artCard")
                scene = next((s for s in outs.values() if s["id"] == ref), None)
                if scene is not None:
                    owners[k].add((key, f"video {v['origin']} / scene {scene['origin']}"))
    rows = {}
    for key, nas in not_applicable.items():
        for na in nas:
            if na["origin"] != "base":
                continue
            row = rows.setdefault(na["output"], {"video": na["output"], "notApplicable": 0, "reaches": []})
            row["notApplicable"] += 1
    for out_key, row in rows.items():
        row["reaches"] = len(owners.get(out_key, ()))
        row["byOrigin"] = dict(collections.Counter(o for _, o in owners.get(out_key, ())))
    return sorted(rows.values(), key=lambda r: r["video"])


# ---------- item 6: trait vocabulary ----------

def trait_vocabulary(chars):
    vocab = collections.defaultdict(set)
    for path in sorted((ROOT / "data/cards").rglob("*.json")):
        if "_archive" in path.parts:
            continue
        try:
            data = jload(path)
        except ValueError:
            continue
        if isinstance(data, dict):
            for axis in ("race", "class", "sex", "element"):
                if isinstance(data.get(axis), str) and data[axis]:
                    vocab[axis].add(data[axis])
    for h in chars.values():
        for axis, val in (h.get("traits") or {}).items():
            if isinstance(val, str) and val:
                vocab[axis].add(val)
    vocab["class"] |= {c for c in tm.PROPOSED_CLASSES.values() if c}
    vocab["bodyType"] |= {"humanoid", "dragon", "brand", "creature"}
    vocab["sex"] |= set(SEXES)
    return {axis: sorted(vals, key=str.casefold) for axis, vals in sorted(vocab.items())}


def when_rules(out):
    """Every `when` in the candidate tree: workflows, folder defaults, set files and pose catalogue entries."""
    for area in ("art", "animation"):
        for path in sorted((out / area).rglob("*.json")):
            obj = jload(path)
            if not isinstance(obj, dict):
                continue
            rel = path.relative_to(out).as_posix()
            if isinstance(obj.get("when"), dict):
                yield rel, obj["when"]
            for sex in SEXES:
                if isinstance(obj.get(sex), dict) and isinstance(obj[sex].get("when"), dict):
                    yield f"{rel}#{sex}", obj[sex]["when"]
            if path.name == "poses.json":
                for name, entry in obj.items():
                    if isinstance(entry, dict) and isinstance(entry.get("when"), dict):
                        yield f"{rel}#{name}", entry["when"]


def vocabulary_errors(out, vocab, extra=()):
    known = {axis: {v.casefold() for v in vals} for axis, vals in vocab.items()}
    errors = []
    for where, rule in list(when_rules(out)) + list(extra):
        for axis, vals in rule.items():
            for val in vals if isinstance(vals, list) else [vals]:
                if axis not in known:
                    errors.append({"where": where, "trait": axis, "value": val, "error": "unknown trait"})
                elif str(val).casefold() not in known[axis]:
                    errors.append({"where": where, "trait": axis, "value": val,
                                   "error": "value outside the known trait vocabulary"})
    return errors


# ---------- item 8: required traits ----------

def declare_required_traits(out, log):
    for area in ("art", "animation"):
        path = out / area / "_base_sets/human/_defaults.json"
        if path.exists():
            obj = jload(path)
            obj["requiredTraits"] = HUMAN_REQUIRED
            tm.write(path, obj)
            log.append({"base": path.relative_to(out).as_posix(), "requiredTraits": HUMAN_REQUIRED})
    for group, req in SET_REQUIRED.items():
        path = out / "art/_sets" / group / f"{group}.json"
        obj = jload(path)
        obj["requiredTraits"] = req
        tm.write(path, obj)
        log.append({"set": path.relative_to(out).as_posix(), "requiredTraits": req})


def required_traits(out, h):
    """Required traits for one character: its base root's requiredTraits plus its set's."""
    key = h["directory"]
    group = key.split("/")[0]
    body = (h.get("traits") or {}).get("bodyType")
    base = "human" if body == "humanoid" else body
    req = []
    base_defaults = out / "art/_base_sets" / str(base) / "_defaults.json"
    if base and base_defaults.exists():
        req += jload(base_defaults).get("requiredTraits", [])
    set_file = out / "art/_sets" / group / f"{group}.json"
    if set_file.exists():
        req += [r for r in jload(set_file).get("requiredTraits", []) if r not in req]
    return req


def trait_gaps(out, chars, built):
    """Only a missing required trait warns (a cast-set gap fails --check); other absent traits are quiet."""
    warnings, quiet = [], {}
    for key, h in sorted(chars.items()):
        if h.get("proposalOnly") or h.get("subject"):
            continue
        req = required_traits(out, h)
        missing = [t for t in req if not (h.get("traits") or {}).get(t)]
        skipped = built["skipped"].get(key, {})
        unresolved = {k.split(":", 1)[1]: n for k, n in skipped.items() if k.startswith("unresolved:")}
        if missing:
            warnings.append({"character": key, "missing": missing, "required": req,
                             "castSet": key.split("/")[0] not in NON_CAST_SETS,
                             "familiesSkipped": {t: unresolved.get(t, 0) for t in missing}})
        na = {t: n for t, n in unresolved.items() if t not in missing}
        if na:
            quiet[key] = na
    return warnings, quiet


# ---------- item 9: honest names ----------

def honest_name_issues(manifest):
    """A fallback output must not carry a name that only fits the character's own piece."""
    issues, review = [], collections.Counter()
    for key, outs in manifest.items():
        for k, v in outs.items():
            for slot in v.get("missingPiece", []):
                stem = pathlib.PurePosixPath(k).stem
                tokens = set(stem.split("-"))
                piece = (v["card"].get("components") or {}).get(slot, "")
                piece_tokens = set(pathlib.PurePosixPath(str(piece)).stem.split("-"))
                bad = (tokens & SPECIFIC_NAME_TOKENS) - piece_tokens
                if bad:
                    issues.append({"character": key, "output": k, "slot": slot, "fallback": piece,
                                   "misleadingTokens": sorted(bad)})
                else:
                    review[f"{pathlib.PurePosixPath(k).parent.as_posix()} -> {piece}"] += 1
    return issues, dict(sorted(review.items()))


# ---------- item 10: diagnostics grouped by cause ----------

class Diagnostics:
    def __init__(self):
        self.rows = collections.defaultdict(lambda: {"count": 0, "characters": set(), "samples": []})

    def add(self, severity, cause, character=None, sample=None, n=1):
        row = self.rows[(severity, cause)]
        row["count"] += n
        if character:
            row["characters"].add(character)
        if sample is not None and len(row["samples"]) < 8:
            row["samples"].append(sample)

    def counts(self, severity):
        return sum(r["count"] for (s, _), r in self.rows.items() if s == severity)

    def report(self):
        causes = [{"severity": s, "cause": c, "count": r["count"], "characters": len(r["characters"]),
                   "samples": r["samples"]} for (s, c), r in sorted(self.rows.items(),
                                                                     key=lambda x: ("EWI".index(x[0][0][0]), x[0][1]))]
        by = collections.defaultdict(dict)
        for row in causes:
            by[row["severity"]][row["cause"]] = row["count"]
        return {"bySeverity": dict(by), "causes": causes}


def output_diagnostics(diag, built, chars):
    """Fold per-output warnings, errors and fallbacks into causes; one 'uses the shared X' line per character."""
    per_character = {}
    for key, outs in built["manifest"].items():
        mine = collections.Counter()
        shared_uses = {}
        for k, v in outs.items():
            for w in v["warnings"]:
                for issue in w["issues"]:
                    cause = f"piece made for another {issue['trait']} ({issue['status']}), slot {w['slot']}"
                    diag.add("WARNING", cause, key, {"character": key, "output": k, "path": w["path"]})
                    mine["WARNING " + cause] += 1
            for e in v["errors"]:
                cause = e["error"]
                diag.add("ERROR", cause, key, {"character": key, "output": k, **{a: b for a, b in e.items()
                                                                                    if a != "error"}})
                mine["ERROR " + cause] += 1
            for slot in v.get("missingPiece", []):
                piece = (v["card"].get("components") or {}).get(slot)
                shared_uses.setdefault((slot, piece), 0)
                shared_uses[(slot, piece)] += 1
            if v.get("missingFill"):
                diag.add("WARNING", "shared item needs per-character values (fill)", key,
                         {"character": key, "output": k, "fill": v["missingFill"]})
                mine["WARNING fill"] += 1
            if v.get("localCompatibilityWarning"):
                diag.add("INFO", "local file kept although its when does not fit", key, {"character": key, "output": k})
            if v.get("catalogMisfit"):
                diag.add("WARNING", "pose without when misfits this character", key, {"character": key, "output": k})
        for (slot, piece), n in sorted(shared_uses.items(), key=str):
            exists = isinstance(piece, str) and "{" not in piece and (ROOT / piece).is_file()
            if exists:
                diag.add("INFO", "uses the shared piece (no own file)", key,
                         {"character": key, "slot": slot, "uses": piece, "outputs": n})
                mine["INFO uses the shared " + str(piece)] += 1
            else:
                diag.add("ERROR", "fallback names a shared piece that does not exist", key,
                         {"character": key, "slot": slot, "fallback": piece, "outputs": n})
                mine["ERROR missing shared fallback"] += 1
        per_character[key] = dict(mine)
    for key, nas in built.get("notApplicable", {}).items():
        diag.add("INFO", "video not applicable: its scene is not this character's", key, n=len(nas))
    for key, msgs in built["info"].items():
        for msg in msgs:
            if msg.get("warning"):
                continue  # v3b table-lookup warnings arrive grouped through `extra`
            diag.add("INFO" if msg.get("info") else "ERROR", msg.get("info") or msg.get("error"), key, msg)
    for e in built["shareErrors"]:
        diag.add("ERROR", f"share: {e['error']}", None, e)
    return per_character


def check_gate(report):
    """--check fails on any ERROR and on a missing required trait in a cast set."""
    problems = [f"{c['count']} x {c['cause']}" for c in report["causes"] if c["severity"] == "ERROR"]
    problems += [f"cast-set character missing required trait: {w['character']} {w['missing']}"
                 for w in report.get("requiredTraitGaps", []) if w["castSet"]]
    return problems


def parity_cause(c, orig, got, renames, log):
    """Why a retained prompt is no longer byte-identical (every difference needs a stated cause; all that apply)."""
    card = got["card"]
    before, after = orig.get("components") or {}, card.get("components") or {}
    slots = {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}
    fields = {k for k in orig.keys() | card.keys() if orig.get(k) != card.get(k)}
    causes = []
    if c["hrel"] in renames:
        causes.append("generic hero rename (female -> evette, male -> kris)")
    if any("/hero-frame/" in str(v) for v in after.values()):
        causes.append("celestial shared frame")
    if got.get("setDefaultFilled"):
        causes.append("Angel set default filled an undeclared slot")
    sex_slots = slots & {"bust", "jewelry", "legs_feet", "footwear"}
    if sex_slots:
        male = any(after.get(s) == MALE_FOOTWEAR_DEFAULT for s in sex_slots)
        causes.append("sex-split defaults: " + ("male gets the proposed male footwear instead of a female-coded default"
                                                if male else "a female-coded default no longer reaches this character"))
    if not slots and fields and fields <= {"kind", "notes", "template"}:
        causes.append("template generalisation carried over from v2 (kind/notes/template; same cards differ in v2)")
    import v3e
    approved = v3e.approved_cause(c, orig, card)
    if approved:
        causes.append(approved)
    return " + ".join(causes) or "unexplained"


def diagnose(out, chars, built, retired, extra=()):
    """All v3a diagnostics grouped by cause, plus the reports they come from (v3b: `extra` rows by cause)."""
    import v3_heroes as v3h
    diag = Diagnostics()
    per_char = output_diagnostics(diag, built, chars)
    for severity, cause, key, detail in extra:
        diag.add(severity, cause, key, detail)
    vocab = trait_vocabulary(chars)
    vocab_errors = vocabulary_errors(out, vocab)
    for e in vocab_errors:
        diag.add("ERROR", "when value outside the known trait vocabulary", None, e)
    gaps, quiet = trait_gaps(out, chars, built)
    for w in gaps:
        diag.add("WARNING", "missing required trait", w["character"], w)
    for key, na in quiet.items():
        diag.add("INFO", "trait absent but not required: families not applicable (quiet)", key,
                 {"character": key, **na})
    slug_errors, slug_warnings, nizaras = v3h.slug_checks(chars)
    for e in slug_errors:
        diag.add("ERROR", e["error"], None, e)
    for w in slug_warnings:
        diag.add("WARNING", w["warning"], None, w)
    orphans = v3h.orphan_scan(out, built, chars, retired)
    for u in orphans["unreferencedPieces"]:
        diag.add("WARNING", "orphan hero piece: no recipe, fallback, template or identity references it", None, u)
    for u in orphans["characterFolderOrphans"]:
        diag.add("WARNING", "orphan file in a character folder", None, u)
    honest, review = honest_name_issues(built["manifest"])
    for i in honest:
        diag.add("ERROR", "output name hides a generic fallback", i["character"], i)
    report = diag.report()
    report.update({"requiredTraitGaps": gaps, "notApplicableTraits": quiet, "vocabulary": vocab,
                   "vocabularyErrors": vocab_errors,
                   "slugs": {"errors": slug_errors, "warnings": slug_warnings, "nizaras": nizaras},
                   "orphans": orphans, "honestNames": {"issues": honest, "fallbackNamesForReview": review},
                   "perCharacter": per_char})
    report["checkProblems"] = check_gate(report)
    return report
