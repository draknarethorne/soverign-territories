"""The ST Jobs summary: what is running, waiting and finished in a ComfyUI queue, by person, stage and engine.

Pure (no ComfyUI imports). The route in __init__.py passes ComfyUI's queue items and history entries; each job is
reduced to a few fields here so the browser never has to download the queued workflows themselves.
"""

import statistics
from collections import Counter, defaultdict

ORIGINAL = "qwen"
# Engine folders: the generator's (tools/generators/source_naming.py ENGINE_FOLDERS) and, since the prefix node's engine
# field, every engine's own folder (Qwen's and MiniMax's included); tests keep them in step with jobs_view.js.
ENGINE_FOLDERS = ("firered", "qwen21", "ideogram", "sensenova", "qwen", "minimax")
# For jobs without the ST filename node: the engine from the model file names, most specific first.
MODEL_ENGINES = (("qwen_image_2.1", "qwen21"), ("qwen-image-2.1", "qwen21"), ("sensenova", "sensenova"),
                 ("ideogram", "ideogram"), ("firered", "firered"), ("qwen", ORIGINAL))
MODEL_INPUTS = ("unet_name", "ckpt_name", "model_name")
SAMPLES = 50          # recent successful jobs per stage and engine used for its timing
BATCH_GAP_MS = 120_000  # waiting jobs created further apart than this start a new batch
UNKNOWN = "?"


def template_stage(template) -> str:
    """A custom template's stage for jobs whose prefix node has none (a hand-made or upgraded workflow): the literal
    words of its file name ("{name}/{engine}/{variant}/{name}_{Engine}_Elegant_2_{id}" -> "Elegant_2"), else its
    literal folders; "" when it has neither."""
    parts = [p for p in str(template or "").replace("\\", "/").split("/") if p]
    if not parts:
        return ""
    words = "_".join(w for w in parts[-1].split("_") if w and "{" not in w)
    return words or "/".join(p for p in parts[:-1] if "{" not in p)


def describe(nodes) -> dict:
    """Person, stage, engine and variant of one queued or finished prompt (its node dict)."""
    image = stage = label = model = engine = variant = template = ""
    for node in (nodes or {}).values():
        if not isinstance(node, dict):
            continue
        kind, inputs = node.get("class_type", ""), node.get("inputs") or {}
        if not image and kind in ("STPOCLoadImage", "LoadImage") and isinstance(inputs.get("image"), str):
            image = inputs["image"]
        if not stage and kind == "STPOCFilenamePrefix" and isinstance(inputs.get("stage"), str):
            stage, label = inputs["stage"], str(inputs.get("label") or "")
            engine, variant = str(inputs.get("engine") or "").strip(), str(inputs.get("variant") or "").strip()
            if inputs.get("layout") == "Custom" and not stage.strip():
                template = str(inputs.get("custom_template") or "")
        if not model:
            model = next((v for k in MODEL_INPUTS if isinstance(v := inputs.get(k), str)), "")
    folders = image.replace("\\", "/").split("/")[:-1]
    parts = [p for p in stage.replace("\\", "/").split("/") if p]
    at = next((i for i, p in enumerate(parts) if p.lower() in ENGINE_FOLDERS), None)
    if engine:
        # The engine field: the stage is only the source folders and the variant has its own field.
        engine, where, variant = engine.lower(), parts, [p for p in variant.replace("\\", "/").split("/") if p]
    elif at is not None:
        engine, where, variant = parts[at].lower(), parts[:at], parts[at + 1:]
    else:
        lowered = model.lower()
        engine = next((e for key, e in MODEL_ENGINES if key in lowered), UNKNOWN)
        where, variant = parts[:2], parts[2:]
    return {
        "person": "/".join(folders[:2]) if folders else (image or UNKNOWN),
        "stage": "/".join(where) or template_stage(template) or UNKNOWN,
        "engine": engine,
        "variant": "/".join(variant) or "base",
        "label": label,
    }


def timing(status) -> dict:
    """Start, end (epoch ms) and outcome of a finished job from its history status."""
    stamps = {m[0]: m[1].get("timestamp") for m in (status or {}).get("messages") or []
              if isinstance(m, (list, tuple)) and len(m) == 2 and isinstance(m[1], dict)}
    end_kind = next((k for k in ("execution_success", "execution_error", "execution_interrupted") if k in stamps), None)
    return {"start": stamps.get("execution_start"), "end": stamps.get(end_kind) if end_kind else None,
            "state": {"execution_success": "success", "execution_error": "error",
                      "execution_interrupted": "interrupted"}.get(end_kind, (status or {}).get("status_str") or UNKNOWN)}


def queued_job(item) -> dict:
    """A queue item (number, id, prompt, extra, outputs) reduced to its description."""
    extra = item[3] if len(item) > 3 and isinstance(item[3], dict) else {}
    return {"number": item[0], "id": item[1], "created": extra.get("create_time"), **describe(item[2])}


def running_workflow(running, prompt_id=None):
    """The editor graph a running job was queued with ({"id", "workflow"}), or None.

    The frontend stores the graph in the item's extra data (extra_pnginfo.workflow); with no id, the first running
    job is used."""
    for item in running:
        if prompt_id and (len(item) < 2 or item[1] != prompt_id):
            continue
        extra = item[3] if len(item) > 3 and isinstance(item[3], dict) else {}
        workflow = (extra.get("extra_pnginfo") or {}).get("workflow")
        return {"id": item[1], "workflow": workflow} if isinstance(workflow, dict) else None
    return None


