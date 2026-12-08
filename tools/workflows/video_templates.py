"""Check the two MiniMax H3 image-to-video templates: every top-level link must be consistent.

    python tools/workflows/video_templates.py            # check workflows/_templates/ST6_MiniMax_Reel.json and ST6_MiniMax_Match.json

ST6_MiniMax_Reel   9:16 for Facebook reels: ResolutionSelector (9:16, 0.7 MP, multiple of 32 = 640x1152) sets the canvas, and the still is cover-cropped to it, so nothing is stretched.
ST6_MiniMax_Match  the video keeps the still's shape: the still is scaled to 0.95 MP in steps of 32 (944x1104 -> 928x1088) and that size is the canvas.

MiniMaxH3ImageToVideo stretches its first frame to the canvas, which is why both templates resize the still themselves. The templates are the masters;
they were built once from the earlier project template, which git history keeps.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "workflows" / "_templates"
NAMES = {"reel": "ST6_MiniMax_Reel.json", "match": "ST6_MiniMax_Match.json"}


def read(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def node(wf, kind):
    return next(n for n in wf["nodes"] if n["type"] == kind)


def outer(wf):
    """The subgraph instance: the one top-level node whose type is a subgraph id."""
    ids = {sg["id"] for sg in wf["definitions"]["subgraphs"]}
    return next(n for n in wf["nodes"] if n["type"] in ids)


def slot(n, name):
    return next(i for i, s in enumerate(n["inputs"]) if s["name"] == name)


def check_links(wf):
    """Problems with a workflow's top-level links: both ends must agree, slot types must match, the id counters must cover every id. Empty list = consistent."""
    bad, nodes = [], {n["id"]: n for n in wf["nodes"]}
    seen = set()
    for lid, a, aslot, b, bslot, kind in wf["links"]:
        if lid in seen:
            bad.append(f"link {lid} listed twice")
        seen.add(lid)
        if a not in nodes or b not in nodes:
            bad.append(f"link {lid} joins a missing node")
            continue
        outs, ins = nodes[a].get("outputs", []), nodes[b].get("inputs", [])
        if aslot >= len(outs) or lid not in (outs[aslot].get("links") or []):
            bad.append(f"link {lid} is not on node {a} output {aslot}")
        elif outs[aslot].get("type") != kind:
            bad.append(f"link {lid} is {kind} but node {a} output {aslot} is {outs[aslot].get('type')}")
        if bslot >= len(ins) or ins[bslot].get("link") != lid:
            bad.append(f"link {lid} is not on node {b} input {bslot}")
        elif ins[bslot].get("type") != kind:
            bad.append(f"link {lid} is {kind} but node {b} input {bslot} is {ins[bslot].get('type')}")
    for n in wf["nodes"]:
        for o in n.get("outputs", []):
            bad += [f"node {n['id']} output lists link {l} that does not exist" for l in o.get("links") or [] if l not in seen]
        for i in n.get("inputs", []):
            if i.get("link") is not None and i["link"] not in seen:
                bad.append(f"node {n['id']} input {i['name']} points at link {i['link']} that does not exist")
    if wf["nodes"] and max(nodes) > wf["last_node_id"]:
        bad.append("last_node_id is behind the highest node id")
    if seen and max(seen) > wf["last_link_id"]:
        bad.append("last_link_id is behind the highest link id")
    return bad


def main():
    bad = 0
    for name in NAMES.values():
        problems = check_links(read(OUT / name))
        print(f"{name}: " + ("; ".join(problems) if problems else "links consistent"))
        bad += bool(problems)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
