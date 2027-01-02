"""The V3 generator path (PV5, Phase 1a; docs/design/workflow-template-versions.md).

`make --version V3` writes a V3 workflow for every prompt the V3 standard engine (the `versions` record: Qwen21) builds,
by the same rules deploy and ST Upgrade use, so a generated V3 graph equals what those tools make of it:

1. the prompt's standard workflow from its master (comfy_workflows.created_workflow),
2. converted to V2 as deploy converts it (comfy_workflows.as_format),
3. upgraded to V3 by the shared rule (v2_workflows.to_version: ST Prompt and ST Adaptations, stamped V3),
4. laid out as its V3 template and stamped with its art set (extra.st_set) and hero colour tokens (extra.st_tokens),
5. copies that differ only by published Pose, Wearing and Footwear choices collapsed into one (collapse_poses).

Generated names are engine- and version-free AT30 short names (user, December 31; prefix_audit.short_name), so the
repository keys V3 workflows by path: workflows/_v3/<set>/<Hero>/<source folders>/<engine folders>/<short>.json, the
same folders below the hero that the workspace uses. The V3 standard engine sits in the main folder and any other
engine in its own (source_naming.engine_dirs). V2 workflows and their repository folders are untouched.
"""
from __future__ import annotations

import copy
import json
import pathlib
import uuid

import comfy_workflows as cw
import prompt_link
import source_naming
import v2_workflows
from prefix_audit import short_name
from workflow_stamps import SET_KEY

TOKENS_KEY = "st_tokens"  # extra.st_tokens: the hero's colour-token values (agreed with Harbor, January 2)

V3 = "V3"
V3_ROOT = cw.WF / "_v3"


def v3_standard(cfg: dict) -> str:
    return cfg["versions"][V3]["standard"]


def template_path(cfg: dict, engine: str) -> pathlib.Path:
    """The engine's V3 template: its V2 stage template's `_V3` twin."""
    master = pathlib.Path(cfg["engines"][engine]["template"])
    return cw.ROOT / master.with_name(f"{master.stem}_V3.json")


def items(cfg: dict) -> list[dict]:
    """The prompt items the V3 standard engine builds (its engine phases and heroes)."""
    engine = v3_standard(cfg)
    out = []
    for item in cw.prompt_index(cfg, engine):
        if cw.engine_phase_ok(cfg, engine, item["stage"], item["hero"]):
            item["engine"] = engine
            out.append(item)
    return out


def relative_path(item: dict) -> pathlib.Path:
    """<source folders>/<engine folders>/<short name>.json below the hero."""
    src = cw.source_of(item["name"])
    if src is None:
        raise ValueError(f"{item['name']}: no source")
    short = short_name(pathlib.Path(*src.dirs, f"{item['name']}.json"))
    if not short:
        raise ValueError(f"{item['name']}: no short name")
    return pathlib.Path(*src.dirs, *source_naming.engine_dirs(item["engine"], V3), f"{short}.json")


def target_path(item: dict, root: pathlib.Path = V3_ROOT) -> pathlib.Path:
    return root / item["group"] / item["hero"] / relative_path(item)


def set_of(item: dict) -> str:
    import build_slot_choices  # tools/prompts, on the path through v3_upgrade

    return build_slot_choices.set_key(pathlib.Path(item["source"]))


OUTFITS = "4_Outfits"  # an outfit-type folder below it (dresses, gowns, ...) collapses into one workflow
WARDROBE = ("wearing", "footwear")


def fill(text: str, tokens: dict[str, str]) -> str:
    for key, value in tokens.items():
        text = text.replace("{{" + key + "}}", value)
    return text


