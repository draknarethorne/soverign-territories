"""Write docs/todo.md: active-plan Queue focus (all open tasks when absent), linked deferred/holding counts and archived plans.

    python tools/art/todo_report.py            write docs/todo.md (keeps the section you write between the notes markers)
    python tools/art/todo_report.py --print    show it instead of writing
"""
import argparse
import pathlib
import posixpath
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "todo.md"
NOTES_START, NOTES_END = "<!-- notes:start -->", "<!-- notes:end -->"


TAG = re.compile(r"^\*\*P([123]) (you|ai|either)\*\*\s*")
PRIORITY = {"1": "P1 (blocks other work, or cheap and valuable)", "2": "P2 (normal)", "3": "P3 (later, or ideas)"}


def plan_status(text):
    """The word after 'Status:' in a plan (bold or plain), lower case, or ''."""
    m = re.search(r"^\*{0,2}Status:\*{0,2}\s*\**\s*([A-Za-z]+)", text, re.M)
    return m.group(1).lower() if m else ""


LINK = re.compile(r"(\]\()(<?)([^)\s>]+)")


def rebase_links(body):
    """Make a plan task's relative links resolve from docs/todo.md, which sits one level above docs/plans."""
    def fix(m):
        target = m.group(3)
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith(("#", "/")):
            return m.group(0)
        path, sep, anchor = target.partition("#")
        rebased = posixpath.normpath("plans/" + path) + ("/" if path.endswith("/") else "")
        return m.group(1) + m.group(2) + rebased + sep + anchor
    return LINK.sub(fix, body)


def open_work():
    """A focused execution queue plus deferred inventory: a `- [ ] **P1 you** ...` box is priority 1 to 3 and owner you (needs your hands or decision), ai (the assistant, when you say go) or either.
    An untagged box is P2 either. Nested archived plans retain their historical status."""
    items, waiting = [], []
    for plan in sorted((ROOT / "docs" / "plans").glob("2*.md")):
        text = plan.read_text(encoding="utf-8")
        status = plan_status(text)
        if status not in {"active", "holding"}:
            continue
        title = re.search(r"^# (.+)$", text, re.M).group(1)
        focus_line = re.search(r"^\*\*Queue focus:\*\*\s*(.+)$", text, re.M)
        focus = None
        if focus_line:
            tokens = [value.strip() for value in focus_line.group(1).split(",")]
            if (not all(re.fullmatch(r"[A-Z]+\d+[a-z]?", value) for value in tokens)
                    or len(tokens) != len(set(tokens))):
                raise ValueError(f"invalid or duplicate Queue focus IDs: {plan.name}")
            focus = tokens
        plan_items = []
        lines = text.splitlines()
        fenced = False
        fence_marker = ""
        for index, line in enumerate(lines):
            fence = re.match(r"^\s*(`{3,}|~{3,})", line)
            if fence:
                marker = fence.group(1)
                if not fenced:
                    fenced, fence_marker = True, marker
                elif marker[0] == fence_marker[0] and len(marker) >= len(fence_marker):
                    fenced = False
                continue
            if fenced:
                continue
            m = re.match(r"^\s*- \[ \] (.+)$", line)
            if m:
                body = m.group(1)
                t = TAG.match(body)
                prio, who = (t.group(1), t.group(2)) if t else ("2", "either")
                body = TAG.sub("", body)
                for continuation in lines[index + 1:]:
                    if (not re.match(r"^ {2,}\S", continuation)
                            or re.match(r"^\s*(?:[-*+] |\d+\. |`{3,}|~{3,})", continuation)):
                        break
                    body += " " + continuation.strip()
                body = rebase_links(body)
                plan_items.append((prio, who, body if len(body) <= 230 else body[:227].rsplit(" ", 1)[0] + " ...", plan.name, title))
        if focus is not None:
            open_ids = {item[2].split()[0] for item in plan_items}
            missing = set(focus) - open_ids
            if missing:
                raise ValueError(f"Queue focus IDs are not open tasks in {plan.name}: {sorted(missing)}")
        selected = [
            item for item in plan_items
            if status == "active" and (focus is None or item[2].split()[0] in focus)
        ]
        if focus is not None:
            selected.sort(key=lambda item: focus.index(item[2].split()[0]))
        items.extend(selected)
        deferred = len(plan_items) - len(selected)
        if deferred:
            waiting.append((plan.name, status, deferred))
    out = []
    for who, heading in (("you", "Your queue: needs your hands or a decision"), ("either", "Either of us"), ("ai", "For the assistant, when you say go")):
        sel = [i for i in items if i[1] == who]
        if not sel:
            continue
        out += [f"### {heading} ({len(sel)})", ""]
        for prio in "123":
            part = [i for i in sel if i[0] == prio]
            if part:
                out += [f"**{PRIORITY[prio]}**", ""] + [f"- [ ] {b} ([{p[11:-3].replace('-', ' ')}](plans/{p}))" for _, _, b, p, _ in part] + [""]
    out = out or ["Nothing open in the active plans.", ""]
    if waiting:
        out += [
            "<details>", "<summary>Deferred work by owning plan</summary>", "",
            "### Scheduled backlog (not the current execution queue)", "",
            "Open tasks remain in their owning plans; holding is not completion. "
            "Use [Now / next / holding](plans/README.md#now-next-and-holding) for resume gates.", "",
            "| Plan | Scheduling | Open tasks outside focus |",
            "| --- | --- | ---: |",
        ]
        out += [f"| [{name}](plans/{name}) | {status} | {count} |"
                for name, status, count in waiting]
        out += ["", "</details>", ""]
    archive = ROOT / "docs" / "plans" / "_archive"
    done = sorted(archive.rglob("2*.md"))
    out += ["<details>", f"<summary>Archived plans ({len(done)} historical records, not all completed)</summary>", "",
            "### Archived plans", "",
            "Use the [archive guide](guidelines/ARCHIVE-GUIDE.md) for topic navigation. "
            "`dropped` means superseded, not implemented.", ""]
    for plan in done:
        text = plan.read_text(encoding="utf-8")
        title = re.search(r"^# (.+)$", text, re.M).group(1)
        out.append(f"- **{plan_status(text) or 'unclassified'}**: [{title}](plans/_archive/{plan.relative_to(archive).as_posix()})")
    return out + ["", "</details>", ""]


def build():
    notes = ""
    if OUT.exists():
        m = re.search(re.escape(NOTES_START) + r"\n(.*?)\n" + re.escape(NOTES_END), OUT.read_text(encoding="utf-8"), re.S)
        notes = m.group(1) if m else ""
    notes = notes or "Your own notes go here; this section is kept when the file is regenerated."
    lines = ["# To do", "", "> Generated by `bin\\todo.cmd`; do not edit outside the notes section. Active-plan Queue focus selects the execution window (all open tasks when absent); deferred/holding counts below link to preserved backlog. Use [Now / next / holding](plans/README.md#now-next-and-holding) for dependencies.", "",
             "[Execution sequence and parallel lanes](plans/README.md#parallel-analysis-and-small-improvements) | "
             "[Archive guide](guidelines/ARCHIVE-GUIDE.md) | [Current resume](recap/README.md)", "",
             "## Open work, by priority", ""] + open_work() + ["## Notes", "", NOTES_START, notes, NOTES_END, ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--print", action="store_true", help="show it instead of writing docs/todo.md")
    args = ap.parse_args()
    text = build()
    if args.print:
        print(text)
    else:
        OUT.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {OUT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
