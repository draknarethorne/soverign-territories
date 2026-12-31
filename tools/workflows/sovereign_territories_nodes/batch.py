"""Batches sent from the command line (tools/workflows/batch_queue.py) to the ST Batch panel. Pure: no ComfyUI imports.

The command line posts a plan (workflow paths, input images, runs). Every open browser hears of it; the first to claim
it confirms and queues it through the ST Batch tab, then reports the result, which the command line reads back."""

import threading
import uuid

EVENT = "sovereign-batch"
MAX_RUNS = 64
KEEP = 20  # finished batches remembered for the command line to read

PENDING, CLAIMED, DONE, CANCELLED = "pending", "claimed", "done", "cancelled"


def _strings(value, what: str) -> list[str]:
    if not isinstance(value, list) or not value or not all(isinstance(v, str) and v.strip() for v in value):
        raise ValueError(f"{what} must be a non-empty list of paths.")
    return list(dict.fromkeys(value))


def check_plan(plan) -> dict:
    """A plan the panel can run unchanged, or ValueError."""
    if not isinstance(plan, dict):
        raise ValueError("The batch must be a JSON object.")
    runs = plan.get("runs", 1)
    if isinstance(runs, bool) or not isinstance(runs, int) or not 1 <= runs <= MAX_RUNS:
        raise ValueError(f"runs must be 1 to {MAX_RUNS}.")
    workflows, images = _strings(plan.get("workflows"), "workflows"), _strings(plan.get("images"), "images")
    if any(not w.endswith(".json") or ".." in w.split("/") for w in workflows):
        raise ValueError("workflows must be .json paths inside the workspace's workflows folder.")
    return {"workflows": workflows, "images": images, "runs": runs, "jobs": len(workflows) * len(images) * runs,
            "source": str(plan.get("source", "command line"))[:200], "approved": plan.get("approved") is True}


def check_result(result) -> dict:
    if not isinstance(result, dict) or isinstance(result.get("queued"), bool) or not isinstance(result.get("queued"), int):
        raise ValueError("The result needs a queued count.")
    skipped = result.get("skipped", [])
    if not isinstance(skipped, list):
        raise ValueError("skipped must be a list.")
    return {"queued": result["queued"], "skipped": [str(s) for s in skipped], "stopped": str(result.get("stopped", ""))}


class BatchBoard:
    """Batches by id: pending until one browser claims it, then done once that browser reports back."""

    def __init__(self):
        self._lock = threading.Lock()
        self._batches: dict[str, dict] = {}

    def submit(self, plan) -> dict:
        plan = check_plan(plan)
        with self._lock:
            finished = [k for k, b in self._batches.items() if b["state"] in (DONE, CANCELLED)]
            for key in finished[:max(0, len(finished) - KEEP)]:
                del self._batches[key]
            batch_id = uuid.uuid4().hex[:12]
            self._batches[batch_id] = {"state": PENDING, "plan": plan, "result": None}
        return self.status(batch_id)

    def claim(self, batch_id: str):
        """The plan for the first claimant only; None once claimed, finished, cancelled or unknown."""
        with self._lock:
            batch = self._batches.get(batch_id)
            if not batch or batch["state"] != PENDING:
                return None
            batch["state"] = CLAIMED
            return dict(batch["plan"], id=batch_id)

    def finish(self, batch_id: str, result) -> bool:
        result = check_result(result)
        with self._lock:
            batch = self._batches.get(batch_id)
            if not batch or batch["state"] != CLAIMED:
                return False
            batch.update(state=DONE, result=result)
            return True

    def cancel(self, batch_id: str) -> bool:
        """Withdraws a batch nobody has claimed yet."""
        with self._lock:
            batch = self._batches.get(batch_id)
            if not batch or batch["state"] != PENDING:
                return False
            batch["state"] = CANCELLED
            return True

    def status(self, batch_id: str):
        with self._lock:
            batch = self._batches.get(batch_id)
            if not batch:
                return None
            return {"id": batch_id, "state": batch["state"], "jobs": batch["plan"]["jobs"], "result": batch["result"]}


def batch_request(board: BatchBoard, method: str, parts: list[str], body, input_root: str, browsers: int):
    """One /sovereign/batch[/<id>[/<action>]] request as (answer, status, announce): announce is the id to tell the
    browsers about, or None. Shared by the ComfyUI routes and the command line's tests."""
    try:
        if not parts:
            if method == "GET":
                return {"input": input_root, "browsers": browsers}, 200, None
            if method == "POST":
                if browsers < 1:
                    return {"error": "No browser has this workspace open; open it (hard-refresh) and retry."}, 409, None
                batch = board.submit(body)
                return dict(batch, browsers=browsers), 200, batch["id"]
        elif len(parts) == 1 and method == "GET":
            status = board.status(parts[0])
            return (status, 200, None) if status else ({"error": "Unknown batch."}, 404, None)
        elif len(parts) == 2 and method == "POST":
            batch_id, action = parts
            if action == "claim":
                plan = board.claim(batch_id)
                return (plan, 200, None) if plan else ({"error": "Already claimed, finished or withdrawn."}, 409, None)
            if action == "result":
                ok = board.finish(batch_id, body)
                return ({"ok": True}, 200, None) if ok else ({"error": "Not a claimed batch."}, 409, None)
            if action == "cancel":
                ok = board.cancel(batch_id)
                return ({"ok": True}, 200, None) if ok else ({"error": "Already claimed or finished."}, 409, None)
        return {"error": "Unknown batch request."}, 404, None
    except ValueError as error:
        return {"error": str(error)}, 400, None
