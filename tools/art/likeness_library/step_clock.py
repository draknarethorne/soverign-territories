"""Named sub-step timing for long phases: a timestamped start line, a duration at the end."""

import datetime
import time


class StepClock:
    """Each ``start`` ends the previous step, so long blocks need no reindenting."""

    def __init__(self, phase, *, clock=time.perf_counter, emit=None, now=None):
        self.phase = phase
        self.steps = []
        self._clock = clock
        self._emit = emit or (lambda line: print(line, flush=True))
        self._now = now or (lambda: datetime.datetime.now().strftime("%H:%M:%S"))
        self._current = None

    def start(self, step):
        self.stop()
        self._current = (step, self._clock())
        self._emit(f"[{self._now()}] {self.phase}: {step} started.")

    def stop(self):
        if self._current is None:
            return
        step, started = self._current
        seconds = self._clock() - started
        self._current = None
        self.steps.append({"step": step, "durationSeconds": seconds})
        self._emit(f"[{self._now()}] {self.phase}: {step} finished in {seconds:.1f}s.")
