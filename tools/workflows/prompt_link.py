"""The V3 prompt nodes in a graph: the Python twin of sovereign_territories_nodes/web/prompt_link.js, kept equal by the
shared fixture sovereign_territories_nodes/tests/prompt_link_cases.json (docs/design/st-comfyui-panels.md, "Engine
copies"). ST Prompt holds the text, ST Adaptations swaps and renders it, and the engine's prompt subgraph takes both as
linked inputs. The V3 generator refills a V3 template's nodes through link_prompt_nodes (Q-095bbee8af3a-13).
"""
from __future__ import annotations

TEXT = "STPrompt"
SWAP = "STAdaptations"
SHOW = "STResolvedPrompt"
PREFIX = "STFilenamePrefix"
# STAdaptations' widgets in order (prompt_nodes.py): adaptations, pose, then the advanced override, set and engine.
SWAP_WIDGETS = ("adaptations", "pose", "override", "set", "engine")
SWAP_DEFAULTS = (False, "Use current", "", "", "")
_SWAP_TYPES = ("BOOLEAN", "COMBO", "STRING", "STRING", "STRING")


def _top(wf: dict, node_type: str) -> dict | None:
    return next((n for n in wf.get("nodes") or [] if n.get("type") == node_type), None)


def prompt_nodes(wf: dict) -> dict:
    """{"text", "swap"}: the graph's ST Prompt and ST Adaptations (None where missing). A V3 graph has both."""
    return {"text": _top(wf, TEXT), "swap": _top(wf, SWAP)}


def prompt_texts(wf: dict) -> list[str] | None:
    """[positive, negative] as written in ST Prompt, or None for a graph without one."""
    v = (_top(wf, TEXT) or {}).get("widgets_values")
    if isinstance(v, list) and v and isinstance(v[0], str):
        return [v[0], v[1] if len(v) > 1 and isinstance(v[1], str) else ""]
    return None


def swap_values(wf: dict) -> list:
    """ST Adaptations' widget values padded to the node's widgets, or the defaults for a graph without one."""
    v = (_top(wf, SWAP) or {}).get("widgets_values")
    v = v if isinstance(v, list) else []
    return [v[i] if i < len(v) else d for i, d in enumerate(SWAP_DEFAULTS)]


def prompt_instance(wf: dict) -> dict | None:
    """The engine's prompt subgraph instance: the first top-level node whose type is one of the graph's subgraphs and
    whose first widget value is text (its prompt), or None. The target link_prompt_nodes puts the two nodes in front
    of; the generator calls link_prompt_nodes(wf, prompt_instance(wf), ...) on a loaded V3 template."""
    ids = {s.get("id") for s in (wf.get("definitions") or {}).get("subgraphs") or []}
    return next((n for n in wf.get("nodes") or [] if n.get("type") in ids and isinstance(n.get("widgets_values"), list)
                 and len(n["widgets_values"]) >= 2 and isinstance(n["widgets_values"][0], str)), None)


def _link_id(link) -> int:
    return link[0] if isinstance(link, list) else link["id"]


def _widget_input(name: str, kind: str) -> dict:
    return {"name": name, "type": kind, "widget": {"name": name}, "link": None}


def _text_node(node_id: int, pos: list, prompt: str, negative: str) -> dict:
    return {"id": node_id, "type": TEXT, "pos": pos, "size": [400, 260], "flags": {}, "order": 0, "mode": 0,
            "inputs": [_widget_input("prompt", "STRING"), _widget_input("negative", "STRING")],
            "outputs": [{"name": "prompt", "type": "STRING", "links": []},
                        {"name": "negative", "type": "STRING", "links": []}],
            "properties": {"Node name for S&R": TEXT}, "widgets_values": [prompt, negative]}


def _swap_node(node_id: int, pos: list, values) -> dict:
    return {"id": node_id, "type": SWAP, "pos": pos, "size": [400, 200], "flags": {}, "order": 0, "mode": 0,
            "inputs": [{"name": "prompt", "type": "STRING", "link": None},
                       *(_widget_input(w, t) for w, t in zip(SWAP_WIDGETS, _SWAP_TYPES)),
                       {"name": "negative", "type": "STRING", "link": None}],
            "outputs": [{"name": "prompt", "type": "STRING", "links": []},
                        {"name": "variant", "type": "STRING", "links": []},
                        {"name": "summary", "type": "STRING", "links": []},
                        {"name": "negative", "type": "STRING", "links": []}],
            "properties": {"Node name for S&R": SWAP}, "widgets_values": list(values)}


def _show_node(node_id: int, pos: list) -> dict:
    """ST Resolved Prompt: shows the prompt ST Adaptations gives the engine; its one widget is the display."""
    return {"id": node_id, "type": SHOW, "pos": pos, "size": [400, 300], "flags": {}, "order": 0, "mode": 0,
            "inputs": [{"name": "prompt", "type": "STRING", "link": None},
                       {"name": "negative", "type": "STRING", "link": None}, _widget_input("text", "STRING")],
            "outputs": [], "properties": {"Node name for S&R": SHOW}, "widgets_values": [""]}