def first_image(outputs):
    """The job's first saved image ({"filename", "subfolder", "type"} for /view), else its first preview, else None."""
    images = [i for o in (outputs or {}).values() if isinstance(o, dict)
              for i in o.get("images") or () if isinstance(i, dict) and i.get("filename")]
    best = next((i for i in images if i.get("type") == "output"), images[0] if images else None)
    return {k: best.get(k) or "" for k in ("filename", "subfolder", "type")} if best else None


def finished_job(entry) -> dict:
    """A history entry reduced to its description, timing and first image (cheap enough for ComfyUI's history lock)."""
    prompt = entry.get("prompt") or ()
    return {"id": prompt[1] if len(prompt) > 1 else None, **describe(prompt[2] if len(prompt) > 2 else {}),
            **timing(entry.get("status")), "image": first_image(entry.get("outputs"))}


def _seconds(job):
    return (job["end"] - job["start"]) / 1000


def _stats(values) -> dict:
    return {"n": len(values), "median": round(statistics.median(values), 1), "mean": round(statistics.mean(values), 1)}


def _groups(jobs, key) -> list:
    return [[name, n] for name, n in Counter(j[key] for j in jobs).most_common()]


def _batches(waiting) -> list:
    out = []
    for job in sorted(waiting, key=lambda j: j["number"]):
        last = out[-1] if out else None
        if last and job["created"] and last["last"] and job["created"] - last["last"] <= BATCH_GAP_MS:
            last["jobs"].append(job)
            last["last"] = job["created"]
        else:
            out.append({"first": job["created"], "last": job["created"], "jobs": [job]})
    return [{"created": b["first"], "jobs": len(b["jobs"]), "people": _groups(b["jobs"], "person"),
             "engines": _groups(b["jobs"], "engine"), "stages": _groups(b["jobs"], "stage")} for b in out]


def summarize(running, waiting, finished, now_ms, since_ms, recent=8, upcoming=8) -> dict:
    """running/waiting: queued_job dicts; finished: finished_job dicts oldest first. Times in epoch ms."""
    waiting = sorted(waiting, key=lambda j: j["number"])
    timed = [f for f in finished if f["start"] and f["end"]]
    ok = [f for f in timed if f["state"] == "success"]
    by_pair, by_engine = defaultdict(list), defaultdict(list)
    for f in ok:
        by_pair[(f["stage"], f["engine"])].append(_seconds(f))
        by_engine[f["engine"]].append(_seconds(f))
    pair_stats = {k: _stats(v[-SAMPLES:]) for k, v in by_pair.items()}
    engine_stats = {k: _stats(v[-SAMPLES:]) for k, v in by_engine.items()}

    def expected(job):
        """Seconds a job should take: its stage and engine, else its engine; None when the engine has no timing yet
        (engines differ too much to borrow another's)."""
        for stats in (pair_stats.get((job["stage"], job["engine"])), engine_stats.get(job["engine"])):
            if stats and stats["n"] >= 3:
                return stats["mean"]
        return None

    unknown, seconds = 0, 0.0
    waiting_engines = defaultdict(lambda: {"jobs": 0, "seconds": 0.0, "unknown": 0})
    for job in waiting:
        e, row = expected(job), waiting_engines[job["engine"]]
        row["jobs"] += 1
        if e is None:
            unknown += 1
            row["unknown"] += 1
        else:
            seconds += e
            row["seconds"] += e
    # The running job started about when the last one ended (the queue runs back to back).
    started = max((f["end"] for f in timed), default=None)
    current = []
    for job in running:
        e = expected(job)
        elapsed = (now_ms - started) / 1000 if started else None
        current.append({**job, "elapsed": round(elapsed) if elapsed is not None else None, "expected": e})
        if e is not None:
            seconds += max(0.0, e - (elapsed or 0))
    today = [f for f in timed if f["end"] >= since_ms]
    return {
        "now": now_ms,
        "running": current,
        "waiting": len(waiting),
        "today": {"done": sum(f["state"] == "success" for f in today),
                  "failed": sum(f["state"] == "error" for f in today),
                  "interrupted": sum(f["state"] == "interrupted" for f in today)},
        "estimate": {"seconds": round(seconds), "finish": now_ms + round(seconds * 1000), "unknown": unknown},
        "waitingBy": {"engine": [{"engine": k, **{**v, "seconds": round(v["seconds"])}}
                                 for k, v in sorted(waiting_engines.items(), key=lambda kv: -kv[1]["jobs"])],
                      "person": _groups(waiting, "person"), "stage": _groups(waiting, "stage")},
        "batches": _batches(waiting),
        "timings": {"engine": [{"engine": k, **v} for k, v in sorted(engine_stats.items())],
                    "stage": [{"stage": s, "engine": e, **v} for (s, e), v in sorted(pair_stats.items())]},
        "recent": [{k: f[k] for k in ("person", "stage", "engine", "variant", "state", "end")}
                   | {"seconds": round(_seconds(f), 1), "image": f.get("image")} for f in timed[-recent:][::-1]],
        "next": [{k: j[k] for k in ("person", "stage", "engine", "variant")} for j in waiting[:upcoming]],
    }
