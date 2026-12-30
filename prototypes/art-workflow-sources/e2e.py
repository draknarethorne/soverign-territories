"""Read-only end-to-end layout prototype for phases 4-7.

Role = phase path below the hero with the hero slug replaced, across ALL groups. A role used by 2+ heroes gets a base
recipe = its most common hero-normalized content. Each hero card is then:
  same      - equals the base (no hero file needed if the base applies to her)
  extends   - base + a few changed fields/slots (small hero file listing only the changes)
  own       - role used by this hero only (stays a hero file, signature/unique)
Also: heroes who would GAIN a card if the base applied to every hero of the same sex, and kit accuracy.
"""
import collections, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import later

ROOT = later.ROOT

def load_cards():
    cards = []
    for root in (later.ART, later.ANIM):
        for hdir in sorted(set(later.heroes(root))):
            slug = hdir.name
            for p in hdir.rglob("*.json"):
                rel = p.relative_to(hdir).as_posix()
                if rel.split("/")[0] not in later.PHASES:
                    continue
                d = json.loads(p.read_text(encoding="utf-8"))
                heroart = d.get("heroArt", "")
                hero_dir = heroart.rsplit("/", 1)[0] + "/" + slug if heroart else "\0"
                body = {k: v for k, v in d.items() if k not in ("artId", "animId", "heroArt", "notes", "source")}
                flat = {}
                for k, v in body.items():
                    if isinstance(v, dict):
                        for k2, v2 in v.items():
                            flat[f"{k}.{k2}"] = later.norm(v2, slug, hero_dir)
                    else:
                        flat[k] = later.norm(v, slug, hero_dir)
                cards.append({"group": hdir.relative_to(root).parts[0], "slug": slug, "phase": rel.split("/")[0],
                              "role": re.sub(rf"\b{re.escape(slug)}\b", "{hero}", rel), "flat": flat, "path": p})
    return cards

def main():
    cards = load_cards()
    roles = collections.defaultdict(list)
    for c in cards:
        roles[(c["phase"], c["role"])].append(c)
    print(f"{'phase':11} {'cards':>6} {'base':>5} {'same':>6} {'extends':>8} {'avg chg':>8} {'own':>5} {'files after':>11}")
    examples = collections.defaultdict(collections.Counter)
    for phase in later.PHASES:
        nb = same = ext = own = chg = 0
        n = 0
        for (ph, role), cs in roles.items():
            if ph != phase:
                continue
            n += len(cs)
            if len(cs) == 1:
                own += 1
                continue
            nb += 1
            keys = set().union(*(c["flat"] for c in cs))
            base = {}
            for k in keys:
                vals = collections.Counter(c["flat"].get(k, "<absent>") for c in cs)
                base[k] = vals.most_common(1)[0][0]
            for c in cs:
                diff = [k for k in keys if c["flat"].get(k, "<absent>") != base[k]]
                if diff:
                    ext += 1; chg += len(diff)
                    for k in diff: examples[phase][k] += 1
                else:
                    same += 1
        print(f"{phase:11} {n:6} {nb:5} {same:6} {ext:8} {chg/max(ext,1):8.1f} {own:5} {nb+ext+own:11}")
    print("\nMost-changed fields in 'extends' cards:")
    for phase, cnt in examples.items():
        print(" ", phase, ", ".join(f"{k} {v}" for k, v in cnt.most_common(8)))

    # kit accuracy: kit wardrobe lists vs actual 4_Wardrobe wearing pieces
    print("\nKit accuracy (kit clothing/armor/underlayers vs actual 4_Wardrobe 'wearing'):")
    wear = collections.defaultdict(set)
    for c in cards:
        if c["phase"] == "4_Wardrobe":
            w = json.loads(c["path"].read_text(encoding="utf-8")).get("components", {}).get("wearing")
            if isinstance(w, str):
                wear[c["slug"]].add(w.removeprefix("data/art/").removesuffix(".json"))
    tot = collections.Counter()
    for kp in sorted((ROOT / "data/art/_kits").rglob("*.json")):
        k = json.loads(kp.read_text(encoding="utf-8"))
        slug = k.get("slug") or kp.stem
        if slug not in wear:
            tot["kits without cards"] += 1; continue
        listed = set(k.get("clothing", []) + k.get("armor", []) + k.get("underlayers", []))
        tot["kits"] += 1
        tot["listed"] += len(listed)
        tot["listed and carded"] += len(listed & wear[slug])
        tot["listed, no card"] += len(listed - wear[slug])
        tot["carded, not listed"] += len(wear[slug] - listed)
    print(" ", dict(tot))

    # video derivability: per scene family default for look/camera/audio/world/template
    print("\nVideo fields matching their family's most common value:")
    vids = [c for c in cards if c["phase"] == "7_Video"]
    fam = collections.defaultdict(list)
    for c in vids:
        fam["/".join(c["role"].split("/")[1:-1])].append(c)
    match = collections.Counter(); total = collections.Counter()
    for cs in fam.values():
        for k in ("look", "camera", "audio", "world", "template", "kind", "actions"):
            top = collections.Counter(c["flat"].get(k) for c in cs).most_common(1)[0][0]
            for c in cs:
                total[k] += 1; match[k] += c["flat"].get(k) == top
    print(" ", ", ".join(f"{k} {match[k]}/{total[k]}" for k in total))

main()