class Choices:
    """The published Pose, Wearing and Footwear choices (build_slot_choices) and how often each set's cards use the
    poses, for the collapse. A wardrobe choice's text keeps the hero's colour tokens, so a workflow's line matches it
    once filled with that workflow's st_tokens."""

    def __init__(self):
        import build_slot_choices
        from slot_registry import Registry

        self.registry = Registry.from_file(build_slot_choices.REGISTRY)
        self.choices, by_path = build_slot_choices.pose_choices()
        self.uses, _ = build_slot_choices.set_pose_uses(by_path)
        self.order = {c["id"]: n for n, c in enumerate(self.choices)}
        # The negative-prompt line a pose writes, as the generator renders it (Q-3747a11e71cd-12).
        self.negative = {c["id"]: ", ".join(c["negatives"]) + "," for c in self.choices if c.get("negatives")}
        self._wardrobe: dict[str, list[dict]] | None = None

    @property
    def wardrobe(self) -> dict[str, list[dict]]:
        if self._wardrobe is None:  # loaded once: it expands every card (~30 s)
            import build_slot_choices

            self._wardrobe, _, _ = build_slot_choices.wardrobe_choices(build_slot_choices._effective_cards())
        return self._wardrobe

    def token_names(self) -> list[str]:
        """The hero tokens the wardrobe choices embed ({{PRIMARY}}, {{METAL}}, ...), without the nested slot
        tokens ({{FOOTWEAR}}, {{SHEEN}}), which are pieces rather than hero values."""
        import re

        import build_slot_choices

        names = {t for entries in self.wardrobe.values() for c in entries for text in c["lines"].values()
                 for t in re.findall(r"{{(\w+)}}", text)}
        return sorted(names - {n.upper() for n in build_slot_choices.NESTED})

    def lines_of(self, text: str) -> dict[str, str]:
        from slot_text import slots_in

        found, _ = slots_in(text, self.registry)
        return {f.line: f.value.strip() for f in found if f.slot == "pose"}

    def choice(self, lines: dict[str, str]) -> str | None:
        """The published pose whose lines are exactly these, or None."""
        return next((c["id"] for c in self.choices
                     if {k: v.strip() for k, v in c["lines"].items()} == lines), None)

    def wardrobe_choice(self, slot: str, value: str, tokens: dict[str, str]) -> str | None:
        value = value.strip()
        return next((c["id"] for c in self.wardrobe[slot] if fill(c["lines"][slot], tokens).strip() == value), None)

    def picks(self, text: str, tokens: dict[str, str]) -> dict[str, str]:
        """{slot: published choice} for the Pose, Wearing and Footwear lines of a prompt that match one."""
        from slot_text import slots_in

        found, _ = slots_in(text, self.registry)
        out = {}
        if any(f.slot == "pose" for f in found):
            pose = self.choice(self.lines_of(text))
            if pose:
                out["pose"] = pose
        for f in found:
            if f.slot in WARDROBE:
                cid = self.wardrobe_choice(f.slot, f.value, tokens)
                if cid:
                    out[f.slot] = cid
        return out

    def masked(self, text: str, picked) -> str:
        """The prompt with the values of its picked slots' lines blanked: prompts equal here differ only by those."""
        from slot_text import slots_in

        found, _ = slots_in(text, self.registry)
        for f in sorted((f for f in found if f.slot in picked), key=lambda f: -f.start):
            text = text[:f.start] + text[f.end:]
        return text

    def negative_terms(self) -> set[str]:
        """Every term a Pose, Wearing or Footwear choice writes into the negative prompt."""
        return {t.strip() for entries in (self.choices, *self.wardrobe.values()) for c in entries
                for t in c.get("negatives", [])}

    def masked_negative(self, text: str) -> str:
        """The negative prompt without any choice's terms. The generator writes a slot's negatives on its own line and
        drops a term from later lines once an earlier line holds it, so copies differ only in these terms."""
        terms = self.negative_terms()
        out = []
        for line in text.splitlines():
            kept = [t for t in line.split(",") if t.strip() and t.strip() not in terms]
            if kept or not line.strip():
                out.append(",".join(kept))
        return "\n".join(out)


Poses = Choices  # the Phase 1a name


def _common_words(stems: list[str]) -> str:
    parts = [s.split("_") for s in stems]
    common = []
    for words in zip(*parts):
        if len(set(words)) > 1:
            break
        common.append(words[0])
    return "_".join(common)


def _common_prefix(prefixes: list[str]) -> str:
    """The copies' shared output folders and name words (.../pose/qwen21/Female_Qwen21_Edit_Pose)."""
    dirs = [p.rsplit("/", 1)[0] if "/" in p else "" for p in prefixes]
    shared = [d.split("/") for d in dirs]
    common = []
    for parts in zip(*shared):
        if len(set(parts)) > 1:
            break
        common.append(parts[0])
    name = _common_words([p.rsplit("/", 1)[-1] for p in prefixes])
    return "/".join([*common, name])


def collapse_folder(target: pathlib.Path, root: pathlib.Path) -> pathlib.Path:
    """The folder whose copies may collapse together: the workflow's own folder, or its outfit-type folder
    (1_Alpha/4_Outfits/dresses for .../dresses/a-line-dress/A_Line_Dress.json)."""
    parts = target.relative_to(root).parts
    if OUTFITS in parts[:-1]:
        at = parts.index(OUTFITS)
        if at + 2 < len(parts):
            return root.joinpath(*parts[:at + 2])
    return target.parent


def type_name(folder: pathlib.Path | str) -> str:
    """dresses -> Dresses, one-piece -> One_Piece."""
    name = folder.name if isinstance(folder, pathlib.PurePath) else folder
    return "_".join(w.capitalize() for w in name.replace("-", " ").split())


