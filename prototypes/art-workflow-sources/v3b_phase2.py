"""v3b Phase 2 candidate report (read-only; nothing here changes the tree).

Lists what absorbing exact repetition could not settle without judgment: repeated slot values across a set or
an element that would need a new set default (new mechanism or owning-layer choice), entries absorption had to
keep, {HERO_DIR} pieces that together form a look, defaults that look wrong for their context, female-looking
items left untagged, and unused custom policies.
"""
import collections
import json
import pathlib
import re

import traits_model as tm
import v3_heroes as v3h

ROOT = tm.ROOT
LOOK_PATTERNS = ("scene-battle-headwear", "scene-battle-jewelry", "scene-battle-legs-feet", "scene-robe-",
                 "scene-lineup-jewelry", "battle-gear", "armor-default-wearing", "scene-signature-holo-back")
ARMOUR = re.compile(r"/armor/|armou?r\b|-armor|plate")
HEELS = re.compile(r"heels|stiletto|pumps|anklets")


def jload(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def repeated_slot_values(out, chars):
    """Slot values identical in the same-named local file of every member (set) or every same-element member."""
    groups = collections.defaultdict(lambda: collections.defaultdict(dict))  # (set, rid) -> key -> comps
    for key, h in chars.items():
        if h.get("proposalOnly") or not h.get("identity"):
            continue
        base = out / "art/_sets" / key
        slug = key.rsplit("/", 1)[1]
        for p in base.glob("[0-7]_*/**/*.json"):
            if p.name.startswith("_"):
                continue
            rel = p.relative_to(base).as_posix()
            rid = rel.rsplit("/", 1)[0] + "/" + re.sub(rf"^{re.escape(slug)}-", "", p.stem)
            comps = jload(p).get("components") or {}
            groups[(key.split("/")[0], rid)][key] = {s: json.dumps(v).replace(slug, "{hero}") for s, v in comps.items()}
    members = collections.Counter(k.split("/")[0] for k, h in chars.items() if h.get("identity") and not h.get("proposalOnly"))
    by_set, by_element, rows = collections.Counter(), collections.Counter(), []
    for (group, rid), per in groups.items():
        if len(per) < 2:
            continue
        slots = set.intersection(*(set(c) for c in per.values()))
        for s in sorted(slots):
            vals = {c[s] for c in per.values()}
            if len(vals) == 1:
                kind = "every member" if len(per) == members[group] else f"{len(per)} of {members[group]} members"
                by_set[group] += len(per)
                rows.append({"set": group, "output": rid, "slot": s, "value": json.loads(next(iter(vals))),
                             "files": len(per), "scope": kind, "candidate": "set default"})
            else:
                elem = collections.defaultdict(set)
                for k, c in per.items():
                    elem[str(chars[k]["traits"].get("element"))].add(c[s])
                same = {e: v for e, v in elem.items() if len(v) == 1 and
                        sum(str(chars[k]["traits"].get("element")) == e for k in per) > 1}
                if same and len(same) == len(elem):
                    by_element[group] += len(per)
                    rows.append({"set": group, "output": rid, "slot": s, "files": len(per),
                                 "candidate": "element-keyed set default", "elements": len(same)})
    return {"entries": len(rows), "filesBySet": dict(by_set), "elementKeyedFilesBySet": dict(by_element),
            "byFolder": dict(collections.Counter(r["output"].rsplit("/", 1)[0] for r in rows)),
            "samples": rows[:40],
            "why": "needs a set default in a folder the set does not yet own, or an element-keyed default (new "
                   "mechanism); exact values only"}


def angel_back_outside_scope(out):
    spec = v3h.set_defaults_of(str(out), "angel-primes")
    folders = {s: v["folders"] for s, v in spec.items()}
    hits = collections.Counter()
    for p in (out / "art/_sets/angel-primes").glob("*/*/[0-7]_*/**/*.json"):
        comps = jload(p).get("components") or {}
        rel = p.relative_to(out / "art/_sets/angel-primes").as_posix().split("/", 2)[2]
        for slot, s in spec.items():
            if comps.get(slot) == s["piece"] and not any(rel.startswith(f + "/") for f in folders[slot]):
                hits[f"{slot}:{rel.rsplit('/', 1)[0]}"] += 1
    return {"entries": sum(hits.values()), "byFolder": dict(hits),
            "why": "owning-layer choice: widen the set default's folders or keep per character"}


def hero_dir_looks():
    rows = collections.Counter()
    files = collections.defaultdict(list)
    for p in (ROOT / "data/art/heroes").rglob("*.json"):
        for pat in LOOK_PATTERNS:
            if pat in p.stem:
                rows[pat] += 1
                files[pat].append(v3h.rel_root(p))
                break
    return {"byPattern": dict(rows), "samples": {k: v[:3] for k, v in files.items()},
            "why": "per-character pieces used together as one look; a look/kit mechanism is a Phase 2 decision"}


def context_defaults(manifest, chars):
    heels_with_armour, male_heels = collections.Counter(), collections.Counter()
    for key, outs in manifest.items():
        sex = str(chars[key]["traits"].get("sex") or "").lower()
        for rid, v in outs.items():
            comps = v["card"].get("components") or {}
            wearing, feet = str(comps.get("wearing", "")), str(comps.get("legs_feet", ""))
            if ARMOUR.search(wearing) and HEELS.search(feet):
                heels_with_armour[rid.split("/")[1] + "/" + rid.split("/")[2]] += 1
            if sex == "male" and re.search(r"heels|stiletto|pumps", feet):
                male_heels[rid.rsplit("/", 1)[0]] += 1
    return {"heelsOrAnkletsWithArmour": {"selections": sum(heels_with_armour.values()),
                                         "byFolder": dict(heels_with_armour.most_common(15))},
            "maleSelectionsWithHeels": {"selections": sum(male_heels.values()),
                                        "byFolder": dict(male_heels.most_common(15))}}


def sister_domain_backgrounds(out, chars):
    rows = []
    for key in sorted(k for k in chars if k.startswith("drakn-sisters/")):
        hp = out / "art/_sets" / key / "_hero.json"
        picks = jload(hp).get("scenePicks", {}) if hp.exists() else {}
        bg = (picks.get("domain", {}).get("components") or {}).get("background")
        dawn = next((p for p in (out / "art/_sets" / key).rglob("*the-dawn*.json")), None)
        dawn_bg = (jload(dawn).get("components") or {}).get("background") if dawn else None
        rows.append({"character": key, "domainBackground": bg, "theDawnBackground": dawn_bg,
                     "derivable": bool(bg) and bg == dawn_bg})
    return {"sisters": len(rows), "derivableFromTheDawn": sum(r["derivable"] for r in rows), "rows": rows}


def report(out, chars, manifest, log, retire):
    female = log.get("femaleTags", {})
    absorb = log.get("absorption", {})
    return {
        "repeatedSlotValues": repeated_slot_values(out, chars),
        "absorptionKept": {"files": len(absorb.get("reverted", [])),
                           "byFolder": dict(collections.Counter("/".join(f.split("/")[-3:-1])
                                                                for f in absorb.get("reverted", []))),
                           "why": "the parent recipe carries a different value (the entry overrides, not repeats)"},
        "angelDefaultsOutsideScope": angel_back_outside_scope(out),
        "heroDirLooks": hero_dir_looks(),
        "defaultsWrongForContext": context_defaults(manifest, chars),
        "outfitItemsLeftUntagged": [r["item"] for r in female.get("items", []) if r["decision"].startswith("left")],
        "unusedCustomPolicies": retire["customPolicies"]["unusedCount"],
        "sisterDomainBackground": sister_domain_backgrounds(out, chars),
        "sceneSectionsKeptAsFiles": log.get("tableScenes", {}).get("otherSections"),
    }
