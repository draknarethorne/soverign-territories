"""Read-only survey of phases 4_Wardrobe, 5_Scenes, 6_Finish (data/art/_sets) and 7_Video (data/animation/_sets).

For each card: its role (path below the hero with the hero slug replaced), and its content normalized for the hero
(artId/animId/heroArt dropped, the hero slug and her own folder replaced). Roles shared by many heroes with one
normalized content are base candidates; the rest is hero data. Also classifies every component value.
"""
import collections
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
ART = ROOT / "data/art/_sets"
ANIM = ROOT / "data/animation/_sets"
PHASES = ("4_Wardrobe", "5_Scenes", "6_Finish", "7_Video")


def heroes(root):
    """(group, hero folder path) for every folder that holds a phase folder."""
    for phase_dir in root.rglob("*"):
        if phase_dir.is_dir() and phase_dir.name in PHASES:
            yield phase_dir.parent


def norm(value, slug, hero_dir):
    s = json.dumps(value, ensure_ascii=False)
    s = s.replace(hero_dir, "{HERO_DIR}")
    s = re.sub(rf"\b{re.escape(slug)}\b", "{hero}", s)
    s = re.sub(rf"\b{re.escape(slug.capitalize())}\b", "{Hero}", s)
    return s


def kind_of(v):
    if not isinstance(v, str):
        return "structured"
    if not v.startswith("data/"):
        return "inline text"
    if "/heroes/" in v:
        return "hero-own piece"
    if "/themes/" in v:
        return "theme piece"
    return "library piece"


def main():
    cards = []
    for root in (ART, ANIM):
        for hdir in sorted(set(heroes(root))):
            slug = hdir.name
            for p in hdir.rglob("*.json"):
                rel = p.relative_to(hdir).as_posix()
                if rel.split("/")[0] not in PHASES:
                    continue
                d = json.loads(p.read_text(encoding="utf-8"))
                group = hdir.relative_to(root).parts[0]
                heroart = d.get("heroArt", "")
                hero_dir = heroart.rsplit("/", 1)[0] + "/" + slug if heroart else "\0"
                body = {k: v for k, v in d.items() if k not in ("artId", "animId", "heroArt", "notes")}
                role = re.sub(rf"\b{re.escape(slug)}\b", "{hero}", rel)
                cards.append({"group": group, "slug": slug, "phase": rel.split("/")[0], "role": role,
                              "family": "/".join(rel.split("/")[1:-1]) or "-", "d": d,
                              "norm": norm(body, slug, hero_dir)})
    print("cards:", len(cards))
    by_phase = collections.Counter((c["phase"], c["group"]) for c in cards)
    for k in sorted(by_phase):
        print(f"  {k[0]:11} {k[1]:22} {by_phase[k]}")

    print("\nRoles (same relative path across heroes) and how many distinct contents each has:")
    for phase in PHASES:
        roles = collections.defaultdict(list)
        for c in cards:
            if c["phase"] == phase:
                roles[(c["group"], c["role"])].append(c)
        shared = [r for r, cs in roles.items() if len(cs) > 1]
        one_content = [r for r in shared if len({c["norm"] for c in roles[r]}) == 1]
        files_in_shared = sum(len(roles[r]) for r in shared)
        files_one = sum(len(roles[r]) for r in one_content)
        uniq = sum(len(cs) for r, cs in roles.items() if len(cs) == 1)
        print(f"  {phase}: {sum(len(v) for v in roles.values())} cards, {len(roles)} roles; "
              f"{len(shared)} roles used by 2+ heroes ({files_in_shared} cards); "
              f"{len(one_content)} of them identical after hero normalization ({files_one} cards); "
              f"{uniq} cards are a single hero's own role")

    print("\nComponent value kinds by phase (art cards):")
    for phase in PHASES[:3]:
        cnt = collections.Counter()
        slots = collections.Counter()
        for c in cards:
            if c["phase"] == phase:
                for slot, v in (c["d"].get("components") or {}).items():
                    cnt[kind_of(v)] += 1
                    slots[(slot, kind_of(v))] += 1
        print(f"  {phase}: {dict(cnt)}")
        inline = collections.Counter({s: n for (s, k), n in slots.items() if k == "inline text"})
        print(f"     inline text by slot: {dict(inline.most_common(8))}")
        own = collections.Counter({s: n for (s, k), n in slots.items() if k == "hero-own piece"})
        print(f"     hero-own by slot: {dict(own.most_common(8))}")

    print("\nFamilies and templates by phase:")
    for phase in PHASES:
        fam = collections.Counter(c["family"].split("/")[0] for c in cards if c["phase"] == phase)
        tpl = collections.Counter(c["d"].get("template", "").rsplit("/", 1)[-1] for c in cards if c["phase"] == phase)
        stage = collections.Counter(c["d"].get("stage", c["d"].get("kind")) for c in cards if c["phase"] == phase)
        print(f"  {phase} families: {dict(fam.most_common(14))}")
        print(f"  {phase} templates: {dict(tpl.most_common(10))}")
        print(f"  {phase} stages: {dict(stage)}")

    print("\n7_Video fields and links:")
    vid = [c for c in cards if c["phase"] == "7_Video"]
    keys = collections.Counter(k for c in vid for k in c["d"])
    print("  keys:", dict(keys))
    src = collections.Counter(("artCard" if "artCard" in (c["d"].get("source") or {}) else "other") for c in vid)
    print("  source:", dict(src))
    acts = collections.Counter()
    for c in vid:
        for a in c["d"].get("actions", []):
            m = a.get("motion", "")
            acts[kind_of(m) if m else ("beat text" if a.get("beat") or a.get("text") else "other")] += 1
    print("  action kinds:", dict(acts))
    for k in ("look", "camera", "template", "audio", "world"):
        vals = collections.Counter(norm(c["d"].get(k), c["slug"], "\0") for c in vid)
        print(f"  {k}: {len(vals)} distinct; top share {vals.most_common(1)[0][1] if vals else 0}/{len(vid)}")


if __name__ == "__main__":
    main()