def collapse_poses(planned: list[tuple[dict, pathlib.Path, dict]], root: pathlib.Path, poses: Choices):
    """Workflows whose prompts differ only by their Pose, Wearing and Footwear lines, each a published choice, become
    one workflow: pose copies in one folder (pose/Pose_Relaxed_Front.json and its siblings become pose/Pose.json), and
    the outfits and poses of one outfit type (4_Outfits/dresses/*/ becomes 4_Outfits/dresses/Dresses.json). The rest of
    the graph must be equal; the negative may differ only in the choices' own terms, which ST Adaptations swaps with
    them (Q-3747a11e71cd-12). Its prompt holds the type's first outfit in catalogue order, its default footwear and the
    pose the set's cards use most (ties: catalogue order); ST Adaptations offers the rest. Returns the new plan, notes
    on what it collapsed or kept, and the copies' paths (retired)."""
    groups: dict[tuple, list[int]] = {}
    picks: dict[int, dict[str, str]] = {}
    masked: dict[int, list[str]] = {}
    for n, (_, target, wf) in enumerate(planned):
        texts = prompt_link.prompt_texts(wf)
        if not texts:
            continue
        picks[n] = poses.picks(texts[0], wf["extra"].get(TOKENS_KEY, {}))
        rest = copy.deepcopy(wf)
        rest.pop("id", None)
        values = prompt_link.prompt_nodes(rest)["text"]["widgets_values"]
        values[0] = poses.masked(texts[0], picks[n])
        values[1] = poses.masked_negative(texts[1])
        masked[n] = values[0].splitlines()
        cw.set_prefix(rest, "")  # the save node's fallback prefix names the copy; the prefix node's link wins
        cw.set_input(rest, "")  # each prompt's own sample image; an existing file keeps its input anyway
        key = (collapse_folder(target, root), tuple(sorted(picks[n])), json.dumps(rest, sort_keys=True))
        groups.setdefault(key, []).append(n)
    taken = {target for _, target, _ in planned}
    drop, add, notes, retired = set(), [], [], []
    owner: dict[pathlib.Path, int] = {}  # type folder -> the member whose group claimed <Type>.json
    for (folder, slots, _), members in sorted(groups.items(), key=lambda g: -len(g[1])):
        if len(members) < 2:
            continue
        names = [planned[n][1].stem for n in members]
        if not slots:
            notes.append(f"kept {', '.join(names)}: no published pose or outfit")
            continue
        own = {planned[n][1] for n in members}

        def free(path):
            return path not in taken or path in own

        if len({planned[n][1].parent for n in members}) == 1:
            common = _common_words(names)
            target = planned[members[0]][1].parent / f"{common}.json"
            if common and not free(target):  # e.g. the footwear A base keeps its pose; its re-posed copies vary it
                common = f"{common}_{'_'.join(type_name(s) for s in slots if s != 'footwear')}"
                target = target.with_name(f"{common}.json")
        else:
            common = type_name(folder)
            target = folder / f"{common}.json"
            if not free(target) and folder in owner:  # an outlier in the type: named by the line that differs
                theirs = masked[owner[folder]]
                label = next((a.split(":", 1)[0] for a, b in zip(masked[members[0]], theirs)
                              if a != b and ":" in a and len(a.split(":", 1)[0].split()) <= 3), "")
                if not label.strip():  # no labelled line differs: the outfit folder of its first member
                    label = planned[members[0]][1].relative_to(folder).parts[0]
                common = f"{common}_{type_name(label)}"
                target = folder / f"{common}.json"
            owner.setdefault(folder, members[0])
        if not common or not free(target):
            notes.append(f"kept {', '.join(names)}: no free common name")
            continue
        item = planned[members[0]][0]
        uses = poses.uses.get(set_of(item), {})
        wearing = {c["id"]: (n, c.get("defaults", {}).get("footwear")) for n, c in enumerate(poses.wardrobe["wearing"])} \
            if "wearing" in slots else {}

        def rank(n):
            got = picks[n]
            outfit = wearing.get(got.get("wearing"), (0, None))
            pose = got.get("pose")
            return (outfit[0], -uses.get(pose, 0), poses.order.get(pose, 0),
                    got.get("footwear") != outfit[1] if outfit[1] else False)

        best = min(members, key=rank)
        item, _, wf = planned[best]
        wf = copy.deepcopy(wf)
        rel = target.relative_to(root).as_posix()
        wf["id"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"sovereign-v3/{rel}"))
        prefix = _common_prefix([cw.save_node(planned[n][2])["widgets_values"][0] for n in members])
        if not prefix.endswith(common):
            prefix = f"{prefix}_{common}"
        cw.set_prefix(wf, prefix)
        drop.update(members)
        taken.add(target)
        add.append((item, target, wf))
        retired.extend(t for t in (planned[n][1] for n in members) if t != target)
        offered = {s: sorted({picks[n][s] for n in members}) for s in slots}
        shown = "; ".join(f"{s} {picks[best][s]}" + (f" of {len(v)}" if len(v) > 1 else "") for s, v in offered.items())
        notes.append(f"collapsed {len(members)} into {rel} (default {shown})")
    return [p for n, p in enumerate(planned) if n not in drop] + add, notes, retired


