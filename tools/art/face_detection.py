"""Shared filtering of local face-detector results."""

HUMAN_BEST, HUMAN_MIN = 0.9, 0.85


def human_rows(rows):
    best = max(float(row[-1]) for row in rows)
    return [row for row in rows if float(row[-1]) >= HUMAN_MIN] if best >= HUMAN_BEST else list(rows)