def _with_negative(swapper: dict) -> None:
    """An ST Adaptations saved before the pose negatives (Q-3747a11e71cd-12) gains the optional negative input, after
    its widgets, and the fourth output, negative."""
    inputs = swapper.setdefault("inputs", [])
    if not any(i.get("name") == "negative" for i in inputs):
        inputs.append({"name": "negative", "type": "STRING", "link": None})
    outputs = swapper.setdefault("outputs", [])
    if len(outputs) < 4:
        outputs.append({"name": "negative", "type": "STRING", "links": []})


class _Ids:
    def __init__(self, wf: dict):
        self.node = max([wf.get("last_node_id") or 0, *(n["id"] for n in wf["nodes"])]) + 1
        self.link = max([wf.get("last_link_id") or 0, *(_link_id(l) for l in wf["links"])]) + 1


def _connect(wf: dict, ids: _Ids, origin: dict, slot: int, target: dict, input_name: str) -> bool:
    """Links origin's output slot to the target's named input, replacing any link the input had."""
    inputs = target.get("inputs") or []
    at = next((i for i, inp in enumerate(inputs) if inp.get("name") == input_name), -1)
    if at < 0:
        return False
    inp = inputs[at]
    old = inp.get("link")
    if old is not None:
        wf["links"] = [l for l in wf["links"] if _link_id(l) != old]
        for n in wf["nodes"]:
            for o in n.get("outputs") or []:
                if o.get("links"):
                    o["links"] = [x for x in o["links"] if x != old]
    link = ids.link
    ids.link += 1
    wf["links"].append([link, origin["id"], slot, target["id"], at, inp.get("type")])
    inp["link"] = link
    out = origin["outputs"][slot]
    out["links"] = [*(out.get("links") or []), link]
    return True


def _widget_index(node: dict, name: str) -> int:
    """A subgraph instance's widget input's place in widgets_values: its place among the widget inputs."""
    widgets = [i for i in node.get("inputs") or [] if i.get("widget")]
    return next((k for k, i in enumerate(widgets) if i["widget"].get("name") == name), -1)


def link_prompt_nodes(wf: dict, target: dict, prompt: str, negative: str = "", swap=SWAP_DEFAULTS) -> dict:
    """Puts ST Prompt and ST Adaptations in front of `target`, the engine's prompt subgraph instance: refilled when the
    graph already has them (a V3 template), added beside the target otherwise. The target's own prompt widgets are
    emptied: linked, they are not used. The negative goes through ST Adaptations (which swaps the pose's negative line)
    only when the target takes one (prompt_1; FireRed and Ideogram take only a positive prompt). ST Adaptations' variant
    goes to the prefix node's variant. ST Resolved Prompt shows what ST Adaptations gives the engine (and its negative,
    when the target takes one); an existing one is emptied."""
    wf.setdefault("nodes", [])
    wf.setdefault("links", [])
    ids = _Ids(wf)
    found = prompt_nodes(wf)
    text, swapper = found["text"], found["swap"]
    x, y = (target.get("pos") or [0, 0])[:2]
    if text:
        text["widgets_values"] = [prompt, negative]
    else:
        text = _text_node(ids.node, [x - 900, y], prompt, negative)
        ids.node += 1
        wf["nodes"].append(text)
    swap = list(swap)
    values = [swap[i] if i < len(swap) else d for i, d in enumerate(SWAP_DEFAULTS)]
    if swapper:
        swapper["widgets_values"] = values
        _with_negative(swapper)
    else:
        swapper = _swap_node(ids.node, [x - 450, y], values)
        ids.node += 1
        wf["nodes"].append(swapper)
    _connect(wf, ids, text, 0, swapper, "prompt")
    _connect(wf, ids, swapper, 0, target, "prompt")
    takes_negative = any(i.get("name") == "prompt_1" for i in target.get("inputs") or [])
    if takes_negative:
        _connect(wf, ids, text, 1, swapper, "negative")
        _connect(wf, ids, swapper, 3, target, "prompt_1")
    for name, on in (("prompt", True), ("prompt_1", takes_negative)):
        at = _widget_index(target, name)
        if on and at >= 0 and isinstance(target.get("widgets_values"), list):
            target["widgets_values"][at] = ""
        named = target.get("widgets_values_named")
        if on and isinstance(named, dict) and name in named:
            named[name] = ""
    prefix = _top(wf, PREFIX)
    if prefix:
        _connect(wf, ids, swapper, 1, prefix, "variant")
    show = _top(wf, SHOW)
    if show:
        show["widgets_values"] = [""]
    else:
        show = _show_node(ids.node, [x - 450, y + 260])
        ids.node += 1
        wf["nodes"].append(show)
    _connect(wf, ids, swapper, 0, show, "prompt")
    if takes_negative:
        _connect(wf, ids, swapper, 3, show, "negative")
    wf["last_node_id"] = max(wf.get("last_node_id") or 0, ids.node - 1)
    wf["last_link_id"] = ids.link - 1
    return {"text": text, "swap": swapper, "show": show}