def hero_tokens(item: dict, names: list[str], cache: dict) -> dict[str, str]:
    """The hero's values for the colour tokens the wardrobe choices embed, as the generator resolves them for the
    item's card (gen_prompt.generate, tokens only); ST Adaptations fills a swapped choice with them."""
    if item["hero"] not in cache:
        import gen_prompt  # tools/generators, on the path through build_slot_choices

        toks = gen_prompt.generate(pathlib.Path(item["source"]), tokens_only=True)
        cache[item["hero"]] = {n: toks[n] for n in names if toks.get(n)}
    return cache[item["hero"]]


def build(cfg: dict, item: dict, args, bare_heroes: set, template: dict, tokens: dict | None = None) -> dict:
    wf = cw.created_workflow(cfg, item, args, bare_heroes)
    wf, _ = cw.as_format(wf, True, item["hero"])
    if not v2_workflows.is_v2(wf):
        raise ValueError(f"{item['name']}: not convertible to V2")
    wf, _, _ = v2_workflows.to_version(wf, V3)
    v2_workflows.apply_layout(wf, template)
    wf["extra"][SET_KEY] = set_of(item)
    if tokens:
        wf["extra"][TOKENS_KEY] = dict(tokens)
    rel = pathlib.PurePosixPath(item["group"], item["hero"], *relative_path(item).parts)
    wf["id"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"sovereign-v3/{rel}"))  # one stable id per path
    return wf


def make(cfg: dict, args, bare_heroes: set, root: pathlib.Path = V3_ROOT, poses: Poses | None = None) -> dict:
    """Create or refresh the V3 workflows within the make filters, collapsing pose copies (collapse_poses); an
    existing one keeps its input image. Returns the tally. Two prompts reaching one path is an error (short names must
    stay unique per folder)."""
    engine = v3_standard(cfg)
    template = cw.read_wf(template_path(cfg, engine))
    chosen = items(cfg)
    if args.group:
        chosen = [i for i in chosen if i["group"] == args.group]
    if args.hero:
        chosen = [i for i in chosen if i["hero"].lower() == args.hero.lower()]
    if args.stage:
        chosen = [i for i in chosen if cw.stage_ok(args, i["stage"], True)]
    if args.match:
        chosen = [i for i in chosen if cw.name_matches(args.match, i["stem"])]
    poses = poses or Choices()
    names, cache = poses.token_names(), {}
    seen, planned = {}, []
    for item in chosen:
        target = target_path(item, root)
        key = target.as_posix().casefold()
        if key in seen:
            raise ValueError(f"{item['name']} and {seen[key]} both map to {target.relative_to(root).as_posix()}")
        seen[key] = item["name"]
        planned.append((item, target, build(cfg, item, args, bare_heroes, template, hero_tokens(item, names, cache))))
    planned, notes, retired = collapse_poses(planned, root, poses)
    for note in notes:
        print(f"  {note}")
    tally = {"created": 0, "updated": 0, "unchanged": 0, "missing": 0, "retired": 0}
    for target in retired:
        if target.exists():
            if not args.dry_run:
                target.unlink()
            tally["retired"] += 1
            print(f"  retired  {target.relative_to(root).as_posix()}")
    for item, target, wf in sorted(planned, key=lambda p: p[1].as_posix()):
        shown = target.relative_to(root).as_posix()
        if not target.exists() and not args.create:
            tally["missing"] += 1
            if args.verbose:
                print(f"  missing  {shown}")
            continue
        if target.exists():
            current = cw.read_wf(target)
            if not args.input:
                cw.keep_input(wf, current)
            if wf == current:
                tally["unchanged"] += 1
                continue
            state = "updated"
        else:
            state = "created"
        if not args.dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            cw.write_wf(target, wf)
        tally[state] += 1
        print(f"  {state:8} {shown}  ({item['name']})")
    print(f"make {V3}: " + ", ".join(f"{v} {k}" for k, v in tally.items()) + (" (dry run)" if args.dry_run else ""))
    if tally["missing"] and not args.create:
        print("      (use --create to build the missing workflows)")
    return tally


def repo_workflows(root: pathlib.Path = V3_ROOT) -> dict[str, pathlib.Path]:
    """{<set>/<Hero>/<path below the hero>: path} for the generated V3 workflows (keyed by path, not file name)."""
    return {p.relative_to(root).as_posix(): p for p in sorted(root.rglob("*.json"))} if root.is_dir() else {}
