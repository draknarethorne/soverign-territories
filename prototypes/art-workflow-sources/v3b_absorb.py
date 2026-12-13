"""v3b absorbing repetition (the last tree step; runs only after parity passes without it).

Scope (exactly identical values only): a character file that repeats the angel-primes set default it already
gets (wings in `back`, elemental drift in `effects`, both {HERO_DIR}-templated and declared once in
angel-primes.json setDefaults) drops that entry; a file left with nothing but its `extends` goes, its parent
reaching the character under the same output name. Every edit is proved by regenerating the character: each
output's id and card must stay identical, otherwise the file is restored and listed. Repetition outside the
declared set-default folders, or needing a new mechanism or an owning-layer choice, is a Phase 2 candidate.
"""
import collections
import json
import pathlib

import traits_model as tm
import v3_heroes as v3h

HARBOR_ESTIMATE = 545


def jload(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def snapshot(pm, chars, keys):
    sources = pm.source_catalogs()
    outs = {}
    for k in keys:
        o = pm.expand_character(chars[k], sources, None, chars)[0]
        outs[k] = {rid: (v["id"], json.dumps(v["card"], sort_keys=True), v["recipe"]) for rid, v in o.items()}
    return outs


def clear():
    tm.resolve_file.cache_clear()
    v3h.set_defaults_of.cache_clear()
    if hasattr(tm.read, "cache_clear"):
        tm.read.cache_clear()


def candidates(pm, key, defaults):
    out = pm.OUT
    for path in pm.local_files(out, "art", key):
        rid = path.relative_to(out / "art/_sets" / key).as_posix()
        obj = jload(path)
        comps = obj.get("components") or {}
        hits = [slot for slot, spec in defaults.items()
                if any(rid.startswith(f + "/") for f in spec["folders"]) and comps.get(slot) == spec["piece"]]
        if hits:
            yield path, rid, obj, hits


def absorb(pm, chars, log, group="angel-primes"):
    out = pm.OUT
    defaults = v3h.set_defaults_of(str(out), group)
    keys = sorted(k for k, h in chars.items() if k.startswith(group + "/") and h.get("identity")
                  and not h.get("proposalOnly"))
    before = snapshot(pm, chars, keys)
    edits = {}
    for key in keys:
        for path, rid, obj, hits in candidates(pm, key, defaults):
            text = path.read_text(encoding="utf-8")
            for slot in hits:
                obj["components"].pop(slot)
            if not obj["components"]:
                obj.pop("components")
            emptied = set(obj) <= {"extends"}
            if emptied:
                path.unlink()
            else:
                tm.write(path, obj)
            edits[path] = {"character": key, "file": v3h.rel_root(path), "slots": hits,
                           "action": "file removed (only extends left)" if emptied else "entry removed",
                           "text": text}
    reverted = []
    for _ in range(4):
        clear()
        after = snapshot(pm, chars, keys)
        bad = set()
        by_file = {e["file"]: p for p, e in edits.items()}
        for key in keys:
            b, a = before[key], after[key]
            for rid in set(b) | set(a):
                if (b.get(rid) or ())[:2] != (a.get(rid) or ())[:2]:
                    hit = {by_file[r[2]] for r in (b.get(rid), a.get(rid)) if r and r[2] in by_file}
                    bad |= hit or {p for p, e in edits.items() if e["character"] == key}
        bad -= {pathlib.Path(r["path"]) for r in reverted}
        if not bad:
            break
        for p in bad:
            p.write_text(edits[p]["text"], encoding="utf-8")
            reverted.append({"path": str(p), "file": edits[p]["file"], "reason": "regeneration changed an output"})
    else:
        raise ValueError("absorption did not reach identical regeneration")
    clear()
    kept = {p: e for p, e in edits.items() if str(p) not in {r["path"] for r in reverted}}
    rows = [{k: v for k, v in e.items() if k != "text"} for e in kept.values()]
    by_slot = collections.Counter(s for r in rows for s in r["slots"])
    by_folder = collections.Counter(f"{'/'.join(r['file'].split('/')[-3:-1])}" for r in rows)
    log.update({
        "scope": {slot: spec["folders"] for slot, spec in defaults.items()},
        "filesEdited": len(rows), "entriesAbsorbed": sum(len(r["slots"]) for r in rows),
        "filesRemoved": sum(r["action"].startswith("file removed") for r in rows),
        "bySlot": dict(by_slot), "byFolder": dict(by_folder), "reverted": [r["file"] for r in reverted],
        "regenerationProof": {"characters": len(keys), "outputsCompared": sum(len(v) for v in before.values()),
                              "identical": True},
        "harborEstimate": HARBOR_ESTIMATE, "absorbed": rows})
    return log
