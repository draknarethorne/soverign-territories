#!/usr/bin/env python3
"""Keep prompts, repo workflows and the local ComfyUI workspaces in step.

Repo layout follows the prompts:  workflows/<set>/<Hero>/<Hero>_Qwen_<Stage>_<Name>.json
(<set> is the prompt group: drakn-sisters, drakn-bound, angel-primes, elder-dragons ...).

ComfyUI workspaces are DEPLOY TARGETS configured in workflows/workspaces.json. A workspace is tied to a set of cards (a prompt group):
  home      the workspace(s) a set lives in (the "homes" rules): the default target of every command (Drakn Sisters for the sisters, Sovereign Dawn Series for the
            Sovereign Dawn cards, Sovereign Territories for the brand set, Angel Primes ...). A hero may have several (Drakness is kept beside Drakn Sisters
            to work through issues without polluting the shared workspace).
  accepts   a workspace may also take a set on request, for a while: Sovereign Territories accepts any set (promotional videos, reels, a scene kept next to the art),
            Sovereign Dawn Series accepts the Drakn sets. You ask with deploy -w "<Workspace>" --group G; the copy is temporary and `deploy --all -w` removes it when you are done.
            A workspace that neither homes nor accepts a set is refused, so a set can never land in the wrong place.
Which workspace is home for which set is configured under "homes"; nothing is hard-coded, and a set with no home workspace stops the command instead of landing
somewhere else. Only workspaces whose status is "active" and whose install exists are written to; a planned one is skipped with a message.

Hand-made workflows are mastered in the workspace under _custom/<Kind> (_custom/Curated, _custom/Shots, ...) and mirrored to
workflows/_custom/<Workspace>/<Kind>; deploy never replaces, moves or removes them. Any zz_ folder is also treated as hand-made and left alone.

Commands
  list                                 workspaces, homes and repo contents
  status  [targets] [filters] [--lint]      repo vs workspace(s): aligned / stale / missing / install-only / published / unrouted
  make    [filters] [--create] [--prune]  prompt -> repo workflow: set positive, negative, filename prefix (and file name);
                                       --prune deletes this engine's generated repo workflows that nothing builds any more
          [--rebuild]                  rebuild existing repo workflows from their master (new layout), keeping each input image
          [--version V3]               the candidate version's workflows instead (v3_workflows: short names under workflows/_v3)
  deploy  [targets] [filters]          repo -> home workspace(s), or -w a workspace that accepts the set. Existing workflows only get the three
                                       prompt values updated, so input image, seed and toggles survive. --mode overwrite replaces;
                                       --mode rebuild replaces too but keeps the workspace's input image.
                                       Within its filters deploy also reconciles: misplaced workflows move to their standard folder and
                                       generated-named workflows no source defines any more are backed up and removed (never root-level or custom files).
  deploy  --all [-w WORKSPACE]         the whole job per workspace: every home set, stage templates and missing custom workflows,
                                       and copies of sets it is not home for (clone leftovers, finished publishes) removed once every home holds an
                                       identical copy; empty folders (not _ or zz_ ones) go too. A preview unless --apply.
                                       --prune-customs also retires _custom workflows the repo no longer has.
  pull    [-w WORKSPACE] [--match TEXT] mirror the workspace's _custom folder to workflows/_custom/<Workspace>/, keeping paths and names.
  deploy  ... --include KINDS          also restore custom workflows or include staged scenes; custom workspace edits are never overwritten.
  deploy  ... --version V3             the V3 candidate (workflows/_v3) beside the V2 twins, "v2" workspaces only (v3_deploy);
                                       a differing file is kept unless --mode rebuild or overwrite.
  inputs  set|reset|photos             the input image each hero's workflows read
  nodes   [-w WORKSPACE]               install or update the filename-naming custom node (default: workspaces with "v2": true)

"v2" workspaces get their root workflows converted to the filename-naming nodes (v2_workflows.py); "static" ones also get _static/, a
deploy-managed standard-node mirror of the root that pull never touches (workflows/README.md).
targets:  (none) = home   |   -w <Workspace> (repeatable; must be home for the set or accept it)
filters:  --hero H  --group G  --stage S  --match TEXT   (stage may be a prompt folder or the studio|scene class)
          deploy needs at least one filter, or --all.

The four values that always agree for a prompt Hero_Stage_Name.txt:
  positive prompt, negative prompt, SaveImage prefix <set>/<Hero>/<stage>/[family/][engine/][subsection/]<Hero>_Qwen_<Stage>_<Name>, workflow file <Hero>_Qwen_<Stage>_<Name>.json
  (engine/ is the engine's folder from source_naming.ENGINE_FOLDERS, e.g. firered; its workflow sits in the same engine folder in a workspace. Qwen and MiniMax add none.)
Every workspace file deploy replaces or removes is first copied to the backup storage root (storageRoots.backup in workspaces.json).
"""
import argparse
import collections
import datetime
import fnmatch
import functools
import hashlib
import json
import os
import pathlib
import re
import shutil
import stat
import struct
import sys
import time
import uuid

from jsonschema import Draft7Validator

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "generators"))
import art_layout  # noqa: E402  (phase_path: the pipeline folders of a workflow and its output)
import base_sets  # noqa: E402  (shared base recipes expanded per hero)
import source_naming  # noqa: E402  (the one naming rule: names, prefixes, subsections)
sys.path.insert(0, str(ROOT / "tools" / "naming"))
import scene_naming  # noqa: E402  (the scene a workflow renders, shared with the ST Adaptations node)
sys.path.insert(0, str(ROOT / "tools" / "prompts"))
import engine_render  # noqa: E402  (engine rendering, shared with the ST Adaptations node and compose.js)
sys.path.insert(0, str(ROOT / "tools" / "art"))
import machine_tuning  # noqa: E402  (this machine's git-ignored settings, including its image size)
import temporary_storage  # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import custom_workflows  # noqa: E402
import user_files  # noqa: E402  (the files published beside an install's workflows, written only when changed)
from user_files import ENGINE_CHOICES_FILE, SLOT_CHOICES_FILE, WORKSPACE_FILE  # noqa: E402,F401
import v2_workflows  # noqa: E402  (filename-naming conversion for "v2" workspaces)
WF = ROOT / "workflows"
PROMPTS = ROOT / "prompts"
SOURCES = ROOT  # the root holding data/art/_sets and data/animation/_sets; prompt_index names every workflow from it
CFG_PATH = WF / "workspaces.json"
CFG_SCHEMA_PATH = WF / "workspaces.schema.json"
CAPTURED_NAME = re.compile(r"_\d{5}")


# ---------- configuration ----------

DEFAULT_STANDARD_SIZE = (944, 1104)
STANDARD_SIZE_ENV = "ST_STANDARD_SIZE"
STANDARD_SIZE_MARKER = ".standard-size.json"


def parse_standard_size(text):
    """'WxH' -> (W, H); both sides positive multiples of 16 (latent-friendly for the image models)."""
    match = re.fullmatch(r"\s*(\d+)\s*[xX]\s*(\d+)\s*", str(text))
    if not match:
        raise ValueError(f"standard size must look like 1248x1664, not {text!r}")
    size = int(match.group(1)), int(match.group(2))
    if any(side <= 0 or side % 16 for side in size):
        raise ValueError(f"standard size sides must be positive multiples of 16: {text!r}")
    return size


def standard_size_override():
    """The ST_STANDARD_SIZE trial size, or None when the configured standardSize applies."""
    text = os.environ.get(STANDARD_SIZE_ENV, "").strip()
    return parse_standard_size(text) if text else None


def load_cfg():
    cfg = json.loads(CFG_PATH.read_text(encoding="utf-8"))
    override = standard_size_override()
    if override:
        cfg["standardSize"] = list(override)
    return validate_config(cfg)


def machine_workflows():
    """This machine's git-ignored workflow settings (standardSize, imageLibraries); {} when it has none."""
    return machine_tuning.workflows()


def likeness_size():
    """The size new Universes and their derivatives are built at: ST_STANDARD_SIZE for a trial, else this machine's size, else the global standardSize."""
    return (standard_size_override() or machine_workflows().get("standardSize")
            or tuple(json.loads(CFG_PATH.read_text(encoding="utf-8")).get("standardSize") or DEFAULT_STANDARD_SIZE))


def workspace_size(cfg, ws):
    """A workspace's standard size: ST_STANDARD_SIZE when set, else this machine's size, else the workspace's own standardSize, else the configured one."""
    override = standard_size_override() or machine_workflows().get("standardSize")
    own = cfg.get("workspaces", {}).get(ws, {}).get("standardSize")
    return tuple(override or own or cfg.get("standardSize") or DEFAULT_STANDARD_SIZE)


def workspace_cfg(cfg, ws):
    """cfg as seen by one workspace: its own standardSize (a trial size such as Sovereign Test on 1248x1664) replaces the global one."""
    size = list(workspace_size(cfg, ws))
    return cfg if size == list(cfg.get("standardSize") or DEFAULT_STANDARD_SIZE) else {**cfg, "standardSize": size}


CONFIG_ROOT_OVERRIDES = (
    "SOVEREIGN_TERRITORIES_PRODUCTION_ROOT",
    "SOVEREIGN_TERRITORIES_SANDBOX_WORKING_ROOT",
    "SOVEREIGN_TERRITORIES_MODEL_CACHE_ROOT",
    "SOVEREIGN_TERRITORIES_INSTALLS_ROOT",
    "SOVEREIGN_TERRITORIES_INPUTS_ROOT",
    "SOVEREIGN_TERRITORIES_OUTPUT_ROOT",
    "SOVEREIGN_TERRITORIES_SHARED_INPUT_ROOT",
    "SOVEREIGN_TERRITORIES_SHARED_OUTPUT_ROOT",
)


def configuration_receipt(cfg, resolved_paths, configuration_path=None):
    """Fingerprint validated configuration together with its effective paths."""
    validate_config(cfg)
    paths = {
        str(name): str(pathlib.Path(path).expanduser().resolve(strict=False))
        for name, path in sorted(resolved_paths.items())
    }
    overrides = {
        name: os.environ[name]
        for name in CONFIG_ROOT_OVERRIDES
        if os.environ.get(name)
    }
    canonical_config = json.dumps(
        cfg, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    effective_config = json.dumps(
        {
            "configuration": cfg,
            "environmentOverrides": overrides,
            "resolvedPaths": paths,
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    path = CFG_PATH if configuration_path is None else pathlib.Path(configuration_path)
    return {
        "configurationPath": str(path.expanduser().resolve(strict=False)),
        "sourceConfigurationSha256": hashlib.sha256(canonical_config).hexdigest(),
        "effectiveConfigurationSha256": hashlib.sha256(effective_config).hexdigest(),
        "environmentOverrides": overrides,
        "resolvedPaths": paths,
    }


def storage_configuration_receipt(cfg, root, additional_paths=None):
    """Include shared external roots and every configured library storage root."""
    root = pathlib.Path(root).expanduser().resolve(strict=False)
    resolved_paths = {
        "libraryRoot": root,
        "productionRoot": production_root(cfg),
        "sandboxWorkingRoot": sandbox_work_root(cfg),
        "modelCacheRoot": model_cache_root(cfg),
        "installsRoot": installs_root(cfg),
        "inputsRoot": comfy_input_root(cfg),
        "outputRoot": comfy_output_root(cfg),
        "sharedInput": shared_input_root(cfg),
        "sharedOutput": shared_output_root(cfg),
    }
    resolved_paths.update({
        f"storageRoots.{name}": storage_root(cfg, name, root=root)
        for name in STORAGE_ROOT_DEFAULTS
    })
    if additional_paths:
        for name, path in additional_paths.items():
            if name in resolved_paths:
                raise ValueError(f"duplicate configuration receipt path name: {name}")
            resolved_paths[name] = path
    return configuration_receipt(cfg, resolved_paths)


@functools.lru_cache(maxsize=4)
def _schema_validator(path, size, modified_ns):
    # Keyed by the schema file's size and mtime so an edited schema is reloaded.
    return Draft7Validator(json.loads(pathlib.Path(path).read_text(encoding="utf-8")))


def validate_config(cfg):
    info = CFG_SCHEMA_PATH.stat()
    errors = sorted(
        _schema_validator(str(CFG_SCHEMA_PATH), info.st_size, info.st_mtime_ns).iter_errors(cfg),
        key=lambda error: tuple(str(part) for part in error.absolute_path),
    )
    if errors:
        detail = "; ".join(
            f"{'.'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
            for error in errors[:8]
        )
        raise ValueError(f"invalid {CFG_PATH.name}: {detail}")
    validate_engine_choices(cfg)
    installs_root(cfg)
    comfy_input_root(cfg)
    comfy_output_root(cfg)
    shared_input_root(cfg)
    shared_output_root(cfg)
    workflow_subpath = pathlib.PureWindowsPath(cfg["workflowsSubpath"])
    if workflow_subpath.is_absolute() or workflow_subpath.drive or ".." in workflow_subpath.parts:
        raise ValueError(f"workflowsSubpath must be a contained relative path: {cfg['workflowsSubpath']}")
    production = production_root(cfg).resolve(strict=False)
    sandbox = sandbox_work_root(cfg).resolve(strict=False)
    if _roots_overlap(production, sandbox):
        raise ValueError("productionRoot and sandboxWorkingRoot must not overlap")
    external_roots = {
        "modelCacheRoot": model_cache_root(cfg).resolve(strict=False),
        "installsRoot": installs_root(cfg).resolve(strict=False),
        "inputsRoot": comfy_input_root(cfg).resolve(strict=False),
        "outputRoot": comfy_output_root(cfg).resolve(strict=False),
        "sharedInput": shared_input_root(cfg).resolve(strict=False),
        "sharedOutput": shared_output_root(cfg).resolve(strict=False),
    }
    own_roots = {}
    for ws in cfg["workspaces"]:
        for key in ("installsRoot", "inputsRoot"):
            path = _own_root(cfg, ws, key)
            if path is not None:
                own_roots.setdefault(path.resolve(strict=False), set()).add(key)
    for path, keys in own_roots.items():
        if len(keys) > 1:
            raise ValueError(f"{path} is used as both a workspace installsRoot and inputsRoot")
        external_roots[f"workspace {next(iter(keys))} {path}"] = path
    protected_roots = {"productionRoot": production, "sandboxWorkingRoot": sandbox}
    for label, root in external_roots.items():
        for protected_label, protected in protected_roots.items():
            if _roots_overlap(root, protected):
                raise ValueError(f"{label} must not overlap {protected_label}")
    names = list(external_roots)
    for index, first in enumerate(names):
        for second in names[index + 1:]:
            if _roots_overlap(external_roots[first], external_roots[second]):
                raise ValueError(f"{first} and {second} must not overlap")
    storage_root(cfg, "reports", root=production)
    return cfg


def _roots_overlap(first, second):
    return first == second or first in second.parents or second in first.parents


def _configured_absolute_path(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be configured")
    expanded = os.path.expandvars(value).strip()
    if re.search(r"%[^%]+%|\$\{[^}]+\}|\$[A-Za-z_][A-Za-z0-9_]*", expanded):
        raise ValueError(f"{label} contains an unset environment variable: {value}")
    path = pathlib.Path(expanded).expanduser()
    if not path.is_absolute():
        raise ValueError(f"{label} must be absolute: {path}")
    return path


def production_root(cfg):
    """The active photo library, overridable per machine.

    ``paths.productionRoot`` holds the libraries; ``paths.currentLibrary``, when set,
    names the active one beneath it (a Universe). The environment override names
    the whole library path.
    """
    paths = cfg.get("paths", {})
    override = os.environ.get("SOVEREIGN_TERRITORIES_PRODUCTION_ROOT")
    configured = override or paths.get("productionRoot") or paths.get("workRoot")
    if not isinstance(configured, str) or not configured.strip():
        raise ValueError("paths.productionRoot must be configured")
    root = _configured_absolute_path(configured, "paths.productionRoot")
    if override:
        return root
    current = paths.get("currentLibrary")
    if current is not None:
        root = root / current_library_name(current)
    old = pathlib.Path(str(root).replace("Sovereign", "Soverign"))
    if not root.exists() and old.exists():
        return old
    return root


def current_library_name(value):
    """A plain folder name for ``paths.currentLibrary``; no separators, drive or reserved prefix."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("paths.currentLibrary must be a non-empty folder name")
    name = value.strip()
    if (name != pathlib.PureWindowsPath(name).name or name != pathlib.PurePosixPath(name).name
            or name in (".", "..") or name.startswith(("_", ".")) or ".universe-" in name.casefold()):
        raise ValueError(f"paths.currentLibrary must be a plain library folder name: {value}")
    return name


def work_root(cfg):
    """Backward-compatible name for the production photo library root."""
    return production_root(cfg)


def sandbox_work_root(cfg):
    """Configured sandbox Working directory, overridable per machine."""
    paths = cfg.get("paths", {})
    configured = (
        os.environ.get("SOVEREIGN_TERRITORIES_SANDBOX_WORKING_ROOT")
        or paths.get("sandboxWorkingRoot")
    )
    if not isinstance(configured, str) or not configured.strip():
        raise ValueError("paths.sandboxWorkingRoot must be configured")
    return _configured_absolute_path(configured, "paths.sandboxWorkingRoot")


def model_cache_root(cfg=None):
    """Local model/cache root, with environment override and portable per-user fallback."""
    cfg = load_cfg() if cfg is None else cfg
    paths = cfg.get("paths", {})
    configured = (
        os.environ.get("SOVEREIGN_TERRITORIES_MODEL_CACHE_ROOT")
        or paths.get("modelCacheRoot")
    )
    if configured:
        return _configured_absolute_path(configured, "paths.modelCacheRoot")
    base = pathlib.Path(os.environ.get("LOCALAPPDATA") or pathlib.Path.home() / ".cache")
    return base / "sovereign-territories"


def installs_root(cfg):
    value = os.environ.get("SOVEREIGN_TERRITORIES_INSTALLS_ROOT") or cfg.get("installsRoot")
    return _configured_absolute_path(value, "installsRoot")


def comfy_input_root(cfg):
    value = os.environ.get("SOVEREIGN_TERRITORIES_INPUTS_ROOT") or cfg.get("paths", {}).get("inputsRoot")
    return _configured_absolute_path(value, "paths.inputsRoot")


def comfy_output_root(cfg):
    value = os.environ.get("SOVEREIGN_TERRITORIES_OUTPUT_ROOT") or cfg.get("paths", {}).get("outputRoot")
    return _configured_absolute_path(value, "paths.outputRoot")


def shared_input_root(cfg):
    value = os.environ.get("SOVEREIGN_TERRITORIES_SHARED_INPUT_ROOT") or cfg.get("sharedInput")
    return _configured_absolute_path(value, "sharedInput")


def shared_output_root(cfg):
    value = os.environ.get("SOVEREIGN_TERRITORIES_SHARED_OUTPUT_ROOT") or cfg.get("sharedOutput")
    return _configured_absolute_path(value, "sharedOutput")


def output_root(cfg):
    """The parent of every project output folder (ComfyUI-Outputs)."""
    return comfy_output_root(cfg)


def output_home(cfg, group):
    """Where a set's images belong: <outputRoot>/<project folder>/<set>/ (the project comes from paths.outputFolders)."""
    project = cfg.get("paths", {}).get("outputFolders", {}).get(group)
    return output_root(cfg) / project / group if project else output_root(cfg) / group


def output_roots(cfg):
    """Existing output folders to search: the new root and the old shared one."""
    return [p for p in (output_root(cfg), shared_output_root(cfg)) if p.is_dir()]


STORAGE_ROOT_DEFAULTS = {
    "backup": "_backup",
    "generation": "_generation",
    "reports": "_reports",
    "likeness": "_likeness",
    "actions": "_actions",
    "junk": "_junk",
    "retired": "_retired",
    "processing": "_processing",
    "sandboxState": "_sandbox-state",
    "temporary": "_tmp",
}
PROTECTED_LIBRARY_CATEGORIES = (
    "Angels", "Sisters", "Models", "Prospects", "Potentials", "Artists", "Various",
)


def is_reparse_point(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    attributes = getattr(info, "st_file_attributes", 0)
    return path.is_symlink() or bool(
        attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    )


# Reads PROTECTED_LIBRARY_CATEGORIES; a test that patches it must call _check_storage_geometry.cache_clear().
@functools.lru_cache(maxsize=4096)
def _check_storage_geometry(name, resolved_base, candidate):
    """Pure path-geometry checks on already-resolved paths; memoized because they touch no filesystem."""
    if candidate == resolved_base:
        raise ValueError(f"storageRoots.{name} cannot be the working root itself")
    try:
        candidate.relative_to(resolved_base)
    except ValueError as exc:
        raise ValueError(
            f"storageRoots.{name} must remain under the working root {resolved_base}"
        ) from exc
    for category in PROTECTED_LIBRARY_CATEGORIES:
        protected = resolved_base / category
        if (
            candidate == protected
            or candidate in protected.parents
            or protected in candidate.parents
        ):
            raise ValueError(
                f"storageRoots.{name} cannot overlap active photo category {category}"
            )
    archive = resolved_base / "_archive"
    if candidate == archive or candidate in archive.parents or archive in candidate.parents:
        raise ValueError(f"storageRoots.{name} cannot overlap reserved photo archive {archive}")


@functools.lru_cache(maxsize=1024)
def _check_storage_overlaps(roots):
    """Pairwise overlap of resolved storage roots, given as a tuple of (name, path) pairs."""
    for index, (first, first_path) in enumerate(roots):
        for second, second_path in roots[index + 1:]:
            if (
                first_path == second_path
                or first_path in second_path.parents
                or second_path in first_path.parents
            ):
                raise ValueError(
                    f"storageRoots.{first} and storageRoots.{second} overlap"
                )


def _resolve_storage_root(base, name, value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"storageRoots.{name} must be a non-empty path")
    base = pathlib.Path(base).expanduser()
    if not base.is_absolute():
        raise ValueError(f"working root must be absolute: {base}")
    if is_reparse_point(base):
        raise ValueError(f"working root cannot be a junction or reparse point: {base}")
    resolved_base = base.resolve()
    path = pathlib.Path(value).expanduser()
    raw_candidate = path if path.is_absolute() else base / path
    candidate = raw_candidate.resolve()
    _check_storage_geometry(name, resolved_base, candidate)
    try:
        relative = raw_candidate.relative_to(base)
    except ValueError:
        relative = candidate.relative_to(resolved_base)
    if ".." in relative.parts:
        raise ValueError(f"storageRoots.{name} cannot contain '..' path segments")
    current = base
    for part in relative.parts:
        current /= part
        if is_reparse_point(current):
            raise ValueError(
                f"storageRoots.{name} cannot cross a junction or reparse point: {current}"
            )
    return candidate


def storage_root(cfg, name, root=None):
    """Resolve non-overlapping configured storage directories beneath Working."""
    if name not in STORAGE_ROOT_DEFAULTS:
        raise ValueError(f"unknown storage root: {name}")
    configured = cfg.get("storageRoots", {})
    if not isinstance(configured, dict):
        raise ValueError("storageRoots must be an object")
    unknown = set(configured) - set(STORAGE_ROOT_DEFAULTS)
    if unknown:
        raise ValueError(f"unknown storageRoots entries: {', '.join(sorted(unknown))}")
    base = pathlib.Path(root) if root is not None else work_root(cfg)
    roots = {
        storage_name: _resolve_storage_root(
            base,
            storage_name,
            configured.get(storage_name, default),
        )
        for storage_name, default in STORAGE_ROOT_DEFAULTS.items()
    }
    _check_storage_overlaps(tuple(roots.items()))
    return roots[name]


def storage_output_path(cfg, name, output, root=None):
    """Resolve an output beneath its configured storage root, refusing linked paths."""
    base = storage_root(cfg, name, root=root)
    path = pathlib.Path(output).expanduser()
    candidate = path if path.is_absolute() else base / path
    try:
        relative = candidate.relative_to(base)
        candidate.resolve().relative_to(base)
    except ValueError as exc:
        raise ValueError(f"output must remain under the configured {name} root: {base}") from exc
    if ".." in relative.parts:
        raise ValueError("output cannot contain '..' path segments")
    for ancestor in (candidate, *candidate.parents):
        if is_reparse_point(ancestor):
            raise ValueError(f"output cannot cross a junction or reparse point: {ancestor}")
    return candidate.resolve()


def _own_root(cfg, ws, key):
    """A workspace's own installsRoot or inputsRoot (an install kept outside the shared roots, such as ViperUI), else None."""
    value = cfg["workspaces"].get(ws, {}).get(key)
    return _configured_absolute_path(value, f"workspaces.{ws}.{key}") if value is not None else None


def workspace_installs_root(cfg, ws, root=None):
    """The folder holding this workspace's install: a --root override (tests), else its own installsRoot, else the shared one."""
    if root is not None:
        return _configured_absolute_path(os.fspath(root), "install root override")
    return _own_root(cfg, ws, "installsRoot") or installs_root(cfg)


def workspace_inputs_root(cfg, ws):
    return _own_root(cfg, ws, "inputsRoot") or comfy_input_root(cfg)


def is_push_only(cfg, ws):
    """A "pushOnly" workspace receives deploys, nodes and templates but is never pulled into the repository."""
    return bool(cfg["workspaces"].get(ws, {}).get("pushOnly", False))


def input_dir(cfg, ws):
    """A workspace's own input folder when it exists, else the old shared one."""
    own = workspace_inputs_root(cfg, ws) / ws
    return own if own.is_dir() else shared_input_root(cfg)


def input_dirs(cfg):
    """Every input folder in use: the shared one, each per-workspace one and those of workspaces with their own inputsRoot."""
    out = [shared_input_root(cfg)]
    root = comfy_input_root(cfg)
    if root.is_dir():
        out += sorted(p for p in root.iterdir() if p.is_dir())
    out += [workspace_inputs_root(cfg, ws) / ws for ws in cfg["workspaces"] if _own_root(cfg, ws, "inputsRoot")]
    return [p for p in out if p.is_dir()]


def install_dir(cfg, ws, root=None):
    return workspace_installs_root(cfg, ws, root) / ws / cfg["workflowsSubpath"]


def install_exists(cfg, ws, root=None):
    return (workspace_installs_root(cfg, ws, root) / ws / "ComfyUI").is_dir()


def workspace_ready(cfg, ws, root=None):
    """(True, '') when a workspace may receive or lose files: it is listed, its status is active and its install exists. Otherwise (False, why)."""
    info = cfg["workspaces"].get(ws)
    if info is None:
        return False, "not listed under workspaces in workspaces.json"
    if info.get("status") != "active":
        return False, f"status is '{info.get('status')}', not active (set it to active in workflows/workspaces.json when the install is ready)"
    if not install_exists(cfg, ws, root):
        return False, f"workspace not created yet under {workspace_installs_root(cfg, ws, root)}"
    return True, ""


def ready_or_skip(cfg, ws, root=None):
    ok, why = workspace_ready(cfg, ws, root)
    if not ok:
        print(f"{ws}: {why}, skipped")
    return ok


def template_workspaces(cfg):
    """Workspaces flagged "templates": true; the ST stage templates are deployed to and pulled from these."""
    return [ws for ws, info in cfg["workspaces"].items() if info.get("templates")]


def is_hand_made(cfg, ws, path, root=None):
    """Custom workflows are identified by their _custom or zz_ folder, never their filename."""
    path = pathlib.Path(path)
    try:
        rel = path.relative_to(install_dir(cfg, ws, root))
    except ValueError:
        rel = pathlib.Path(path.name)
    return custom_workflows.is_custom(rel)


# ---------- V2 (filename-naming) workspaces ----------
STATIC_DIR = "_static"  # generated standard-node mirror of the root in "static" workspaces; deploy-managed, never pulled
NODE_PACKAGE = "sovereign_territories_nodes"  # installed folder name (custom_nodes/<this>)
NODE_SOURCE = pathlib.Path(__file__).resolve().parent / "sovereign_territories_nodes"
NODE_FILES = ("__init__.py", "naming.py", "folders.py", "batch.py", "jobs.py", "upgrade.py", "web/presets.js", "web/preset_sync.js",
              "web/folder_queue.js", "web/folder_queue_button.js", "web/batch_queue.js", "web/compose.js",
              "web/queue_common.js", "web/single_queue.js", "web/single_queue_panel.js", "web/templates.js",
              "web/st_ui.js", "web/jobs_view.js", "web/jobs_panel.js", "web/upgrade.js", "web/upgrade_panel.js", "web/engines.js",
              "web/stamp.js", "web/stamp_hook.js", "adaptations.py", "slot_negatives.py", "prompt_nodes.py", "web/adaptations.js",
              "web/adaptations_hook.js", "web/prompt_link.js", "web/scene_naming.js", "web/engine_render.js",
              "web/adaptation_jobs.js", "web/adaptations_panel.js", "web/workflow_stamps.js", "web/v3_upgrade.js",
              "web/node_fit.js", "web/node_fit_hook.js", "workflow_versions.py", "web/st_dialog.js", "web/st_picker.js",
              "resolved_prompt.py", "web/resolved_prompt.js")
# Node files no longer shipped; comfy-nodes removes installed copies (after a backup) so ComfyUI stops loading them.
RETIRED_NODE_FILES = ("web/batch_queue_panel.js",)  # SC11: ST Batch merged into ST Queue
ENGINES_MODULE = NODE_SOURCE / "web" / "engines.js"
# Node files kept outside the node source: the shared naming rules (docs/design/st-filename-prefix.md), copied unchanged.
NODE_SHARED = {**{name: ROOT / "tools" / "naming" / name for name in ("prefix_naming.py", "scene_naming.py")},
               # The prompt slot rules ST Adaptations applies (docs/design/st-comfyui-panels.md).
               **{name: ROOT / "tools" / "prompts" / name
                  for name in ("slot_registry.py", "slot_text.py", "slot_choices.py", "engine_render.py")}}


def node_file_source(rel):
    """The repository file an installed node file is copied from."""
    return NODE_SHARED.get(rel) or NODE_SOURCE / rel


def engines_module_text(cfg):
    """web/engines.js: workspaces.json `engines` (source_naming.engine_registry) as the ES module the ST tabs import and
    jobs.py parses (its object literal is plain JSON)."""
    registry = source_naming.engine_registry(cfg["engines"], cfg["versions"])
    return ("// Generated from workflows/workspaces.json engines and versions by bin\\comfy-nodes.cmd: edit that, not this.\n"
            f"export default {json.dumps(registry, indent=2)};\n")


def sync_engines_module(cfg, dry_run=False):
    """Brings the repository's web/engines.js in line with workspaces.json before the node files are compared and
    installed; True when it was (or would be) rewritten."""
    return user_files.write_if_changed(ENGINES_MODULE, engines_module_text(cfg), dry_run)


def workspace_flag(cfg, ws, key):
    value = cfg["workspaces"][ws].get(key, False)
    if not isinstance(value, bool):
        raise ValueError(f"workspaces.{ws}.{key} must be true or false")
    return value


def comfy_dir(cfg, ws, root=None):
    return workspace_installs_root(cfg, ws, root) / ws / "ComfyUI"


def node_changes(cfg, ws, root=None):
    """[(relative file, 'new'|'update'|'remove')] that would bring the workspace's filename node in line with the repository."""
    target = comfy_dir(cfg, ws, root) / "custom_nodes" / NODE_PACKAGE
    out = []
    for rel in (*NODE_FILES, *NODE_SHARED):
        installed = target / rel
        if not installed.is_file():
            out.append((rel, "new"))
        elif installed.read_bytes() != node_file_source(rel).read_bytes():
            out.append((rel, "update"))
    out.extend((rel, "remove") for rel in RETIRED_NODE_FILES if (target / rel).is_file())
    return out


def as_format(wf, v2, hero):
    """The workflow in the workspace's root format: converted for v2 (when eligible), standard otherwise. Returns (workflow, changed).
    Nodes saved under the pre-SC13k type names are renamed first (v2_workflows.rename_old_nodes)."""
    renamed = bool(v2_workflows.rename_old_nodes(wf))
    try:
        if v2 and not v2_workflows.is_v2(wf):
            converted, _, _ = v2_workflows.convert(wf, hero=hero, layout=v2_layout(), arranged=v2_arrangements())
            return converted, True
        if not v2 and v2_workflows.is_v2(wf):
            return v2_workflows.revert(wf), True
    except v2_workflows.Skip:
        pass
    return wf, renamed


def standard_form(wf):
    """A standard-node copy for the _static mirror."""
    return as_format(wf, False, "")[0]


@functools.lru_cache(maxsize=1)
def v2_layout():
    path = v2_workflows.LAYOUT_TEMPLATE
    return v2_workflows.placement(json.loads(path.read_text(encoding="utf-8"))) if path.is_file() else None


@functools.lru_cache(maxsize=1)
def v2_arrangements():
    return v2_workflows.arrangements()


def keep_input(wf, current):
    """wf with current's input image (a rebuild replaces everything else); returns wf."""
    image = input_image(current)
    if image:
        set_input(wf, image)
    return wf


def refresh_values(wf, source, cfg, hero, available=None):
    """Deploy's in-place update of an existing workflow: prompts, prefix, size, seed and denoise; the V2 prefix fields follow the prefix."""
    patch_wf(wf, *get_values(source))
    align_size(wf, cfg, available)
    randomize_seed(wf)
    carry_denoise(wf, source)
    v2_workflows.sync_fields(wf, hero)
    v2_workflows.ensure_queue(wf)
    return wf


def empty_dirs(d, ignore=()):
    """Empty folders, deepest first; custom, hidden and reserved directories are protected."""
    ignore = set(ignore)
    out = []
    for folder in sorted((q for q in d.rglob("*") if q.is_dir()), key=lambda q: len(q.parts), reverse=True):
        parts = folder.relative_to(d).parts
        if parts[0].startswith((".", "_")) or any(part.casefold().startswith("zz_") for part in parts):
            continue
        if not any(f.is_file() and f not in ignore for f in folder.rglob("*")):
            out.append(folder)
    return out


def prune_empty_dirs(d, apply):
    """Remove the empty folders below d (only if apply); returns them. A folder with any file in it, even a non-workflow one, stays."""
    folders = empty_dirs(d)
    if apply:
        for folder in folders:
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
    return folders


def is_template(cfg, name):
    return fnmatch.fnmatch(name, cfg.get("stageTemplates", "ST?_*.json"))


def template_files(cfg):
    return {p.name: p for p in sorted((WF / "_templates").glob("*.json")) if is_template(cfg, p.name)}


TEMPLATE_DIR = "_templates"


def is_node_template(name):
    """A V2 or later stage template (`_V2`, `_V3`); it needs the ST nodes, so only "v2" workspaces receive it."""
    return re.search(r"_V[2-9]$", pathlib.Path(name).stem) is not None


def archived_templates(cfg):
    """Names of stage templates retired to workflows/_archive/templates; deploy removes their workspace copies."""
    return {p.name for p in (WF / "_archive" / "templates").glob("*.json") if is_template(cfg, p.name)}


def workspace_templates(cfg, ws, root=None):
    """({name: path} in the workspace's _templates folder, {name: path} for older copies elsewhere in it, e.g. the root)."""
    d = install_dir(cfg, ws, root)
    home = {p.name: p for p in sorted((d / TEMPLATE_DIR).glob("*.json")) if is_template(cfg, p.name)}
    strays = {n: p for n, p in install_files(cfg, ws, root).items() if is_template(cfg, n)}
    return home, strays


def same_bytes(a, b):
    return pathlib.Path(a).read_bytes().rstrip() == pathlib.Path(b).read_bytes().rstrip()


# ---------- routing: which workspace serves which hero ----------

def stage_classes():
    """{prompt folder: 'studio' | 'scene'} from data/art/_schema/stages.json."""
    s = json.loads((ROOT / "data/art/_schema/stages.json").read_text(encoding="utf-8"))
    return {folder: cls for cls, folders in s["classes"].items() for folder in folders}


def class_of(stage):
    return stage_classes().get(stage)


CLASS_PROBE = ("poses", "scene")  # one stage folder of each class, for routes that do not depend on a stage


def stage_ok(args, name_or_stage, is_stage=False):
    """True when a file (or stage folder) passes its stage-folder or stage-class filter."""
    stage = name_or_stage if is_stage else stage_of(name_or_stage)
    if not is_stage and getattr(args, "engine", None) in ENGINES and engine_of(name_or_stage) != args.engine:
        return False
    if not args.stage:
        return True
    return class_of(stage) == args.stage if args.stage in ("studio", "scene") else stage == args.stage


def route_stage(args):
    """The stage to route by, using a representative folder for a stage-class filter."""
    return dict(zip(("studio", "scene"), CLASS_PROBE)).get(args.stage, args.stage)


def home_workspaces(cfg, group, hero, stage=None):
    """The workspaces a hero's workflows live in (the "homes" rules). Every matching rule counts, so a sister's own workspace and the shared one can both hold her work.

    A rule may carry "class": "studio" or "scene"; it then applies only to stages of that class."""
    out = []
    for r in cfg.get("homes", []):
        if "groups" in r and group not in r["groups"]:
            continue
        if "heroes" in r and hero not in r["heroes"]:
            continue
        if "class" in r and (stage is None or class_of(stage) != r["class"]):
            continue
        out.append(r["workspace"].format(hero=hero))
    return out


def is_home(cfg, ws, group, hero, stage=None):
    stages = [stage] if stage else list(CLASS_PROBE)
    return any(ws in home_workspaces(cfg, group, hero, s) for s in stages)


def accepts(cfg, ws, group):
    """True when a workspace may take this set on request (its "accepts" list names the group, or "*" for any set)."""
    acc = cfg["workspaces"].get(ws, {}).get("accepts", [])
    return "*" in acc or group in acc


def holds(cfg, ws, group, hero, stage=None):
    """True when the workspace may hold this hero's workflows: it is a home for the set, or it accepts the set on request."""
    return is_home(cfg, ws, group, hero, stage) or accepts(cfg, ws, group)


def home_names(cfg, hero=None, group=None, stage=None):
    """Every home workspace of the (filtered) heroes and stage."""
    names = []
    stages = [stage] if stage else list(CLASS_PROBE)
    for h, g in hero_groups().items():
        if (hero and h.lower() != hero.lower()) or (group and g != group):
            continue
        for s in stages:
            for w in home_workspaces(cfg, g, h, s):
                if w not in names:
                    names.append(w)
    return names


def groups_without_home(cfg, hero=None, group=None, stage=None):
    """The sets (filtered) that have no home workspace: a configuration gap, not something to fall back from."""
    stages = [stage] if stage else list(CLASS_PROBE)
    return sorted({g for h, g in hero_groups().items() if not ((hero and h.lower() != hero.lower()) or (group and g != group))
                   and not any(home_workspaces(cfg, g, h, s) for s in stages)})


def refused_groups(cfg, ws, hero=None, group=None, stage=None):
    """The (filtered) sets a workspace is neither home for nor accepts; deploying them there would be a mistake."""
    stages = [stage] if stage else list(CLASS_PROBE)
    return sorted({g for h, g in hero_groups().items() if not ((hero and h.lower() != hero.lower()) or (group and g != group))
                   and not accepts(cfg, ws, g) and not any(is_home(cfg, ws, g, h, s) for s in stages)})


# ---------- files ----------

def hero_groups():
    """{hero: group} from prompts/<group>/<Hero>/."""
    return {hero: group for hero, (group, _division) in hero_homes().items()}


# Memo for one CLI command (see main): the source and prompt trees do not change while a command runs, but status and deploy
# would otherwise rescan them thousands of times. Direct callers (tests) get no memo and always read fresh.
_run_memo = None


def _memo(key, build):
    if _run_memo is None:
        return build()
    if key not in _run_memo:
        _run_memo[key] = build()
    return dict(_run_memo[key])


def hero_homes():
    """{hero: (group, division or None)} from prompts/<group>/[<division>/]<Hero>/; a division folder is one listed in data/art/_settings/groups.json."""
    return _memo(("hero_homes", PROMPTS), _scan_hero_homes)


def _scan_hero_homes():
    out = {}
    for g in sorted(PROMPTS.iterdir()):
        if g.is_dir() and not g.name.startswith(("_", ".")):
            divs = art_layout.divisions(g.name)
            for h in sorted(g.iterdir()):
                if not h.is_dir() or h.name.startswith(("_", ".")):
                    continue
                if h.name in divs:
                    for hh in sorted(h.iterdir()):
                        if hh.is_dir() and not hh.name.startswith(("_", ".")):
                            out[hh.name] = (g.name, h.name)
                else:
                    out[h.name] = (g.name, None)
    return out


def hero_dir(hero):
    """The folder of a hero below her group in the output tree: 'female/Seraphine' for a division group, 'Draknara' otherwise."""
    _group, division = hero_homes().get(hero, (None, None))
    return f"{division}/{hero}" if division else hero


STANDARD = source_naming.STANDARD  # the standard engine (workspaces.json engines.<key>.standard): the stored default every other engine copies
ENGINE_LABELS = sorted(source_naming.ENGINES.items(), key=lambda kv: -len(kv[1]))  # the name word of each engine, longest first
ENGINE_WORDS = "|".join(label for _engine, label in ENGINE_LABELS)


def engine_of(name):
    for engine, label in ENGINE_LABELS:
        if f"_{label}_" in name:
            return engine
    return STANDARD


def engine_phase_ok(cfg, engine, stage, hero=None):
    """True when an engine builds a stage (engines.<engine>.phases) and, if the engine lists heroes, for this hero.
    The standard engine, FireRed and MiniMax build every stage when unconfigured; any other engine is opt-in and builds only once configured."""
    engines = cfg.get("engines", {})
    if engine not in engines and engine not in (STANDARD, "firered", "minimax"):
        return False
    conf = engines.get(engine, {})
    phases, heroes = conf.get("phases"), conf.get("heroes")
    return (phases is None or stage in phases) and (hero is None or heroes is None or hero in heroes)


def engine_workspace_ok(cfg, engine, ws):
    """True when an engine's workflows may be deployed to a workspace (engines.<engine>.workspaces, when listed)."""
    allowed = cfg.get("engines", {}).get(engine, {}).get("workspaces")
    return allowed is None or ws in allowed


CHOICE_KEYS = ("pregenerate", "offer", "preselect")


def _choice_layers(cfg, ws, stage=None):
    """engineChoices layers, weakest first: top-level, its byStage, the workspace's, its byStage."""
    layers = []
    for conf in (cfg.get("engineChoices") or {}, cfg["workspaces"].get(ws, {}).get("engineChoices") or {}):
        layers += [conf, conf.get("byStage", {}).get(stage, {})] if stage else [conf]
    return layers


def engine_choices(cfg, ws, stage=None):
    """{pregenerate, offer, preselect} engine lists for a workspace and stage (engineChoices, top level and workspaces.<ws>).
    Each key takes its strongest setting (a workspace's byStage, then the workspace, then the top-level byStage, then the top level);
    unset, pregenerate is every engine, offer follows pregenerate and preselect follows offer."""
    layers = _choice_layers(cfg, ws, stage)
    picked = {key: next((list(layer[key]) for layer in reversed(layers) if key in layer), None) for key in CHOICE_KEYS}
    pregenerate = picked["pregenerate"] if picked["pregenerate"] is not None else list(ENGINES)
    offer = picked["offer"] if picked["offer"] is not None else pregenerate
    preselect = picked["preselect"] if picked["preselect"] is not None else offer
    return {"pregenerate": pregenerate, "offer": offer, "preselect": preselect}


def choice_stages_for(cfg, ws):
    """Stages with their own engineChoices entry for this workspace (top level or its own byStage)."""
    return sorted({stage for conf in (cfg.get("engineChoices") or {}, cfg["workspaces"].get(ws, {}).get("engineChoices") or {})
                   for stage in conf.get("byStage", {})})


def choice_stages(cfg):
    """Stages an engineChoices.byStage entry may name: every stage a workflow name maps to plus every configured engine phase."""
    return set(STAGE_WORDS.values()) | {"polish", "showcase", "final"} | {
        phase for conf in cfg.get("engines", {}).values() for phase in conf.get("phases", [])}


def validate_engine_choices(cfg):
    for engine, conf in cfg.get("engines", {}).items():
        models = conf.get("models")
        if models is not None and (not isinstance(models, list) or not models
                                   or not all(isinstance(m, str) and m.strip() for m in models)):
            raise ValueError(f"engines.{engine}.models: a list of model-name parts, e.g. [\"qwen_image_edit\"]")
    for ws in cfg["workspaces"]:
        where = f"engineChoices for {ws}"
        composable = composable_engines(cfg, ws)
        unknown = sorted(set(choice_stages_for(cfg, ws)) - choice_stages(cfg))
        if unknown:
            raise ValueError(f"{where}: unknown stage(s) in byStage: {', '.join(unknown)}")
        for stage in (None, *choice_stages_for(cfg, ws)):
            at = f"{where}, stage {stage}" if stage else where
            choices = engine_choices(cfg, ws, stage)
            for key, engines in choices.items():
                bad = sorted(set(engines) - set(ENGINES))
                if bad:
                    raise ValueError(f"{at}.{key}: unknown engine(s) {', '.join(bad)}")
            if STANDARD not in choices["pregenerate"]:
                raise ValueError(f"{at}: pregenerate must include {STANDARD} (the baseline's standard engine, versions)")
            extra = [e for e in choices["offer"] if e not in choices["pregenerate"] and e not in composable]
            if extra:
                raise ValueError(f"{at}: offers {', '.join(extra)} without pre-generating it, and {ws} cannot compose it at queue time "
                                 "(an image engine with a stage template, engines.<engine>.template)")
            extra = [e for e in choices["preselect"] if e not in choices["offer"]]
            if extra:
                raise ValueError(f"{at}: pre-selects {', '.join(extra)}, which it does not offer")


def composable_engines(cfg, ws):
    """Image engines a workspace's ST tabs may compose at queue time from its Qwen workflows (sovereign_territories_nodes/web/compose.js):
    those with one stage template (engines.<engine>.template). Templates go to every workspace, so composition is offered
    everywhere; engines.<engine>.workspaces limits only the pre-generated copies deploy installs."""
    return [e for e in IMAGE_ENGINES if e != STANDARD and cfg.get("engines", {}).get(e, {}).get("template")]


def compose_rules(cfg, ws):
    """{engine: what compose.js needs}: its name word, template stem and the generator's prompt rules (engine_prompt, set_turbo)."""
    out = {}
    for engine in composable_engines(cfg, ws):
        conf = cfg["engines"][engine]
        rule = {"label": ENGINES[engine], "template": pathlib.PurePosixPath(conf["template"]).stem}
        # The generator's prompt rules, for any engine that configures them (today only FireRed does).
        if "turbo" in conf:
            rule["turbo"] = conf["turbo"]
        rule.update({k: conf[k] for k in ("envFirst", "fx") if conf.get(k)})
        out[engine] = rule
    return out


def engine_models(cfg):
    """{engine: {label, models}} for every engine with models (engines.<engine>.models): how the ST tabs tell from its
    diffusion model which engine a hand-made workflow runs, so its output can name that engine."""
    return {engine: {"label": ENGINES.get(engine, engine), "models": conf["models"]}
            for engine, conf in cfg.get("engines", {}).items() if conf.get("models")}


def qwen_templates(cfg):
    """The Qwen stage templates by their stems (templates in workspaces.json): what ST Upgrade rebuilds a hand-made Qwen
    workflow on, chosen by its stage as workflow_template does; text is the text-to-image template whose V2 prefix and
    preview nodes ST Upgrade adds to a text workflow converted in place (SC16b)."""
    stem = lambda path: pathlib.PurePosixPath(path).stem  # noqa: E731
    templates = cfg.get("templates", {})
    out = {key: stem(templates[key]) for key in ("default", "poses", "text") if templates.get(key)}
    return {**out, "byStage": {stage: stem(path) for stage, path in templates.get("byStage", {}).items()}}


def engine_choices_doc(cfg, ws):
    """What the ST tabs and batch_queue.py read: offered and pre-selected engines by stage, the name words to find a workflow's stage,
    the rules to compose an offered engine's job where it has no pre-generated workflow, how to tell a workflow's engine and the
    Qwen stage templates ST Upgrade rebuilds on."""
    pick = lambda stage: {k: v for k, v in engine_choices(cfg, ws, stage).items() if k != "pregenerate"}  # noqa: E731
    return {"about": f"Generated by deploy from workflows/workspaces.json engineChoices (top level and workspaces.{ws}); edit that, not this.",
            "engineWords": [label for _engine, label in ENGINE_LABELS], "stageWords": STAGE_WORDS,
            "default": pick(None), "stages": {stage: pick(stage) for stage in choice_stages_for(cfg, ws)},
            "compose": compose_rules(cfg, ws), "engines": engine_models(cfg), "qwenTemplates": qwen_templates(cfg),
            "megapixels": standard_megapixels(workspace_cfg(cfg, ws))}


def publish_engine_choices(cfg, ws, root=None, dry_run=False):
    """Writes the workspace's engine choices for its ST tabs; True when the file was (or would be) new or changed."""
    path = user_files.user_dir(comfy_dir(cfg, ws, root)) / ENGINE_CHOICES_FILE
    return user_files.write_if_changed(path, json.dumps(engine_choices_doc(cfg, ws), indent=2) + "\n", dry_run)


@functools.cache
def slot_choices_text():
    """The published choices catalogue (tools/prompts/build_slot_choices.py build()), as written."""
    sys.path.insert(0, str(ROOT / "tools" / "prompts"))
    import build_slot_choices

    catalogue, _ = build_slot_choices.build()
    return json.dumps(catalogue, indent=2, ensure_ascii=False) + "\n"


def publish_slot_choices(cfg, ws, root=None, dry_run=False, text=None):
    """Writes the install's ST Adaptations catalogue; True when the file was (or would be) new or changed."""
    path = user_files.user_dir(comfy_dir(cfg, ws, root)) / SLOT_CHOICES_FILE
    return user_files.write_if_changed(path, text if text is not None else slot_choices_text(), dry_run)


def publish_workspace_name(cfg, ws, root=None, dry_run=False):
    """Writes the install's workspace name for the prefix node (SC13d); True when the file was (or would be) new or changed."""
    path = user_files.user_dir(comfy_dir(cfg, ws, root)) / WORKSPACE_FILE
    text = json.dumps({"about": "Written by comfy-nodes and deploy; the ST prefix node's default group (lower case, dashes).",
                       "workspace": ws}, indent=2) + "\n"
    return user_files.write_if_changed(path, text, dry_run)


def is_staged(name):
    """A staged scene takes a pre-staged outfit render; it is built and kept in the repo but only deployed on request."""
    return "_Scene_Staged_" in name


_SOURCE_INDEX = {}


def source_of(name):
    """The SourceName a generated workflow comes from (name with or without .json, any engine or flow), or None for custom
    and unknown workflows. Every placement (workspace, repo copies, assets) uses its source folders; only the render prefix adds a subsection."""
    key = str(SOURCES)
    if key not in _SOURCE_INDEX:
        flows = [flow_suffix(f) for f in load_cfg().get("flows", {})]
        index = {}
        for src in source_prompts():
            for engine in source_naming.ENGINES:
                workflow = src.workflow(engine)
                index[workflow] = src
                index.update({f"{workflow}_{f}": src for f in flows})
        _SOURCE_INDEX.clear()
        _SOURCE_INDEX[key] = index
    stem = name
    return _SOURCE_INDEX[key].get(stem[:-5] if stem.endswith(".json") else stem)


def source_sub(name):
    """A generated workflow's source folders below its hero (1_Alpha/1_Prime), or an empty path when it has no source."""
    src = source_of(name)
    return pathlib.Path(*src.dirs) if src else pathlib.Path()


def source_depth(name):
    """How many source folders a generated workflow's prefix has below its hero before any render variant, or None."""
    src = source_of(name)
    return len(src.dirs) if src else None


v2_workflows.source_depth = source_depth
v2_workflows.engine_words = lambda: {label.casefold() for label in source_naming.ENGINES.values()}


def workspace_subdir(ws, name):
    """Folder inside a workspace for a generated workflow: its source folders, with the hero first in a workspace that serves several
    heroes, then its engine's own folder (firered). Never a render subsection. Unknown workflows get an empty path."""
    src = source_of(name)
    if not src:
        return pathlib.Path()
    engine = source_naming.engine_dirs(engine_of(name))
    if ws in hero_groups():
        return pathlib.Path(*src.dirs, *engine)
    return pathlib.Path(src.install_dir, *engine)


def repo_path(cfg, group, hero, name):
    return WF / group / hero / name


def repo_files(cfg):
    """{name: (group, hero, path)} for every generated workflow (all engines) in workflows/<set>/<Hero>/."""
    out = {}
    if WF.is_dir():
        for g in sorted(WF.iterdir()):
            if not g.is_dir() or g.name.startswith(("_", ".")):
                continue
            for h in sorted(g.iterdir()):
                if h.is_dir():
                    for p in sorted(h.glob("*.json")):
                        out[p.name] = (g.name, h.name, p)
    return out


def duplicate_paths(paths):
    """Return all case-insensitive same-name physical copies without collapsing their roles or locations."""
    grouped = collections.defaultdict(list)
    for path in paths:
        grouped[path.name.casefold()].append(path)
    return {
        group[0].name: sorted(group)
        for group in grouped.values()
        if len(group) > 1
    }


def repo_duplicate_paths():
    """Physical duplicate basenames among generated repository workflows."""
    paths = []
    if WF.is_dir():
        for group in sorted(WF.iterdir()):
            if not group.is_dir() or group.name.startswith(("_", ".")):
                continue
            for hero in sorted(group.iterdir()):
                if hero.is_dir():
                    paths.extend(hero.glob("*.json"))
    return duplicate_paths(paths)


def hero_files(hero):
    g = hero_groups().get(hero)
    return sorted((WF / g / hero).glob("*.json")) if g else []


def iter_install_files(cfg, ws, root=None):
    """All indexed workspace workflows, including duplicate names."""
    d = install_dir(cfg, ws, root)
    if d.is_dir():
        for p in sorted(d.rglob("*.json")):
            rel = p.relative_to(d)
            if rel.parts[0].casefold() == "reference":
                continue
            if (custom_workflows.is_custom(rel) or any(part.startswith((".", "_")) for part in rel.parts)
                    or CAPTURED_NAME.search(p.name)):
                continue
            yield p


def install_duplicate_paths(cfg, ws, root=None):
    """Physical duplicate basenames among generated workspace workflows; zz_ customs remain a separate role, and V3 short
    names (stamped, keyed by path: v3_deploy) may repeat by design."""
    import v3_deploy  # it imports this module
    found = duplicate_paths(iter_install_files(cfg, ws, root))
    return duplicate_paths(p for paths in found.values() for p in paths if not v3_deploy.is_versioned(p))


def workspace_workflows(cfg, ws, root=None):
    """(name, path) for the indexed workspace workflows, then their _static mirror copies (which share names with the root)."""
    yield from install_files(cfg, ws, root).items()
    yield from static_files(install_dir(cfg, ws, root) / STATIC_DIR).items()


def install_files(cfg, ws, root=None):
    """{name: path} for the workflows saved in a workspace (found by file name, whatever folder they sit in)."""
    out = {}
    for p in iter_install_files(cfg, ws, root):
        out.setdefault(p.name, p)
    return out


def hero_of(name):
    prefix = name.split("_", 1)[0]
    return prefix if prefix in hero_groups() else None


STAGE_WORDS = {"Edit": "edit", "Scene": "scene", "Hair": "hair", "Motion": "motion", "Armor": "armor", "Clothing": "clothing", "Layer": "poses",
               "Head": "head", "View": "poses", "Video": "video", "Brand": "brand", "Card": "card", "Alpha": "alpha"}


def stage_of(name):
    """Prompt folder a workflow file belongs to: Hero_Qwen_Alpha_1_Prime -> alpha, Hero_Qwen_Scene_Glamour -> scene."""
    m = re.match(rf"^[^_]+_(?:{ENGINE_WORDS})_(.+?)(?:\.json)?$", name)
    if not m:
        return "other"
    parts = m.group(1).split("_")
    if parts[0] == "X":
        return "head" if len(parts) > 1 and parts[1] == "Head" else "poses"
    return STAGE_WORDS.get(parts[0], parts[0].lower())


def read_wf(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))


def write_wf(p, d):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        # Windows keeps an existing file's letter case when it is overwritten; rename it so the name matches its source exactly
        old = next((x for x in p.parent.iterdir() if x.name.lower() == p.name.lower() and x.name != p.name), None)
        if old is not None:
            old.rename(p)
    p.write_text(json.dumps(d, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")


def prompt_node(wf):
    """The subgraph instance that holds the positive/negative prompt widgets."""
    sg_ids = {s["id"] for s in wf.get("definitions", {}).get("subgraphs", [])}
    for n in wf.get("nodes", []):
        wv = n.get("widgets_values")
        if n.get("type") in sg_ids and isinstance(wv, list) and len(wv) >= 2 and isinstance(wv[0], str):
            return n
    return None


def node_of(wf, kind):
    for n in wf.get("nodes", []):
        if n.get("type") == kind:
            return n
    return None


def save_node(wf):
    """The node that names the output files: SaveImage for pictures, SaveVideo for animations."""
    return node_of(wf, "SaveImage") or node_of(wf, "SaveImageAdvanced") or node_of(wf, "SaveVideo")


def get_values(wf):
    n, s = prompt_node(wf), save_node(wf)
    if not n or not s:
        return None
    return n["widgets_values"][0], n["widgets_values"][1], s["widgets_values"][0]


def set_prefix(wf, prefix):
    """Set only the SaveImage prefix; return True if it changed."""
    s = save_node(wf)
    if not s or s["widgets_values"][0] == prefix:
        return False
    s["widgets_values"][0] = prefix
    if isinstance(s.get("widgets_values_named"), dict) and "filename_prefix" in s["widgets_values_named"]:
        s["widgets_values_named"]["filename_prefix"] = prefix
    return True


def patch_wf(wf, pos, neg, prefix):
    """Set the three in-graph values; return True if anything changed."""
    n, s = prompt_node(wf), save_node(wf)
    if not n or not s:
        raise ValueError("workflow has no prompt subgraph or save node")
    changed = False
    wv = n["widgets_values"]
    named = n.get("widgets_values_named")
    has_neg = not isinstance(named, dict) or "prompt_1" in named  # FireRed exposes only a positive prompt
    if wv[0] != pos or (has_neg and wv[1] != neg):
        changed = True
    wv[0] = pos
    if has_neg:
        wv[1] = neg
    if isinstance(named, dict):
        named["prompt"] = pos
        if has_neg:
            named["prompt_1"] = neg
    if s["widgets_values"][0] != prefix:
        changed = True
        s["widgets_values"][0] = prefix
        if isinstance(s.get("widgets_values_named"), dict) and "filename_prefix" in s["widgets_values_named"]:
            s["widgets_values_named"]["filename_prefix"] = prefix
    return changed


def set_size(wf, prompt_text):
    """Apply a 'Size: WxH' line from a generated prompt's header to the text-to-image latent; return True if it changed."""
    m = re.search(r"^Size: (\d+)x(\d+)", prompt_text, re.M)
    if not m:
        return False
    w, h = int(m.group(1)), int(m.group(2))
    changed = False
    for sg in wf.get("definitions", {}).get("subgraphs", []):
        for n in sg.get("nodes", []):
            if n.get("type") == "EmptySD3LatentImage" and n["widgets_values"][:2] != [w, h]:
                n["widgets_values"][0], n["widgets_values"][1] = w, h
                changed = True
    return changed


def randomize_seed(wf):
    """A generated workflow draws a new seed on every run (control_after_generate = randomize); Returns True if anything changed."""
    changed = False
    for node in subgraph_nodes(wf):
        if node.get("type") not in ("KSampler", "KSamplerAdvanced", "RandomNoise"):
            continue
        wv, named = node.get("widgets_values"), node.get("widgets_values_named")
        if isinstance(wv, list) and len(wv) > 1 and wv[1] in ("fixed", "increment", "decrement"):
            wv[1] = "randomize"
            changed = True
        if isinstance(named, dict) and named.get("control_after_generate") in ("fixed", "increment", "decrement"):
            named["control_after_generate"] = "randomize"
            changed = True
    return changed


def set_turbo(wf, on):
    """FireRed turbo = the Lightning LoRA, 8 steps and CFG 1; off = 40 steps and CFG 4. One boolean drives all three."""
    n = prompt_node(wf)
    if n and isinstance(n["widgets_values"][1], bool):
        n["widgets_values"][1] = on
        if isinstance(n.get("widgets_values_named"), dict):
            n["widgets_values_named"]["value"] = on
    for sg in wf.get("definitions", {}).get("subgraphs", []):
        for node in sg["nodes"]:
            if node["type"] == "PrimitiveBoolean":
                node["widgets_values"][0] = on


def video_format(prompt_text):
    m = re.search(r"^Format:\s*(\w+)", prompt_text, re.M)
    return m.group(1).lower() if m else None


def video_template(cfg, prompt_text):
    """The MiniMax master for a video prompt: its 'Format:' header picks one of engines.minimax.templates (reel = 9:16 for Facebook, match = the still's own shape)."""
    mm = cfg["engines"]["minimax"]
    fmt = video_format(prompt_text) or mm.get("format", "reel")
    if fmt not in mm["templates"]:
        sys.exit(f"Unknown video format '{fmt}'. Known: {list(mm['templates'])}")
    return mm["templates"][fmt]


def set_video(wf, prompt_text, engine_cfg):
    """Apply a video prompt's header (Length, Source image) and the engine's turbo setting to a MiniMax workflow; return the source image name.
    The canvas size is not set here: the template's own size nodes derive it from the still (a width or height that is wired is left alone)."""
    n = prompt_node(wf)
    named = n.get("widgets_values_named") or {}
    names = list(named)
    wired = {i["name"] for i in n.get("inputs", []) if i.get("link") is not None}
    def put(key, val):
        if key in named and key not in wired:
            n["widgets_values"][names.index(key)] = val
            named[key] = val
    size = re.search(r"^Size:\s*(\d+)x(\d+)", prompt_text, re.M)
    secs = re.search(r"^Length:\s*([\d.]+)", prompt_text, re.M)
    src = re.search(r"^Source image:\s*(\S+)", prompt_text, re.M)
    if size:
        put("width", int(size.group(1)))
        put("height", int(size.group(2)))
    if secs:
        put("value_1", float(secs.group(1)))
    put("value", bool(engine_cfg.get("turbo", True)))  # turbo = 8-step LoRA
    return src.group(1) if src and not src.group(1).startswith("(") else None


def standard_megapixels(cfg):
    """The 'megapixels' value that makes the edit templates' resize-to-total-pixels nodes keep the standard size (944x1104 = 0.993896). ComfyUI counts a megapixel as 1024 x 1024 pixels,
    so 1.0 is 1,048,576 pixels: at 1.0 a 944x1104 image came out 947x1107 (not a multiple of 16)."""
    w, h = cfg.get("standardSize") or DEFAULT_STANDARD_SIZE
    return round(w * h / (1024 * 1024), 6)


def size_nodes(wf):
    """The nodes inside a template's subgraph that rescale the incoming image to a total number of pixels (ImageScaleToTotalPixels, and ResizeImageMaskNode in 'scale total pixels' mode)
    when that number is not driven by another node. Left at 1 megapixel (1,048,576 pixels) they turn a 944x1104 image into 947x1107 (Flux.2 also wants multiples of 16)."""
    for node in subgraph_nodes(wf):
        linked = {i["name"] for i in node.get("inputs", []) if i.get("link") is not None}
        if node.get("type") == "ImageScaleToTotalPixels" and "megapixels" not in linked:
            yield node
        elif node.get("type") == "ResizeImageMaskNode" and node.get("widgets_values", [None])[0] == "scale total pixels" and "resize_type.megapixels" not in linked:
            yield node


def align_size(wf, cfg, available=None):
    """Point every such node at the standard size's megapixels (and a resolution step of 16 where the node has one), and the loader at its image in the
    standard size (see align_input). Returns True if anything changed."""
    mp, changed = standard_megapixels(cfg), bool(align_input(wf, cfg, available))
    for node in size_nodes(wf):
        wv, named = node["widgets_values"], node.get("widgets_values_named")
        pairs = [(1, "resize_type.megapixels", mp)] if node["type"] == "ResizeImageMaskNode" else [(1, "megapixels", mp), (2, "resolution_steps", max(wv[2], 16))]
        for idx, key, val in pairs:
            if wv[idx] != val:
                wv[idx] = val
                changed = True
            if isinstance(named, dict) and key in named and named[key] != val:
                named[key] = val
                changed = True
    return changed


def input_image(wf):
    n = v2_workflows.loader_node(wf)
    return n["widgets_values"][0] if n else None


SIZED_NAME = re.compile(r"_(\d+)x(\d+)(\.png)$", re.I)


def sized_name(name, size):
    """A standard-size image name in another size ('x_image_1_944x1104.png' -> 'x_image_1_1248x1664.png'); any other name comes back unchanged."""
    w, h = size
    return SIZED_NAME.sub(lambda m: f"_{w}x{h}{m[3]}", name) if isinstance(name, str) else name


def set_input(wf, image):
    loader = v2_workflows.loader_node(wf)
    if loader:
        loader["widgets_values"][0] = image
        if isinstance(loader.get("widgets_values_named"), dict) and "image" in loader["widgets_values_named"]:
            loader["widgets_values_named"]["image"] = image


def align_input(wf, cfg, available=None):
    """Point the loader at its image in cfg's standard size, so switching a size (and back) is only configuration. available(name), when given, must accept the new
    name, otherwise the loader is left alone (the image does not exist in that size yet). Returns (old, new) when it changed, else None."""
    old = input_image(wf) if isinstance(wf, dict) else None
    new = sized_name(old, cfg.get("standardSize") or DEFAULT_STANDARD_SIZE)
    if new == old or (available is not None and not available(new)):
        return None
    set_input(wf, new)
    return old, new


def input_availability(cfg, ws):
    """available(name) for align_input in one workspace: the image is in its input folder, or in its libraries at its standard size (sync-inputs copies it from there)."""
    folder, library = input_dir(cfg, ws), None

    def available(name):
        nonlocal library
        if (folder / name).is_file():
            return True
        if library is None:
            import workflow_images  # it imports this module
            library = set(workflow_images.library_index(cfg, ws))
        return pathlib.PurePosixPath(name).name in library
    return available


# ---------- prompts ----------

def split_prompt(text):
    m = re.search(r"\nprompt:\n\n(.*?)\n\n-{10,}\nnegative prompt:\n\n(.*?)\s*$", text, re.S)
    if not m:
        raise ValueError("not a generated prompt file (no prompt:/negative prompt: blocks)")
    return m.group(1).strip(), m.group(2).strip()


ENGINES = source_naming.ENGINES
IMAGE_ENGINES = tuple(e for e, conf in source_naming.REGISTRY["engines"].items() if not conf["video"])

def engine_prompt(cfg, item, pos):
    """The positive prompt an engine should get. FireRed can pull a scene's Environment up beside the fidelity paragraph
    and tell the model to replace the studio backdrop (envFirst), and adds a magic-effects instruction (fx) to every scene."""
    rule = cfg.get("engines", {}).get("firered", {}) if item.get("engine") == "firered" else None
    return engine_render.render(pos, rule, scene_naming.scene_of(item["stem"]))


def is_prime(item):
    """A source in 1_Alpha/1_Prime: the Prime and its pose variants."""
    return item["stage"] == "alpha" and list(item["dirs"][:2]) == ["1_Alpha", "1_Prime"]


def takes_photo(item):
    """A first shot, decided by its folder: 1_Alpha/1_Prime, or the original-photo base and neutral variants in 1_Alpha/2_Bare."""
    dirs = list(item["dirs"])
    return is_prime(item) or (item["stage"] == "alpha" and dirs[:2] == ["1_Alpha", "2_Bare"] and dirs[2:3] in (["base"], ["neutral"]))


flow_suffix = source_naming.flow_suffix


def flow_photo(cfg, flow, hero):
    """The image a flow feeds its Prime for a hero (workspaces.json flows.<flow>.photos), or None."""
    return cfg.get("flows", {}).get(flow, {}).get("photos", {}).get(hero)


_add_output_subsections = source_naming.add_output_subsections


def source_prompts():
    """{SourceName: prompt file} for every source under SOURCES."""
    return _memo(("source_prompts", SOURCES, PROMPTS), _scan_source_prompts)


def _scan_source_prompts():
    return {name: PROMPTS.joinpath(*pathlib.PurePosixPath(name.prompt_path).parts[1:]) for name in source_naming.scan(SOURCES).values()}


def prompt_index(cfg, engine=STANDARD):
    """One item per workflow an engine builds: every source whose generated prompt exists, named and placed by source_naming."""
    out = []
    for name, path in sorted(source_prompts().items(), key=lambda kv: kv[1].as_posix()):
        if not path.is_file():
            continue
        dirs = list(name.dirs)
        stagedir, family = art_layout.parse_dirs(dirs)
        if (stagedir == "video") != (engine == "minimax"):  # video prompts feed only the MiniMax engine
            continue
        workflow = name.workflow(engine)
        out.append({"path": path, "group": name.group, "hero": name.hero, "stage": stagedir, "family": family, "dirs": dirs,
                    "stem": name.prompt, "name": workflow, "prefix": "/".join([name.output_dir, *source_naming.engine_dirs(engine), workflow]),
                    "source": SOURCES / name.source_path})
    # a flow is a second way to run the Prime: the same prompt, another incoming image (workspaces.json flows). Its workflow sits beside the normal one and carries the flow's name
    for flow in cfg.get("flows", {}):
        suffix = flow_suffix(flow)
        for it in [i for i in out if takes_photo(i) and flow_photo(cfg, flow, i["hero"])]:
            out.append({**it, "stem": f"{it['stem']}_{suffix}", "name": f"{it['name']}_{suffix}", "prefix": f"{it['prefix']}_{suffix}", "flow": flow})
    return _add_output_subsections(out)


def engine_items(cfg, engine):
    """The prompt items an engine builds: its phases and, when it lists them, its heroes."""
    return [i for i in prompt_index(cfg, engine) if engine_phase_ok(cfg, engine, i["stage"], i["hero"])]


def standard_twin(name):
    """The standard engine's workflow name for any engine's workflow name: Female_Ideogram_Edit_Cleanup -> Female_Qwen_Edit_Cleanup."""
    return re.sub(rf"^([^_]+)_(?:{ENGINE_WORDS})_", rf"\1_{ENGINES[STANDARD]}_", name, count=1)


def flow_index(cfg):
    """{workflow name (without .json): flow} for every flow workflow."""
    return {i["name"]: i["flow"] for engine in IMAGE_ENGINES for i in engine_items(cfg, engine) if i.get("flow")}


# ---------- input images ----------

def placeholder_input(hero, bare_heroes=None):
    """A downstream placeholder: Alpha 2 Bare when available, otherwise Alpha 1 Prime."""
    stage = "Alpha_2_Bare" if bare_heroes and hero in bare_heroes else "Alpha_1_Prime"
    return f"{hero}_{ENGINES[STANDARD]}_{stage}_00001_.png"


def has_bare_source(stage, family):
    return stage == "alpha" and art_layout.dirs_for(stage, family or [])[:2] == ["1_Alpha", "2_Bare"]


def input_role(cfg, hero, stage, family):
    """The default is the source photo for first shots, otherwise a placeholder; explicit image assignments are not tracked."""
    if isinstance(cfg.get("inputs", {}).get(hero), str):
        return None
    dirs = art_layout.dirs_for(stage, family or [])
    return "photo" if takes_photo({"stage": stage, "dirs": dirs}) else "placeholder"


def default_input(cfg, hero, stage, family, bare_heroes=None):
    """An explicit image assignment wins; otherwise use the photo for first shots and one shared downstream placeholder."""
    conf = cfg.get("inputs", {}).get(hero)
    if isinstance(conf, str):
        return conf
    role = input_role(cfg, hero, stage, family)
    if role == "photo":
        return cfg.get("photos", {}).get(hero) or placeholder_input(hero, bare_heroes)
    return placeholder_input(hero, bare_heroes)


def denoise_for(cfg, prompt_text):
    """The generated workflow's denoise: the prompt header's 'Denoise ~0.5-0.7.' line (template default or card override) at the end cfg
    denoise.pick names (high by default), or cfg denoise.default when the header states none. None when cfg sets no denoise rule."""
    rule = cfg.get("denoise")
    if not rule:
        return None
    m = re.search(r"Denoise ~?(\d(?:\.\d+)?)(?:-(\d(?:\.\d+)?))?", prompt_text.split("\nprompt:", 1)[0])
    if not m:
        return rule.get("default")
    lo = float(m.group(1))
    hi = float(m.group(2) or lo)
    return {"low": lo, "mid": round((lo + hi) / 2, 2)}.get(rule.get("pick", "high"), hi)


def denoise_index(node):
    """Position of the denoise value in the node's widgets_values. widgets_values_named may be stored in a different key order (for example
    sorted), so use its order only when it agrees with the values; otherwise the single numeric value equal to the named denoise. None if unsure."""
    named = node.get("widgets_values_named")
    values = node.get("widgets_values")
    if not isinstance(named, dict) or "denoise" not in named or not isinstance(values, list):
        return None
    keys = list(named)
    if len(keys) == len(values) and all(values[i] == named[k] for i, k in enumerate(keys)):
        return keys.index("denoise")
    hits = [i for i, v in enumerate(values) if isinstance(v, (int, float)) and not isinstance(v, bool) and v == named["denoise"]]
    return hits[0] if len(hits) == 1 else None


SAMPLERS = ("KSampler", "KSamplerAdvanced", "SamplerCustom", "SamplerCustomAdvanced")


def starts_from_blank(wf):
    """True when every sampler in the workflow's subgraphs starts from a generated latent rather than a VAE-encoded image
    (Qwen Image 2.1 sees the photo only as a reference). Partial denoise on such a latent leaves noise on a blank canvas."""
    found = False
    for sg in wf.get("definitions", {}).get("subgraphs", []):
        nodes = {n["id"]: n for n in sg.get("nodes", [])}
        links = {l["id"]: l for l in sg.get("links", []) if isinstance(l, dict)}

        def encoded(node, depth=0):
            if node["type"] == "VAEEncode":
                return True
            return depth < 8 and any(
                encoded(nodes[links[i["link"]]["origin_id"]], depth + 1)
                for i in node.get("inputs", [])
                if i.get("type") == "LATENT" and i.get("link") in links and links[i["link"]]["origin_id"] in nodes)

        for n in sg.get("nodes", []):
            if n["type"] in SAMPLERS:
                found = True
                if encoded(n):
                    return False
    return found


def set_denoise(wf, value):
    """Set the denoise widget the template exposes on the outer subgraph node; return True if it changed. A sampler that starts
    from a blank latent always takes 1, whatever the prompt header asks for."""
    n = prompt_node(wf)
    idx = denoise_index(n) if n else None
    if idx is None:
        return False
    if starts_from_blank(wf):
        value = 1
    named = n["widgets_values_named"]
    if named["denoise"] == value and n["widgets_values"][idx] == value:
        return False
    named["denoise"] = n["widgets_values"][idx] = value
    return True


def get_denoise(wf):
    n = prompt_node(wf)
    named = n.get("widgets_values_named") if n else None
    return named.get("denoise") if isinstance(named, dict) else None


def carry_denoise(wf, source):
    """Give a workspace copy the generated workflow's denoise; return True if it changed."""
    value = get_denoise(source)
    return value is not None and set_denoise(wf, value)


def input_index(cfg):
    """{workflow name: (hero, stage, family)} for every image workflow the prompts define."""
    out = {}
    for engine in IMAGE_ENGINES:
        for it in engine_items(cfg, engine):
            out[it["name"]] = (it["hero"], it["stage"], it["family"])
    return out


# ---------- selection ----------

def pick_targets(cfg, args, default):
    """Workspaces to act on: -w names, else the templates workspaces (--templates), else the home workspace(s) of the selected heroes.

    A set with no home workspace stops the command: there is no fallback workspace, so a missing home can never turn into a silent deploy somewhere else.
    With -w, the workspace must be home for the selected sets or accept them (deploy refuses it otherwise)."""
    ws = cfg["workspaces"]
    if args.workspace:
        bad = [n for n in args.workspace if n not in ws]
        if bad:
            sys.exit(f"Unknown workspace(s): {bad}. Known: {list(ws)}")
        return list(args.workspace)
    if default == "all":
        return list(ws)
    if getattr(args, "templates", False):
        return template_workspaces(cfg)
    stage = route_stage(args)
    missing = groups_without_home(cfg, args.hero, args.group, stage)
    if missing:
        sys.exit(f"No workspace is home for: {', '.join(missing)}. Add a rule under homes in workflows/workspaces.json (and create the workspace) or narrow the filter with --hero/--group.")
    names = home_names(cfg, args.hero, args.group, stage)
    if not names:
        sys.exit("No home workspace is configured for the selected heroes (homes in workflows/workspaces.json).")
    unknown = [n for n in names if n not in ws]
    for n in unknown:
        print(f"note: '{n}' is a home workspace but is not listed under workspaces in workflows/workspaces.json")
    return [n for n in names if n in ws]


def name_matches(pattern, text):
    """--match is a case-insensitive substring; with a ^ or $ in it, it is a regex (Hero_FireRed_Alpha_1_Prime$ picks only the Prime)."""
    text = text[:-5] if text.endswith(".json") else text
    if "^" in pattern or "$" in pattern:
        return re.search(pattern, text, re.I) is not None
    return pattern.lower() in text.lower()


def selected(cfg, ws, args, repo, home_only=False):
    """Repo files a workspace should hold, after the filters. With home_only, only the sets the workspace is home for (what status compares); otherwise also the sets it accepts."""
    out = {}
    for name, (group, hero, p) in repo.items():
        if not (is_home(cfg, ws, group, hero, stage_of(name)) if home_only else holds(cfg, ws, group, hero, stage_of(name))):
            continue
        if not engine_workspace_ok(cfg, engine_of(name), ws):
            continue
        if engine_of(name) not in engine_choices(cfg, ws, stage_of(name))["pregenerate"]:
            continue
        if args.hero and hero.lower() != args.hero.lower():
            continue
        if args.group and group != args.group:
            continue
        if not stage_ok(args, name):
            continue
        if args.match and not name_matches(args.match, name):
            continue
        out[name] = (group, hero, p)
    return out


def classify(repo_p, inst_p):
    try:
        rv = get_values(read_wf(repo_p))
        iv = get_values(read_wf(inst_p))
    except (ValueError, AttributeError):  # an emptied file reads as JSON null
        return "unreadable"
    if rv is None or iv is None:
        return "unreadable"
    return "aligned" if rv == iv else "stale"


# ---------- commands ----------

def same_workflow(a, b):
    """Same graph, whatever the formatting: ComfyUI re-saves files with its own spacing."""
    return read_wf(a) == read_wf(b)


def lint(cfg, repo):
    idx = {i["stem"]: i for i in prompt_index(cfg)}
    out = []
    for name, (group, hero, p) in repo.items():
        try:
            wf = read_wf(p)
        except ValueError:
            out.append(f"{hero}/{name}: unreadable json")
            continue
        vals = get_values(wf)
        if not vals:
            continue
        pos, neg, prefix = vals
        stem = name[:-5]
        if prefix.rsplit("/", 1)[-1] != stem:
            out.append(f"{hero}/{name}: prefix ends in '{prefix.rsplit('/', 1)[-1]}', expected '{stem}'")
        m = re.match(rf"^(.+?)_(?:{ENGINE_WORDS})_(.+)$", stem)
        item = idx.get(f"{m.group(1)}_{m.group(2)}") if m else None
        if not item:
            continue
        try:
            ppos, pneg = split_prompt(item["path"].read_text(encoding="utf-8"))
            ppos = engine_prompt(cfg, {**item, "engine": engine_of(name)}, ppos)
        except ValueError:
            continue
        if pos.strip() != ppos or (engine_of(name) == STANDARD and neg.strip() != pneg):
            out.append(f"{hero}/{name}: prompt is out of date (make --match {item['stem']})")
    return out


def status_overview(cfg, args, repo):
    print(f"installs root: {args.root or cfg['installsRoot']}")
    print(f"stage templates workspace(s): {', '.join(template_workspaces(cfg)) or '-'}")
    print("workspaces:")
    selected_workspaces = set(args.workspace or cfg["workspaces"])
    for ws, info in cfg["workspaces"].items():
        if ws not in selected_workspaces:
            continue
        found = "found" if install_exists(cfg, ws, args.root) else "MISSING"
        flags = ",".join(k for k in ("templates",) if info.get(k))
        home = sum(1 for n, (g, h, _p) in repo.items()
                   if is_home(cfg, ws, g, h, stage_of(n)))
        accepted = info.get("accepts", [])
        takes = "any set" if "*" in accepted else ", ".join(accepted) if accepted else "-"
        print(f"  {ws:22} {info['status']:9} install={found:7} home for {home:4} workflows  "
              f"accepts: {takes:40} {flags:16} {info['role']}")
    print("sets (repo):")
    groups = sorted({group for group, _hero, _path in repo.values()})
    for group in groups:
        if args.group and group != args.group:
            continue
        for hero in sorted({h for g, h, _p in repo.values() if g == group}):
            if args.hero and hero.lower() != args.hero.lower():
                continue
            stages = collections.Counter(
                stage_of(name) for name, (g, h, _p) in repo.items()
                if g == group and h == hero and stage_ok(args, name)
            )
            if not stages:
                continue
            studio = home_workspaces(cfg, group, hero, "poses")
            scene = home_workspaces(cfg, group, hero, "scene")
            home = (",".join(studio) or "-") if studio == scene else (
                f"studio {','.join(studio) or '-'} / scene {','.join(scene) or '-'}"
            )
            print(f"  {group}/{hero:12} {sum(stages.values()):3}  home: {home}   "
                  + ", ".join(f"{stage} {count}" for stage, count in sorted(stages.items())))


def cmd_status(args):
    if args.backup:
        if not args.workspace or len(args.workspace) != 1:
            sys.exit("status --backup RUN requires exactly one --workspace.")
        return cmd_backup_check(argparse.Namespace(
            workspace=args.workspace[0], run=args.backup, root=args.root
        ))
    cfg = load_cfg()
    repo = repo_files(cfg)
    status_overview(cfg, args, repo)
    repo_duplicates = repo_duplicate_paths()
    check_failed = False
    if repo_duplicates:
        print("repository generated-name duplicates:")
        for name, paths in sorted(repo_duplicates.items(), key=lambda item: item[0].casefold()):
            print(f"  {name}: " + ", ".join(p.relative_to(WF).as_posix() for p in paths))
            found = repo.get(name)
            if args.check and found and (not args.hero or found[1].lower() == args.hero.lower()) \
                    and (not args.group or found[0] == args.group) and stage_ok(args, name):
                check_failed = True
    groups = hero_groups()
    for ws in pick_targets(cfg, args, "all"):
        if not install_exists(cfg, ws, args.root):
            active = cfg["workspaces"][ws].get("status") == "active"
            print(f"{ws}: workspace not found under {workspace_installs_root(cfg, ws, args.root)}"
                  + ("" if active else f" (status '{cfg['workspaces'][ws].get('status')}'; not checked until active)"))
            check_failed = check_failed or (args.check and active)
            continue
        info = cfg["workspaces"][ws]
        inst = install_files(cfg, ws, args.root)
        duplicate_installs = install_duplicate_paths(cfg, ws, args.root)
        rows = collections.defaultdict(list)
        for name, (g, h, p) in selected(cfg, ws, args, repo, home_only=True).items():
            if name not in inst:
                rows["staged" if is_staged(name) else "missing"].append(name)
            else:
                rows[classify(p, inst[name])].append(name)
        for name, path in inst.items():
            h = hero_of(name)
            if not h or (args.hero and h.lower() != args.hero.lower()) or (args.group and groups[h] != args.group):
                continue
            if not holds(cfg, ws, groups[h], h, stage_of(name)):
                rows["unrouted"].append(name)
            elif name in repo:
                if not is_home(cfg, ws, groups[h], h, stage_of(name)):
                    rows["published"].append(name)
            elif path.parent != install_dir(cfg, ws, args.root):
                rows["install-only"].append(name)
        workflow_root = install_dir(cfg, ws, args.root)
        have = custom_workflows.files(custom_workflows.root_of(workflow_root))
        saved = custom_workflows.files(custom_store(ws))
        custom_basenames = collections.defaultdict(list)
        for rel, path in have.items():
            state = "custom-new" if rel not in saved else "custom" if same_workflow(saved[rel], path) else "custom-changed"
            rows[state].append(rel)
            custom_basenames[path.name.casefold()].append(rel)
        for rel in saved.keys() - have.keys():
            rows["custom-repo-only"].append(rel)
        for name, paths in duplicate_installs.items():
            if args.hero and (hero_of(name) or "").lower() != args.hero.lower():
                continue
            if args.group and (groups.get(hero_of(name)) != args.group):
                continue
            if not stage_ok(args, name):
                continue
            rows["duplicate-generated"].append(name)
        for name, (group, hero, _path) in repo.items():
            if args.hero and hero.lower() != args.hero.lower():
                continue
            if args.group and group != args.group:
                continue
            if not stage_ok(args, name):
                continue
            if name.casefold() in custom_basenames:
                rows["same-basename-different-role"].append(name)
        kinds = ("aligned", "stale", "missing", "install-only", "published", "unrouted", "custom",
                 "custom-new", "custom-changed", "custom-repo-only", "staged", "unreadable",
                 "duplicate-generated", "same-basename-different-role")
        counts = ", ".join(f"{len(rows[k])} {k}" for k in kinds
                           if rows[k] or k in ("aligned", "stale", "missing", "install-only"))
        print(f"{ws} [{info['status']}]: {counts}")
        v2, static = workspace_flag(cfg, ws, "v2"), workspace_flag(cfg, ws, "static")
        mirror = static_files(workflow_root / STATIC_DIR)
        if v2 or static or mirror:
            root_names = {n for n in inst if not is_hand_made(cfg, ws, inst[n], args.root)}
            print(f"  {'v2' if v2 else 'standard'} root; _static mirror: {len(mirror)} file(s), "
                  f"{len(root_names - set(mirror)) if static else 0} root workflow(s) without a twin"
                  + ("" if static else " (static is off; deploy removes the mirror)" if mirror else "")
                  + (f"; filename node needs {len(node_changes(cfg, ws, args.root))} file(s): comfy-nodes.cmd"
                     if v2 and node_changes(cfg, ws, args.root) else ""))
        hints = {
            "stale": "deploy", "missing": "deploy",
            "install-only": "save under _custom/<Kind> and pull to keep; deploy may retire obsolete generated names",
            "published": "temporary copy; deploy --all -w removes it when finished",
            "unrouted": "neither home nor accepted; review before deploy --all",
            "custom-new": "pull saves every _custom folder without renaming",
            "custom-changed": "pull saves workspace edits",
            "custom-repo-only": "deploy --include custom restores; pull mirrors the workspace deletion",
        }
        for kind, names in rows.items():
            if kind == "duplicate-generated":
                for name in sorted(set(names), key=str.casefold):
                    paths = duplicate_installs[name]
                    print(f"    duplicate-generated ({name}): "
                          + ", ".join(p.relative_to(workflow_root).as_posix() for p in paths))
                continue
            if kind == "same-basename-different-role":
                for name in sorted(set(names), key=str.casefold):
                    generated = sorted(
                        p.relative_to(workflow_root).as_posix()
                        for p in iter_install_files(cfg, ws, args.root)
                        if p.name.casefold() == name.casefold()
                    )
                    customs = sorted(custom_basenames[name.casefold()])
                    print(f"    same basename, distinct roles ({name}): generated [{', '.join(generated) or 'not installed'}]; "
                          f"custom [{', '.join(customs)}]")
                continue
            if kind in hints and names and (args.verbose or len(names) <= 5):
                print(f"    {kind} ({hints[kind]}): " + ", ".join(sorted(names)))
        if args.check and any(rows[k] for k in ("stale", "missing", "unreadable", "duplicate-generated")):
            check_failed = True
        flagged = [c for c in input_choices(cfg, [ws], args.root, args.hero) if c["state"] != "same"]
        if flagged:
            print("    inputs-changed (photo settings or workspace-local choices): "
                  + ", ".join(f"{c['hero']} {c['role']} ({c['state']})" for c in flagged))
        if args.templates:
            home, strays = workspace_templates(cfg, ws, args.root)
            tpl, itpl = template_files(cfg), {**strays, **home}
            st = collections.Counter("missing" if n not in itpl else ("aligned" if same_bytes(p, itpl[n]) else "differs") for n, p in tpl.items())
            extra = [n for n in itpl if n not in tpl]
            print(f"    stage templates: {st['aligned']} aligned, {st['differs']} differ, {st['missing']} missing, {len(extra)} only in workspace"
                  + (f", {len(strays)} outside {TEMPLATE_DIR} (deploy --templates moves them)" if strays else ""))
    if args.lint:
        lint_lines = lint(cfg, repo)
        for line in lint_lines:
            print("    lint: " + line)
        if args.check and lint_lines:
            check_failed = True
    if check_failed:
        sys.exit("status check failed: inspect the reported missing, stale, unreadable, duplicate or linted workflows.")


def record_backup_receipt(cfg, stamp, src, destination, backup_root=None, sha256=None):
    storage_root_base = work_root(cfg)
    if backup_root is None:
        backup_root = storage_root(cfg, "backup")
    run_root = backup_root / stamp
    receipt_path = run_root / "storage-configuration-receipt.json"
    storage_receipt = storage_configuration_receipt(
        cfg, storage_root_base, {
            "comfyWorkflowBackupRoot": backup_root,
            "comfyWorkflowBackupRun": run_root,
        }
    )
    receipt = {
        "schemaVersion": 1,
        "storageConfigurationReceipt": storage_receipt,
        "backups": [],
    }
    if receipt_path.exists():
        existing = json.loads(receipt_path.read_text(encoding="utf-8"))
        backups = existing.get("backups")
        if (
            existing.get("storageConfigurationReceipt") != storage_receipt
            or not isinstance(backups, list)
        ):
            raise ValueError(f"backup run has an invalid or changed storage receipt: {run_root}")
        receipt["backups"] = backups
    backup_entry = {
        "source": str(pathlib.Path(src).resolve()),
        "backupPath": str(pathlib.Path(destination).resolve()),
    }
    if sha256 is not None:
        backup_entry["sha256"] = sha256
    if backup_entry not in receipt["backups"]:
        receipt["backups"].append(backup_entry)
    with temporary_storage.staging_directory(run_root, ".backup-receipt-") as stage:
        staged_receipt = stage / receipt_path.name
        staged_receipt.write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        replace_with_retry(staged_receipt, receipt_path)


def replace_with_retry(src, dst, attempts=8, delay=0.05):
    # Windows denies replacing a file another process (scanner/indexer) briefly holds open.
    for attempt in range(attempts):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            if attempt == attempts - 1:
                raise
            time.sleep(delay * 2 ** attempt)


def backup(cfg, stamp, ws, src, root=None):
    """Back up a workspace workflow into that workspace's own store (<install>/.sovereign/workflow-backups/<run>/); the library's _backup is not for workflows."""
    workspace_backup(cfg, stamp, workspace_backup_root(cfg, ws, root), install_dir(cfg, ws, root), src)


BACKUP_KEEP_DAYS = 7
BACKUP_RUN = re.compile(r"^(\d{8}-\d{6})(?:-\d{6})?$")


def backup_run_time(name):
    found = BACKUP_RUN.match(name)
    return datetime.datetime.strptime(found.group(1), "%Y%m%d-%H%M%S") if found else None


def backup_prune_plan(backup_root, now, keep_days):
    """(delete, keep): dated run folders older than keep_days except the newest run; everything else is kept."""
    runs = sorted((p for p in backup_root.iterdir() if p.is_dir() and backup_run_time(p.name)), key=lambda p: p.name)
    cutoff = now - datetime.timedelta(days=keep_days)
    delete = [p for p in runs[:-1] if backup_run_time(p.name) < cutoff and not is_reparse_point(p)]
    return delete, [p for p in runs if p not in delete]


def start_backup_run(root, stamp):
    """Prune the workspace's runs older than BACKUP_KEEP_DAYS (keeping its newest), then create this run's folder, so backups never pile up unnoticed."""
    if root.is_dir():
        delete, _ = backup_prune_plan(root, datetime.datetime.now(), BACKUP_KEEP_DAYS)
        for path in delete:
            shutil.rmtree(path)
        if delete:
            print(f"  pruned   {len(delete)} backup run(s) older than {BACKUP_KEEP_DAYS} days from {root}")
    (root / stamp).mkdir(parents=True, exist_ok=False)


def workspace_backup_root(cfg, ws, root=None):
    if pathlib.PurePath(ws).name != ws or ws in (".", ".."):
        raise ValueError(f"workspace name must be a single folder name: {ws}")
    installs = workspace_installs_root(cfg, ws, root)
    if is_reparse_point(installs):
        raise ValueError(f"install root cannot be a junction or reparse point: {installs}")
    result = _resolve_storage_root(installs / ws, "backup", ".sovereign/workflow-backups")
    workflow_root = install_dir(cfg, ws, root).resolve()
    if any(_roots_overlap(result, other.resolve()) for other in (
        workflow_root, production_root(cfg), sandbox_work_root(cfg)
    )):
        raise ValueError(f"workspace backup root overlaps a protected root: {result}")
    return result


def extended_path(path):
    """Use an extended Windows path so a deep backup copy can exceed MAX_PATH (260) without the LongPathsEnabled policy."""
    path = pathlib.Path(path).resolve()
    value = str(path)
    if os.name != "nt" or value.startswith("\\\\?\\"):
        return path
    if value.startswith("\\\\"):
        return pathlib.Path("\\\\?\\UNC\\" + value[2:])
    return pathlib.Path("\\\\?\\" + value)


def workspace_backup(cfg, stamp, root, workflow_root, src):
    relative = src.relative_to(workflow_root)
    current = workflow_root
    for part in ("", *relative.parts):
        current /= part
        if is_reparse_point(current):
            raise ValueError(f"workspace source crosses a junction or reparse point: {current}")
    target = root / stamp / relative
    if not (root / stamp).exists():
        start_backup_run(root, stamp)
    current = root
    for part in (pathlib.Path(stamp) / relative).parts:
        current /= part
        if is_reparse_point(current):
            raise ValueError(f"workspace backup cannot cross a junction or reparse point: {current}")
    written = extended_path(target)
    written.parent.mkdir(parents=True, exist_ok=True)
    with src.open("rb") as source:
        with written.open("xb") as destination:
            try:
                shutil.copyfileobj(source, destination)
            except OSError:
                destination.close()
                written.unlink()
                raise
    shutil.copystat(src, written)
    with src.open("rb") as source, written.open("rb") as saved:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
        if hashlib.file_digest(saved, "sha256").hexdigest() != digest:
            raise ValueError(f"workspace backup differs from source: {src}")
    record_backup_receipt(cfg, stamp, src, target, backup_root=root, sha256=digest)


def cmd_backup_check(args):
    cfg = load_cfg()
    if args.workspace not in cfg["workspaces"]:
        raise ValueError(f"unknown workspace: {args.workspace}")
    if not re.fullmatch(r"\d{8}-\d{6}-\d{6}", args.run):
        raise ValueError("invalid workspace backup run identifier")
    root = workspace_backup_root(cfg, args.workspace, args.root)
    run = root / args.run
    receipt_path = run / "storage-configuration-receipt.json"
    if is_reparse_point(run) or is_reparse_point(receipt_path):
        raise ValueError(f"workspace backup receipt crosses a reparse point: {receipt_path}")
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    paths = receipt.get("storageConfigurationReceipt", {}).get("resolvedPaths", {})
    if (paths.get("comfyWorkflowBackupRoot") != str(root)
            or paths.get("comfyWorkflowBackupRun") != str(run)):
        raise ValueError(f"workspace backup receipt does not match its location: {receipt_path}")
    entries = receipt.get("backups")
    if not isinstance(entries, list) or not entries:
        raise ValueError(f"workspace backup receipt has no entries: {receipt_path}")
    seen = set()
    workflow_root = install_dir(cfg, args.workspace, args.root)
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError(f"invalid workspace backup entry: {receipt_path}")
        path = pathlib.Path(entry.get("backupPath", ""))
        digest = entry.get("sha256")
        try:
            relative = path.relative_to(run)
        except ValueError as exc:
            raise ValueError(f"backup path outside run: {path}") from exc
        if not relative.parts or ".." in relative.parts or path in seen:
            raise ValueError(f"invalid or duplicate backup path: {path}")
        if entry.get("source") != str((workflow_root / relative).resolve()):
            raise ValueError(f"backup source does not match its workspace path: {path}")
        seen.add(path)
        current = run
        for part in relative.parts:
            current /= part
            if is_reparse_point(current):
                raise ValueError(f"workspace backup crosses a reparse point: {current}")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"invalid backup digest: {path}")
        with path.open("rb") as saved:
            if hashlib.file_digest(saved, "sha256").hexdigest() != digest:
                raise ValueError(f"workspace backup hash mismatch: {path}")
    print(f"{args.workspace}: verified {len(entries)} workspace backup(s) in {run}")


def in_scope(args, name, group, hero):
    """True when a workspace file falls inside the deploy filters."""
    return ((not args.hero or hero.lower() == args.hero.lower()) and (not args.group or group == args.group)
            and stage_ok(args, name) and (not args.match or name_matches(args.match, name)))


def same_place(p, want):
    """True when want is p itself, apart from letter case (a case-only rename on a case-insensitive disk)."""
    return p.parent == want.parent and p.name.lower() == want.name.lower()


def reconcile(cfg, ws, args, repo, whole):
    """Plan what deploy straightens out in one workspace, within its filters: (path, new path) moves into the standard folders, and
    (path, why) removals. A removal is a generated-named workflow no source defines any more or, for a whole-workspace deploy, a copy of a
    set the workspace is not home for once every home holds an identical copy. Root-level, zz_/hand-made, template and excluded files are never removed."""
    d = install_dir(cfg, ws, args.root)
    groups = hero_groups()
    moves, removals, kept, targets, cache = [], [], collections.defaultdict(list), set(), {}
    by_lower = {n.lower(): n for n in repo}

    def files_of(w):
        if w not in cache:
            cache[w] = install_files(cfg, w, args.root) if workspace_ready(cfg, w, args.root)[0] else None
        return cache[w]

    for p in iter_install_files(cfg, ws, args.root):
        rel = p.relative_to(d)
        name = p.name if p.name in repo else by_lower.get(p.name.lower(), p.name)  # an old letter case is the same workflow
        if is_template(cfg, name):
            continue
        want = None
        if is_hand_made(cfg, ws, p, args.root):
            continue  # a generated name inside a zz_ folder is yours; never moved or removed
        elif name in repo:
            g, h, _ = repo[name]
            if not in_scope(args, name, g, h):
                continue
            stage = stage_of(name)
            if whole and not is_home(cfg, ws, g, h, stage):
                dests = [w for w in home_workspaces(cfg, g, h, stage) if w != ws]
                why = None if dests else "no home workspace is configured for it"
                for w in dests:
                    held = files_of(w)
                    why = (f"{w} is not an active workspace with an install yet" if held is None else
                           f"not delivered to {w} yet" if name not in held else
                           None if same_workflow(p, held[name]) else f"differs from the copy in {w} (edited?)")
                    if why:
                        break
                if why:
                    kept[why].append(name)
                else:
                    removals.append((p, f"held by {', '.join(dests)}"))
                continue
            sub = pathlib.Path(workspace_subdir(ws, name))
            if sub == pathlib.Path("."):
                continue  # no source record names its folder; never guess (a move to the root would be wrong)
            want = d / sub / name
        elif hero_of(name) and rel.parent != pathlib.Path(".") and in_scope(args, name, groups[hero_of(name)], hero_of(name)):
            removals.append((p, "no source defines it any more"))
        if want is None or p == want:
            continue
        if (want.exists() and not same_place(p, want)) or want in targets:
            kept["another copy already sits at its place (duplicate; remove one yourself)"].append(rel.as_posix())
            continue
        targets.add(want)
        moves.append((p, want))
    return moves, removals, kept


def prune_left_behind(d, sources, destinations, apply, everything):
    """Empty folders left behind by moves and removals (every empty folder with `everything`), never one that receives a file; removed only if apply."""
    keep = {a for q in destinations for a in q.parents}
    candidates = None if everything else {a for q in sources for a in q.parents if d in a.parents} - keep
    out = [f for f in empty_dirs(d, () if apply else sources) if (candidates is None or f in candidates) and f not in keep]
    if apply:
        for folder in out:
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
    return out


def static_files(sd):
    """{name: path} of the generated mirror; zz_, hidden and reserved folders inside it are left alone."""
    out = {}
    if sd.is_dir():
        for p in sorted(sd.rglob("*.json")):
            rel = p.relative_to(sd)
            if not any(part.casefold().startswith("zz_") or part.startswith((".", "_")) for part in rel.parts):
                out.setdefault(p.name, p)
    return out


def sync_static(cfg, ws, dest, args, repo, root_paths, seeds, final, static, backup_before_change, available=None):
    """Keep <workspace>/_static as a standard-node twin of the deployed root: same relative paths, kept inputs and edits, repo values.
    Within the deploy filters it creates, moves and refreshes copies and removes those whose root workflow is gone (or every copy when
    "static" is off). Seeds (pre-conversion root workflows) start a missing copy; otherwise the root file or the repo file does."""
    sd = dest / STATIC_DIR
    tally = collections.Counter()
    existing = static_files(sd)
    groups = hero_groups()
    refresh = not getattr(args, "new_only", False)

    def scoped(name):
        if name in repo:
            g, h, _ = repo[name]
            return in_scope(args, name, g, h)
        h = hero_of(name)
        return bool(h) and in_scope(args, name, groups[h], h)

    def show(path):
        return f"{ws}/{path.relative_to(dest).as_posix()}"

    wanted = {name: sd / rp.relative_to(dest) for name, rp in root_paths.items()} if static else {}
    for name, p in sorted(existing.items()):
        if name in wanted or not scoped(name) or (static and name in final):
            continue
        print(f"  static   remove {show(p)}  ({'its root workflow is gone' if static else 'static is off'}; backed up first)")
        if not args.dry_run:
            backup_before_change(p)
            p.unlink()
        tally["static removed"] += 1
    for name, target in sorted(wanted.items()):
        g, h, src = repo[name]
        source = read_wf(src)
        p = existing.get(name)
        if p is None:
            print(f"  static   new    {show(target)}")
            if not args.dry_run:
                if args.overwrite or getattr(args, "rebuild", False):
                    wf = standard_form(source)
                else:
                    root = root_paths[name]
                    base = seeds.get(name) or (standard_form(read_wf(root)) if root.is_file() else None)
                    wf = refresh_values(base, source, cfg, h, available) if base is not None else standard_form(source)
                align_input(wf, cfg, available)
                write_wf(target, wf)
            tally["static new"] += 1
            continue
        if p != target:
            if target.exists() and not same_place(p, target):
                print(f"  SKIP     {show(p)}: another copy already sits at {show(target)} (remove one yourself)")
                tally["static skipped"] += 1
                continue
            print(f"  static   move   {show(p)} -> {show(target)}")
            if not args.dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(p), str(target))
            tally["static moved"] += 1
            if not args.dry_run:
                p = target
        if not refresh:
            continue
        current = read_wf(p)
        if getattr(args, "rebuild", False):
            wf = keep_input(standard_form(source), current)
        elif args.overwrite:
            wf = standard_form(source)
        else:
            wf = refresh_values(standard_form(json.loads(json.dumps(current))), source, cfg, h, available)
        align_input(wf, cfg, available)
        if wf == current:
            tally["static aligned"] += 1
            continue
        print(f"  static   update {show(target)}")
        if not args.dry_run:
            backup_before_change(p)
            write_wf(p, wf)
        tally["static updated"] += 1
    if not args.dry_run and sd.is_dir():
        prune_empty_dirs(sd, True)
        if not static and not any(sd.iterdir()):
            sd.rmdir()
    return tally


def cmd_deploy(args):
    cfg = load_cfg()
    if args.version and args.version != cfg["versions"]["baseline"]:
        import v3_deploy  # it imports this module
        if args.version != v3_deploy.v3_workflows.V3 or args.version not in cfg["versions"]["active"]:
            sys.exit(f"deploy --version knows the baseline and {v3_deploy.v3_workflows.V3}, not {args.version}")
        if args.templates or args.all or args.custom or args.staged:
            sys.exit(f"deploy --version {args.version} takes only the generated workflows (--hero, --group, --stage, --match)")
        changes = v3_deploy.deploy(cfg, args)
        if not args.dry_run:
            print(f"deploy changes: {changes}")
        print("Close the workflow's open tabs, then reload the workflow list to see changes.")
        return
    repo = repo_files(cfg)
    if not args.templates and not (args.hero or args.group or args.stage or args.match or args.all):
        sys.exit("Deploy needs a filter (--hero, --group, --stage, --match) or --all, so a whole playground is never pushed by accident.")
    # --all includes missing customs and templates as well as generated home sets.
    whole = args.all and not args.templates and not (args.hero or args.group or args.stage or args.engine or args.match)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    targets = pick_targets(cfg, args, "home")
    changes = 0
    if not args.templates:
        for ws in targets:
            if (workspace_ready(cfg, ws, args.root)[0] and workspace_flag(cfg, ws, "v2")
                    and node_changes(cfg, ws, args.root) and not args.dry_run):
                sys.exit(f'{ws}: "v2" is on but its filename node is not current; run `nodes -w "{ws}" --apply` first.')
    if args.workspace and not args.templates and not whole:
        for ws in targets:
            refused = refused_groups(cfg, ws, args.hero, args.group, route_stage(args))
            if refused:
                sys.exit(f"{ws} is neither home for nor accepts: {', '.join(refused)}. Narrow the filter with --group/--hero, or list the set under \"accepts\" "
                         f"for that workspace in workflows/workspaces.json if it really should go there.")
    if not args.templates:
        import workflow_images  # it imports this module
        workflow_images.require_matching_sizes(cfg, [ws for ws in targets if workspace_ready(cfg, ws, args.root)[0]])
    for ws in targets:
        if not ready_or_skip(cfg, ws, args.root):
            continue
        dest = install_dir(cfg, ws, args.root)
        sized = workspace_cfg(cfg, ws)
        available = input_availability(cfg, ws)
        local_backup = workspace_backup_root(cfg, ws, args.root)
        local_run_started = False
        backed_up = set()
        v2, static = workspace_flag(cfg, ws, "v2"), workspace_flag(cfg, ws, "static")
        if v2 and not args.templates and node_changes(cfg, ws, args.root):
            print(f'  NOTE     the filename node is not current here; run `nodes -w "{ws}" --apply` before applying')
        print(f"  workspace backups: {local_backup / stamp} (created only for updates)")
        choices_changed = publish_engine_choices(cfg, ws, args.root, args.dry_run)
        if choices_changed:
            print(f"  choices  {ws}/ComfyUI/user/default/{ENGINE_CHOICES_FILE}  (engines the ST tabs offer and pre-select)")
            changes += 1
        if v2 and publish_workspace_name(cfg, ws, args.root, args.dry_run):
            print(f"  name     {ws}/ComfyUI/user/default/{WORKSPACE_FILE}  (the prefix node's default group)")
            changes += 1
        if v2 and publish_slot_choices(cfg, ws, args.root, args.dry_run):
            print(f"  choices  {ws}/ComfyUI/user/default/{SLOT_CHOICES_FILE}  (ST Adaptations' options)")
            changes += 1

        def backup_before_change(path):
            nonlocal local_run_started
            if path in backed_up:
                return  # the first copy this run holds the state before any change
            backed_up.add(path)
            if not local_run_started:
                start_backup_run(local_backup, stamp)
                local_run_started = True
            workspace_backup(cfg, stamp, local_backup, dest, path)

        tally = collections.Counter()
        moves, removals = [], []
        if not args.templates:
            moves, removals, kept = reconcile(cfg, ws, args, repo, whole)
            for p, want in moves:
                print(f"  move     {ws}/{p.relative_to(dest).as_posix()} -> {want.relative_to(dest).as_posix()}")
                if not args.dry_run:
                    if want.exists() and not same_place(p, want):
                        raise ValueError(f"{ws}: refusing to move {p} over existing workflow {want}")
                    want.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(p), str(want))
            for p, why in removals:
                print(f"  remove   {ws}/{p.relative_to(dest).as_posix()}  ({why}; backed up first)")
                if not args.dry_run:
                    backup_before_change(p)
                    p.unlink()
            for why, names in kept.items():
                print(f"  KEEP {len(names):4}  {why}: " + ", ".join(names[:5]) + (" ..." if len(names) > 5 else ""))
            for folder in prune_left_behind(dest, [p for p, _ in moves + removals], [q for _, q in moves], not args.dry_run, whole):
                print(f"  {'rmdir' if not args.dry_run else 'rmdir?'}    {ws}/{folder.relative_to(dest).as_posix()}  (empty folder)")
            tally.update({"moved": len(moves), "removed": len(removals)} if moves or removals else {})
        inst = install_files(cfg, ws, args.root)
        if args.dry_run and not args.templates:
            inst.update({want.name: p for p, want in moves})  # a preview shows the deploy as if the moves were made
        if args.templates or (whole and cfg["workspaces"][ws].get("templates")):
            tt = collections.Counter()
            home, strays = workspace_templates(cfg, ws, args.root)
            retired = archived_templates(cfg)
            for found in (home, strays):
                for name in sorted(n for n in found if n in retired):
                    p = found.pop(name)
                    print(f"  remove   {ws}/{p.relative_to(dest).as_posix()}  (archived in workflows/_archive/templates; backed up first)")
                    if not args.dry_run:
                        backup_before_change(p)
                        p.unlink()
                    tt["retired"] += 1
            for name, p in strays.items():  # older deploys put templates in the root; they live in _templates now
                target = dest / TEMPLATE_DIR / name
                if name not in home:
                    print(f"  move     {ws}/{p.relative_to(dest).as_posix()} -> {ws}/{TEMPLATE_DIR}/{name}")
                    if not args.dry_run:
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(p), str(target))
                    home[name] = target if not args.dry_run else p
                    tt["moved"] += 1
                elif same_bytes(p, home[name]):
                    print(f"  remove   {ws}/{p.relative_to(dest).as_posix()}  (same as {TEMPLATE_DIR}/{name}; backed up first)")
                    if not args.dry_run:
                        backup_before_change(p)
                        p.unlink()
                    tt["removed"] += 1
                else:
                    print(f"  KEEP     {ws}/{p.relative_to(dest).as_posix()} differs from {TEMPLATE_DIR}/{name}; merge or remove it by hand")
                    tt["kept"] += 1
            for name, p in template_files(cfg).items():
                if is_node_template(name) and not v2:
                    tt["V2/V3 held back (workspace not v2)"] += 1
                    continue
                if name not in home:
                    print(f"  template {ws}/{TEMPLATE_DIR}/{name} (new)")
                    if not args.dry_run:
                        (dest / TEMPLATE_DIR).mkdir(parents=True, exist_ok=True)
                        shutil.copy2(p, dest / TEMPLATE_DIR / name)
                    tt["new"] += 1
                elif same_bytes(p, home[name]):
                    tt["aligned"] += 1
                elif args.overwrite or getattr(args, "rebuild", False):
                    print(f"  template {ws}/{TEMPLATE_DIR}/{name} (replace)")
                    if not args.dry_run:
                        backup_before_change(home[name])
                        shutil.copy2(p, dest / TEMPLATE_DIR / name)
                    tt["updated"] += 1
                else:
                    print(f"  SKIP     {ws}/{TEMPLATE_DIR}/{name} differs from the repo template; use --mode overwrite")
                    tt["skipped"] += 1
            print(f"{ws} templates: " + ", ".join(f"{v} {k}" for k, v in tt.items()) + (" (dry run)" if args.dry_run else ""))
            changes += tt["new"] + tt["updated"] + tt["moved"] + tt["removed"]
            if args.templates:
                continue
        root_paths, seeds = {}, {}
        moved_to = {want.name: want for _, want in moves}
        for name, (g, h, p) in selected(cfg, ws, args, repo, home_only=whole).items():
            replace = args.overwrite
            if name not in inst and getattr(args, "existing", False):
                continue
            if name not in inst and is_staged(name) and not getattr(args, "staged", False):
                tally["staged scenes not deployed (add with --include staged)"] += 1
                continue
            if name in inst and is_hand_made(cfg, ws, inst[name], args.root):
                print(f"  KEEP     {ws}/{name} is custom (_custom or zz_ folder); deploy never changes it")
                tally["hand-made kept"] += 1
                continue
            root_paths[name] = moved_to.get(name) or inst.get(name) or dest / workspace_subdir(ws, name) / name
            if name in inst and getattr(args, "new_only", False):
                tally["kept"] += 1
                continue
            if name in inst and replace and not v2 and p.read_bytes() == inst[name].read_bytes():
                tally["aligned"] += 1
                continue
            if name not in inst:
                print(f"  new      {ws}/{name}")
                if not args.dry_run:
                    wf = as_format(read_wf(p), v2, h)[0]
                    align_size(wf, sized, available)
                    write_wf(dest / workspace_subdir(ws, name) / name, wf)
                tally["new"] += 1
                continue
            current = read_wf(inst[name])
            if getattr(args, "rebuild", False):
                wf = keep_input(as_format(read_wf(p), v2, h)[0], current)
                align_size(wf, sized, available)
                if wf == current:
                    tally["aligned"] += 1
                    continue
                print(f"  rebuild  {ws}/{name}  (keeps input {input_image(current)})")
                if not args.dry_run:
                    backup_before_change(inst[name])
                    write_wf(inst[name], wf)
                tally["updated"] += 1
                continue
            formatted, reformatted = as_format(current, v2, h)
            if reformatted:
                print(f"  {'v2' if v2 else 'standard':<8} {ws}/{name}  (converted; input and edits kept)")
                if static:
                    seeds[name] = standard_form(current)
                if not args.dry_run:
                    backup_before_change(inst[name])
                    write_wf(inst[name], formatted)
                tally["converted to V2" if v2 else "restored to standard"] += 1
            state = classify(p, inst[name])
            if state == "aligned" and not replace:
                probe = read_wf(inst[name])
                stale_size = align_size(probe, sized, available)
                stale_seed = randomize_seed(probe)
                stale_denoise = carry_denoise(probe, read_wf(p))
                stale_queue = bool(v2) and v2_workflows.ensure_queue(probe)
                stale_fields = bool(v2) and v2_workflows.sync_fields(probe, h)
                if not (stale_size or stale_seed or stale_denoise or stale_queue or stale_fields):
                    tally["aligned"] += 1
                    continue
                what = ("denoise", "denoise set to the generated value") if stale_denoise else \
                    ("size", "total pixels and input image set to the standard size") if stale_size else \
                    ("seed", "seed set to randomize") if stale_seed else \
                    ("queue", "ST Folder Queue node added") if stale_queue else ("name", "filename prefix node converted (blank fields)")
                print(f"  {what[0]:<8} {ws}/{name}  ({what[1]}; prompt and seed value untouched"
                      f"{'' if stale_size else ', input untouched'})")
                if not args.dry_run:
                    backup_before_change(inst[name])
                    write_wf(inst[name], probe)
                tally["updated"] += 1
                continue
            if state == "unreadable" and not replace:
                print(f"  SKIP     {ws}/{name} is not a Qwen workflow in one of the two places; use --mode overwrite")
                tally["skipped"] += 1
                continue
            print(f"  {'replace ' if replace else 'prompt  '} {ws}/{name}" + ("" if replace else f"  (keeps input {input_image(read_wf(inst[name]))})"))
            if not args.dry_run:
                backup_before_change(inst[name])
                if replace:
                    wf = as_format(read_wf(p), v2, h)[0]
                    align_size(wf, sized, available)
                    write_wf(inst[name], wf)
                else:
                    write_wf(inst[name], refresh_values(read_wf(inst[name]), read_wf(p), sized, h, available))
            tally["updated"] += 1
        if not args.templates and (static or (dest / STATIC_DIR).is_dir()):
            final = (set(inst) | set(root_paths)) - {p.name for p, _ in removals}
            tally.update(sync_static(sized, ws, dest, args, repo, root_paths, seeds, final, static, backup_before_change, available))
        if whole or args.custom:
            tally.update(custom_workflows.deploy(
                ws, dest, custom_store(ws), custom_filter(args), args.dry_run, write_custom))
            tally.update(align_customs(sized, ws, dest, available, args.dry_run, backup_before_change))
            if getattr(args, "prune_customs", False) and is_push_only(cfg, ws):
                print(f"  {ws}: push-only; its _custom workflows are never retired (the repository holds none of them)")
            elif getattr(args, "prune_customs", False):
                retired = workspace_backup_root(cfg, ws, args.root).parent / "retired" / f"custom-{stamp}"
                tally.update(custom_workflows.retire(ws, dest, custom_store(ws), custom_filter(args), args.dry_run, retired))
        print(f"{ws}: " + ", ".join(f"{v} {k}" for k, v in tally.items()) + (" (dry run)" if args.dry_run else ""))
        changes += sum(tally[k] for k in ("moved", "removed", "new", "updated", "converted to V2", "restored to standard",
                                          "static new", "static updated", "static moved", "static removed",
                                          "custom restored", "customs retired", "custom inputs set to the standard size"))
    if not args.dry_run:
        print(f"deploy changes: {changes}")  # refresh reads this to skip post-checks of scopes deploy left untouched
    print("Restart the ComfyUI workspace (or reload the workflow list) to see changes.")


def custom_store(ws):
    if pathlib.PurePath(ws).name != ws or ws.startswith((".", "_")):
        raise ValueError(f"workspace name must be a non-reserved folder name: {ws}")
    return custom_workflows.checked_path(WF / "_custom" / ws)


def write_custom(path, data):
    path = custom_workflows.checked_path(path)
    with temporary_storage.staging_directory(path.parent, ".custom-") as stage:
        staged = stage / path.name
        write_wf(staged, data)
        replace_with_retry(staged, path)


def align_customs(cfg, ws, dest, available, dry_run, backup_before_change):
    """Point a workspace's _custom workflows (never zz_ folders) at their input image in its standard size, when that image is available.
    The repository mirror follows a file only when it held the same graph before; otherwise the workspace edit waits for a pull, as always."""
    counts, saved = collections.Counter(), custom_workflows.files(custom_store(ws))
    for rel, path in custom_workflows.files(custom_workflows.root_of(dest)).items():
        if custom_workflows.in_zz_folder(rel):
            continue
        try:
            wf = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        mirror = saved.get(rel)
        in_step = mirror is not None and custom_workflows.same_graph(mirror, wf)
        change = align_input(wf, cfg, available)
        if not change:
            continue
        print(f"  input    {ws}/{custom_workflows.ROOT}/{rel}  ({change[0]} -> {change[1]}{'' if in_step else '; repository mirror differs, pull to save'})")
        counts["custom inputs set to the standard size"] += 1
        if not dry_run:
            backup_before_change(path)
            write_custom(path, wf)
            if in_step:
                write_custom(mirror, wf)
    return counts


def custom_filter(args):
    return lambda rel: not args.match or name_matches(args.match, rel)


def cmd_pull(args):
    cfg = load_cfg()
    if args.force and not args.templates:
        sys.exit("pull never overwrites generated workflows; save your workflow under _custom/<Kind>, then pull.")
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    targets = pick_targets(cfg, args, "all")
    if args.workspace and any(is_push_only(cfg, ws) for ws in targets):
        sys.exit(f"{', '.join(ws for ws in targets if is_push_only(cfg, ws))}: push-only; nothing is ever pulled from it "
                 "into the repository. Rework the workflow in another install and pull from there.")
    for ws in targets:
        if is_push_only(cfg, ws):
            print(f"{ws}: push-only, never pulled")
            continue
        if not ready_or_skip(cfg, ws, args.root):
            continue
        workflow_root = install_dir(cfg, ws, args.root)
        if args.templates:
            done = 0
            home, strays = workspace_templates(cfg, ws, args.root)
            for name, source in {**strays, **home}.items():
                target = WF / "_templates" / name
                if target.exists() and (same_workflow(target, source) or not args.force):
                    print(f"  KEEP template {ws}/{name} (use --force with --only templates to replace)")
                    continue
                print(f"  template {ws}/{name} -> {target}")
                if not args.dry_run:
                    write_wf(target, read_wf(source))
                done += 1
            print(f"{ws}: {done} templates pulled" + (" (dry run)" if args.dry_run else ""))
            continue
        backup_root = workspace_backup_root(cfg, ws, args.root)
        counts = custom_workflows.pull(
            ws, workflow_root, custom_store(ws), custom_filter(args), args.dry_run,
            lambda source: workspace_backup(cfg, stamp, backup_root, workflow_root, source),
            write_custom,
        )
        print(f"{ws} custom: " + (", ".join(f"{n} {k}" for k, n in counts.items()) or "none")
              + (" (dry run)" if args.dry_run else ""))


def is_text_item(item):
    if item["engine"] != STANDARD:
        return False
    source = base_sets.read(SOURCES, item["source"])
    if "workflowMode" not in source:
        return False
    if source["workflowMode"] != "text-to-image":
        raise ValueError(f"{item['source']}: unsupported workflowMode {source['workflowMode']!r}")
    return True


def workflow_template(cfg, item, prompt_text, is_text):
    engine = item["engine"]
    if engine == "minimax":
        return video_template(cfg, prompt_text)
    if cfg.get("engines", {}).get(engine, {}).get("template"):
        return cfg["engines"][engine]["template"]
    templates = cfg["templates"]
    if is_text:
        return templates["text"]
    stage_template = templates.get("byStage", {}).get(item["stage"])
    return stage_template or templates["poses" if takes_photo(item) else "default"]


def build_from_master(cfg, it, prompt_text, pos, neg, is_text, dn, args, bare_heroes):
    """A new generated workflow for a prompt item: its master template with the prompt values, size, denoise, seed mode,
    video settings, a fresh id and the default input image."""
    master = ROOT / workflow_template(cfg, it, prompt_text, is_text)
    if not master.exists():
        sys.exit(f"Master template not found: {master}")
    wf = read_wf(master)
    patch_wf(wf, pos, neg, it["prefix"])
    if is_text:
        set_size(wf, prompt_text)
    if it["engine"] == "firered":
        set_turbo(wf, cfg["engines"]["firered"].get("turbo", True))
    if not is_text:
        if dn is not None:
            set_denoise(wf, dn)
    if not is_text:
        align_size(wf, cfg)
    randomize_seed(wf)
    video = set_video(wf, prompt_text, cfg["engines"]["minimax"]) if it["engine"] == "minimax" else None
    wf["id"] = str(uuid.uuid4())
    ln = node_of(wf, "LoadImage")
    want = args.input or video or (flow_photo(cfg, it["flow"], it["hero"]) if it.get("flow") else None) \
        or default_input(cfg, it["hero"], it["stage"], it["family"], bare_heroes)
    if ln and want:
        ln["widgets_values"][0] = want
        if isinstance(ln.get("widgets_values_named"), dict) and "image" in ln["widgets_values_named"]:
            ln["widgets_values_named"]["image"] = want
        if not (args.input or video or is_text):
            align_input(wf, cfg)  # the photos map may still name another size
    return wf


def created_workflow(cfg, it, args, bare_heroes, prompt_text=None, pos=None, neg=None, is_text=None, dn=None):
    """The workflow `make --create` writes for one prompt item; the prompt parts are derived when not passed."""
    if prompt_text is None:
        prompt_text = it["path"].read_text(encoding="utf-8")
        pos, neg = split_prompt(prompt_text)
        pos = engine_prompt(cfg, it, pos)
        is_text = is_text_item(it)
        dn = None if is_text else denoise_for(cfg, prompt_text)
    wf = build_from_master(cfg, it, prompt_text, pos, neg, is_text, dn, args, bare_heroes)
    twin = WF / it["group"] / it["hero"] / f"{standard_twin(it['name'])}.json"
    if not args.input and it["engine"] in IMAGE_ENGINES and it["engine"] != STANDARD and twin.exists():
        keep_input(wf, read_wf(twin))  # another image engine starts from the same incoming image as its standard twin
        align_input(wf, cfg)
    return wf


def stale_made(args, engines, built, repo):
    """Generated repository workflows of these engines, within the make filters, that no source and engine phase builds any more."""
    words = {f"_{ENGINES[e]}_" for e in engines}
    return sorted((p for name, (g, h, p) in repo.items()
                   if name not in built and any(w in name for w in words) and in_scope(args, name, g, h)),
                  key=lambda p: p.as_posix())


def prune_made(args, engines, built):
    """Delete (or, in a preview, list) the stale generated workflows in workflows/<set>/<Hero>/; git holds their history."""
    stale = stale_made(args, engines, built, repo_files(None))
    for p in stale:
        if args.verbose or len(stale) <= 20:
            print(f"  {'prune?' if args.dry_run else 'pruned'}   {p.relative_to(WF).as_posix()}  (no source or engine phase builds it)")
        if not args.dry_run:
            p.unlink()
    if stale:
        print(f"make: {len(stale)} stale generated workflow(s) {'would be pruned' if args.dry_run else 'pruned'}"
              + ("" if args.verbose or len(stale) <= 20 else " (-v lists them)"))


def make_version(cfg, args):
    """make --version V3: the candidate version's generated workflows (v3_workflows: short names, keyed by path)."""
    import v3_workflows

    if args.version != v3_workflows.V3 or args.version not in cfg["versions"]["active"]:
        sys.exit(f"make --version knows the baseline and {v3_workflows.V3}, not {args.version}")
    if args.engine or getattr(args, "prune", False) or getattr(args, "rebuild", False):
        sys.exit(f"make --version {args.version} builds the version's standard engine; --engine, --prune and --rebuild are V2 only")
    bare_heroes = {item["hero"] for item in prompt_index(cfg, STANDARD) if has_bare_source(item["stage"], item["family"])}
    v3_workflows.make(cfg, args, bare_heroes)


def cmd_make(args):
    cfg = load_cfg()
    if getattr(args, "version", None) and args.version != cfg["versions"]["baseline"]:
        return make_version(cfg, args)
    engines = [STANDARD, "firered"] if args.engine == "both" else [args.engine] if args.engine in ENGINES else [STANDARD]
    items = []
    # bare_heroes and the default inputs come from the standard/FireRed prompts, whichever engine is built
    seed_items = prompt_index(cfg, STANDARD) if not {STANDARD, "firered"} & set(engines) else None
    for engine in engines:
        its = seed_items if engine == STANDARD and seed_items is not None else prompt_index(cfg, engine)
        if seed_items is None and engine in (STANDARD, "firered"):
            seed_items = its
        for i in its:
            i["engine"] = engine
        its = [i for i in its if engine_phase_ok(cfg, engine, i["stage"], i["hero"])]
        items += its
    bare_heroes = {
        item["hero"] for item in seed_items or []
        if has_bare_source(item["stage"], item["family"])
    }
    if getattr(args, "prune", False):
        prune_made(args, engines, {f"{i['name']}.json" for i in items})
    if args.group:
        items = [i for i in items if i["group"] == args.group]
    if args.hero:
        items = [i for i in items if i["hero"].lower() == args.hero.lower()]
    if args.stage:
        items = [i for i in items if stage_ok(args, i["stage"], True)]
    if args.match:
        items = [i for i in items if name_matches(args.match, i["stem"])]
    tally = {"created": 0, "updated": 0, "rebuilt": 0, "unchanged": 0, "missing": 0}
    for it in items:
        target = WF / it["group"] / it["hero"] / f"{it['name']}.json"
        prompt_text = it["path"].read_text(encoding="utf-8")
        pos, neg = split_prompt(prompt_text)
        pos = engine_prompt(cfg, it, pos)
        is_text = is_text_item(it)
        dn = None if is_text else denoise_for(cfg, prompt_text)
        if target.exists() and getattr(args, "rebuild", False):
            current = read_wf(target)
            wf = build_from_master(cfg, it, prompt_text, pos, neg, is_text, dn, args, bare_heroes)
            wf["id"] = current.get("id") or wf["id"]
            if not args.input:
                keep_input(wf, current)
                if not is_text:
                    align_input(wf, cfg)
            if wf == current:
                tally["unchanged"] += 1
                continue
            if not args.dry_run:
                write_wf(target, wf)
            tally["rebuilt"] += 1
            if args.verbose:
                print(f"  rebuilt  {it['group']}/{it['hero']}/{target.name}")
            continue
        if target.exists():
            wf = read_wf(target)
            resized = set_size(wf, prompt_text) if is_text else align_size(wf, cfg)
            reseeded = randomize_seed(wf)
            redenoised = dn is not None and set_denoise(wf, dn)
            if patch_wf(wf, pos, neg, it["prefix"]) or resized or reseeded or redenoised:
                if not args.dry_run:
                    write_wf(target, wf)
                tally["updated"] += 1
                print(f"  updated  {it['group']}/{it['hero']}/{target.name}")
            else:
                tally["unchanged"] += 1
            continue
        if not args.create:
            tally["missing"] += 1
            if args.verbose:
                print(f"  missing  {it['group']}/{it['hero']}/{target.name}")
            continue
        wf = created_workflow(cfg, it, args, bare_heroes, prompt_text, pos, neg, is_text, dn)
        ln = node_of(wf, "LoadImage")
        if not args.dry_run:
            write_wf(target, wf)
        tally["created"] += 1
        print(f"  created  {it['group']}/{it['hero']}/{target.name}  (input: {ln['widgets_values'][0] if ln else '?'})")
    print("make: " + ", ".join(f"{v} {k}" for k, v in tally.items()) + (" (dry run)" if args.dry_run else ""))
    if tally["missing"] and not args.create:
        print("      (use --create to build the missing workflows from the master template)")


def reset_inputs(cfg, args, workspaces=None, include_repo=True):
    """Point every generated workflow at its default incoming image (see default_input), in the repo and in the workspaces, and copy any image a
    workspace is missing into its input folder. Curated, test and shot workflows are left alone; a changed file is backed up first."""
    pending = [c for c in input_choices(cfg, workspaces, args.root, args.hero) if c["state"] != "same"]
    if pending and not getattr(args, "force", False):
        print("inputs reset STOPPED: the workspaces hold default images that workspaces.json does not (a reset would overwrite your choice):")
        for c in pending:
            print(f"    {c['hero']:10} {c['role'] + (' [' + c['flow'] + ']' if c['flow'] else ''):14} {c['state']:8} {c['counts']}   (configured: {c['configured'] or '-'})")
        print("Keep a photo choice with  inputs set HERO --photo IMAGE  (or --force to overwrite it; a changed workflow is backed up first).")
        return
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    idx, repo = input_index(cfg), repo_files(cfg)
    bare_heroes = {hero for hero, stage, family in idx.values() if has_bare_source(stage, family)}
    flows = flow_index(cfg)
    needs = collections.defaultdict(set)
    changed = collections.Counter()

    def retarget(p, name, ws):
        info = idx.get(name[:-5] if name.endswith(".json") else name)
        if not info:
            return
        hero, stage, family = info
        if (args.hero and hero.lower() != args.hero.lower()) or (getattr(args, "stage", None) and stage != args.stage) \
                or (getattr(args, "match", None) and not name_matches(args.match, name)):
            return
        flow = flows.get(name[:-5] if name.endswith(".json") else name)
        want = flow_photo(cfg, flow, hero) if flow else default_input(cfg, hero, stage, family, bare_heroes)
        wf = read_wf(p)
        ln = v2_workflows.loader_node(wf) if isinstance(wf, dict) else None
        if not want or not ln:
            return
        if ws and not PLACEHOLDER_WORKFLOW_INPUT.search(want):
            needs[ws].add(want)
        if ln["widgets_values"][0] == want:
            return
        changed[ws or "repo"] += 1
        if args.dry_run:
            return
        if ws:
            backup(cfg, stamp, ws, p, args.root)
        ln["widgets_values"][0] = want
        if isinstance(ln.get("widgets_values_named"), dict) and "image" in ln["widgets_values_named"]:
            ln["widgets_values_named"]["image"] = want
        write_wf(p, wf)

    if include_repo:
        for name, (g, h, p) in repo.items():
            retarget(p, name, None)
    for ws in workspaces if workspaces is not None else list(cfg["workspaces"]):
        if not workspace_ready(cfg, ws, args.root)[0]:
            continue
        for name, p in workspace_workflows(cfg, ws, args.root):
            if name in repo and not is_hand_made(cfg, ws, p, args.root):
                retarget(p, name, ws)
    for ws, names in needs.items():
        d = input_dir(cfg, ws, args.root) if args.root else input_dir(cfg, ws)
        for img in sorted(names):
            if (d / img).exists():
                continue
            src = find_image(cfg, img)
            if not src:
                print(f"  MISSING  {img} is not in {d}, any other input folder or the output folders")
            elif args.dry_run:
                print(f"  would copy {img} -> {d}")
            else:
                shutil.copy2(src, d / img)
                print(f"  copied   {img} -> {d}")
    print("inputs reset: " + (", ".join(f"{v} in {k}" for k, v in changed.items()) or "nothing to change") + (" (dry run)" if args.dry_run else ""))


def image_size(path):
    """(width, height) of a PNG or JPEG read from its header, or None."""
    try:
        with open(path, "rb") as f:
            head = f.read(26)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                return struct.unpack(">II", head[16:24])
            if head[:2] != b"\xff\xd8":
                return None
            f.seek(2)
            while True:
                b = f.read(1)
                while b and b != b"\xff":
                    b = f.read(1)
                m = f.read(1)
                while m == b"\xff":
                    m = f.read(1)
                if not m:
                    return None
                if m[0] in (0xD8, 0x01) or 0xD0 <= m[0] <= 0xD7:
                    continue
                n = struct.unpack(">H", f.read(2))[0]
                if m[0] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = struct.unpack(">HH", f.read(5)[1:5])
                    return w, h
                f.seek(n - 2, 1)
    except (OSError, struct.error):
        return None


def find_image(cfg, name):
    """First existing copy of an image: any input folder, the photo folders, the headshot folders, then anywhere under the output roots."""
    for d in input_dirs(cfg):
        if (d / name).exists():
            return d / name
    for folder, p in photo_library(cfg) + headshot_library(cfg):
        if p.name == name:
            return p
    for root in output_roots(cfg):
        hit = next(root.rglob(name), None)
        if hit:
            return hit
    return None


def dump_cfg(v, level=0):
    """workspaces.json as text, in its own compact style (one line per small object) so a change to one image does not rewrite the file."""
    pad = "  " * level
    if isinstance(v, dict) and v:
        flat = json.dumps(v, ensure_ascii=False)
        scalar = not any(isinstance(x, (dict, list)) for x in v.values())
        if level >= 2 and len(flat) <= 300 or level == 1 and (len(flat) <= 100 or scalar and len(flat) <= 300):
            return flat
        inner = ",\n".join(f"{pad}  {json.dumps(k, ensure_ascii=False)}: {dump_cfg(x, level + 1)}" for k, x in v.items())
        return "{\n" + inner + "\n" + pad + "}"
    if isinstance(v, list) and v:
        flat = json.dumps(v, ensure_ascii=False)
        if len(flat) <= 300:
            return flat
        return "[\n" + ",\n".join(f"{pad}  {dump_cfg(x, level + 1)}" for x in v) + "\n" + pad + "]"
    return json.dumps(v, ensure_ascii=False)


def write_cfg_text(text):
    cfg = json.loads(text)
    validate_config(cfg)
    staging_root = storage_root(cfg, "temporary", root=ROOT / "tmp") / "config-staging"
    with temporary_storage.staging_directory(staging_root, ".workspaces-") as stage:
        temporary_path = stage / CFG_PATH.name
        with temporary_path.open("w", encoding="utf-8", newline="\n") as output:
            output.write(text)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary_path, CFG_PATH)


def write_cfg(cfg):
    write_cfg_text(dump_cfg(cfg) + "\n")


PLACEHOLDER_IMAGE = re.compile(r"_00001_\.png$")
PLACEHOLDER_WORKFLOW_INPUT = re.compile(rf"_{ENGINES[STANDARD]}_Alpha_(?:1_Prime|2_Bare)_00001_\.png$")


def input_choices(cfg, workspaces=None, root=None, hero=None):
    """The default images you chose inside the workspaces' generated Qwen workflows, set against workspaces.json.

    Per (hero, role) - photo or placeholder - it looks at every generated Qwen workflow whose role that is. The tool's own placeholders (..._00001_.png) and
    images named for another hero are not a choice. One image that differs from the configured one is "changed" (pull it); several different ones are "mixed" (reported,
    never pulled); otherwise "same"."""
    idx, repo, groups = input_index(cfg), repo_files(cfg), hero_groups()
    bare_heroes = {h for h, stage, family in idx.values() if has_bare_source(stage, family)}
    flows = flow_index(cfg)
    seen = collections.defaultdict(collections.Counter)
    for ws in workspaces if workspaces is not None else list(cfg["workspaces"]):
        if not workspace_ready(cfg, ws, root)[0]:
            continue
        for name, p in install_files(cfg, ws, root).items():
            if f"_{ENGINES[STANDARD]}_" not in name:
                continue
            base = name[:-5] if name.endswith(".json") else name
            if base in idx and name in repo:
                h, stage, family = idx[base]
                role = input_role(cfg, h, stage, family)
            else:
                continue
            if not role or (hero and h.lower() != hero.lower()) or is_hand_made(cfg, ws, p, root):
                continue
            wf = read_wf(p)
            img = input_image(wf) if isinstance(wf, dict) else None
            others = [o.lower() + "_" for o in groups if o.lower() != h.lower()]
            if img and not PLACEHOLDER_IMAGE.search(img) and not any(img.lower().startswith(o) for o in others):
                seen[(h, role, flows.get(base))][img] += 1
    out = []
    for (h, role, flow), counts in sorted(seen.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
        want = flow_photo(cfg, flow, h) if flow else cfg.get("photos", {}).get(h) if role == "photo" else placeholder_input(h, bare_heroes)
        state = "same" if set(counts) <= {want} else ("changed" if len(counts) == 1 else "mixed")
        out.append({"hero": h, "role": role, "flow": flow, "configured": want, "counts": dict(counts), "state": state, "chosen": next(iter(counts)) if len(counts) == 1 else None})
    return out


def set_inputs(cfg, args):
    """Write the selected original photo for one hero into workspaces.json."""
    hero = next((h for h in cfg.get("photos", {}) if h.lower() == args.set.lower()), None)
    if not hero:
        sys.exit(f"Unknown hero '{args.set}'. Known: {list(cfg.get('photos', {}))}")
    if getattr(args, "flow", None):
        if not args.photo:
            sys.exit("inputs set HERO --flow NAME needs --photo IMAGE (the image that flow feeds the Prime)")
        cfg.setdefault("flows", {}).setdefault(args.flow, {"label": "", "photos": {}}).setdefault("photos", {})[hero] = args.photo
        print(f"{hero}: flow {args.flow} photo={args.photo}")
        if args.dry_run:
            print("(dry run, nothing written)")
        else:
            write_cfg(cfg)
            print(f"workspaces.json updated; now run: make --create --hero {hero} --match Prime (and deploy), or inputs reset --hero {hero}")
        return
    if not args.photo:
        sys.exit("inputs set HERO needs --photo IMAGE")
    cfg["photos"][hero] = args.photo
    print(f"{hero}: photo={cfg['photos'].get(hero)}")
    if args.dry_run:
        print("(dry run, nothing written)")
    else:
        write_cfg(cfg)
        print("workspaces.json updated; now run: inputs reset --hero " + hero)


PHOTO_ROOTS = ["Angels", "Sisters", "Models", "Prospects", "Potentials", "Artists", "Various"]  # Models is the old name of Sisters; Various is the pool of photos not yet sorted
SISTER_ROOTS = ("Sisters",)


def photo_roots(cfg, base=None):
    """The folders that hold the original-photo library: <work root>/<name> for each of paths.photoRoots (default Angels, Sisters, Prospects, Artists, Various; the old Models folder is still read)."""
    base = pathlib.Path(base) if base else work_root(cfg)
    return [base / n for n in cfg.get("paths", {}).get("photoRoots", PHOTO_ROOTS) if (base / n).is_dir()]


def is_derivative_root(path):
    """True for a <W>x<H> folder of scaled copies (e.g. <person>/944x1104): its gallery/ and review/ subfolders hold copies, never originals,
    so it is never an identity (or an artist's sub-folder) however it looks."""
    return bool(re.fullmatch(r"\d+x\d+", pathlib.PurePath(path).name))


def photo_folders(cfg, base=None):
    """[(group, name, path)] of every library folder that has a gallery: <root>/<Name>, and <root>/<Name>/<Sub> (an artist's folder grouped by the face in it); name is 'Name' or 'Name/Sub'.
    A root that has a gallery itself (the Various pool) is one folder whose group and name are both the root's. A <W>x<H> copies folder is never one."""
    out = []
    for root in photo_roots(cfg, base):
        if (root / "gallery").is_dir():
            out.append((root.name, root.name, root))
            continue
        for d in sorted(p for p in root.iterdir() if p.is_dir() and not is_derivative_root(p)):
            if (d / "gallery").is_dir():
                out.append((root.name, d.name, d))
            for s in sorted(p for p in d.iterdir() if p.is_dir() and not is_derivative_root(p)):
                if (s / "gallery").is_dir():
                    out.append((root.name, f"{d.name}/{s.name}", s))
    return out


# Scaled-copy kind -> the folder prefix it had before the copies were grouped under <person>/<W>x<H> (Nov 2, 2026).
DERIVATIVE_KINDS = {"full": "gallery", "head": "headshot", "chest": "chest"}


def derivative_root(folder, size=DEFAULT_STANDARD_SIZE):
    """<person>/<W>x<H>: every scaled copy of a person's photos, kept apart from the gallery and review originals."""
    return pathlib.Path(folder) / f"{size[0]}x{size[1]}"


def derivative_dir(folder, kind, size=DEFAULT_STANDARD_SIZE, review=False):
    """<person>/<W>x<H>/gallery/<kind> for copies of Gallery photos, <person>/<W>x<H>/review/<kind> for copies of Review photos
    (layout A, Dec 8, 2026); kind is full, head or chest. The file names do not depend on the folder."""
    if kind not in DERIVATIVE_KINDS:
        raise ValueError(f"unknown derivative kind: {kind}")
    return derivative_root(folder, size) / ("review" if review else "gallery") / kind


def legacy_derivative_dirs(folder, size=DEFAULT_STANDARD_SIZE):
    """[(old folder, new folder)] that originals.cmd moves into layout A, newest layout first:
    the Nov-2 <W>x<H>/<kind> folders of Gallery copies, then the former <prefix>_<W>x<H> and review_<prefix>_<W>x<H> folders beside gallery.
    (The Nov-2 <W>x<H>/review/<kind> folders are already in place.)"""
    folder = pathlib.Path(folder)
    root = derivative_root(folder, size)
    return ([(root / kind, derivative_dir(folder, kind, size)) for kind in DERIVATIVE_KINDS]
            + [(folder / f"{'review_' if review else ''}{old}_{size[0]}x{size[1]}", derivative_dir(folder, kind, size, review))
               for review in (False, True) for kind, old in DERIVATIVE_KINDS.items()])


def gallery_derivative_dirs(folder, kind, size=DEFAULT_STANDARD_SIZE):
    """Where a Gallery photo's <kind> copies may be: the layout A folder first, then the folders originals.cmd has not yet moved."""
    current = derivative_dir(folder, kind, size)
    return [current] + [old for old, new in legacy_derivative_dirs(folder, size) if new == current]


def gallery_derivative(folder, kind, name, size=DEFAULT_STANDARD_SIZE):
    """The Gallery photo copy called name: in layout A, or where originals.cmd has not yet moved it (the layout A path when it is nowhere)."""
    dirs = gallery_derivative_dirs(folder, kind, size)
    return next((d / name for d in dirs if (d / name).is_file()), dirs[0] / name)


def _derivative_library(cfg, base, kind):
    size = cfg.get("standardSize") or DEFAULT_STANDARD_SIZE
    out = []
    for root in photo_roots(cfg, base):
        for d in ([root] if (root / "gallery").is_dir() else sorted(p for p in root.iterdir() if p.is_dir() and not is_derivative_root(p))):
            subs = sorted(p for p in d.iterdir() if p.is_dir() and not is_derivative_root(p))
            for name, folder in [(d.name, d)] + [(f"{d.name}/{s.name}", s) for s in subs]:
                seen = set()
                for g in gallery_derivative_dirs(folder, kind, size):  # a copy not yet moved by originals.cmd is still found
                    if g.is_dir():
                        for f in sorted(g.glob("*.png")):
                            if f.name.lower() not in seen:
                                seen.add(f.name.lower())
                                out.append((name, f))
    return out


def photo_library(cfg, base=None):
    """[(folder name, path)] of every scaled Gallery original: <folder>/<W>x<H>/gallery/full/*.png (or a former layout's folder not yet moved), for each library folder and each person grouped inside an artist's folder (the _archive copies and Review copies are not part of it)."""
    return _derivative_library(cfg, base, "full")


def headshot_library(cfg, base=None):
    """[(folder name, path)] of each derived headshot input (<folder>/<W>x<H>/gallery/head), separate from the scaled originals."""
    return _derivative_library(cfg, base, "head")


PHOTO_KEY = re.compile(r"(image_\d+|(?:screenshot|shot)_\d{8}_?\d{6}|pic_[0-9a-f]{8})", re.I)


def photo_key(name):
    """The id inside an original's name (a Facebook id, a screenshot's date and time in either spelling, or pic_<hex>), or None: it identifies the picture whatever folder or prefix it has."""
    m = PHOTO_KEY.search(name)
    if not m:
        return None
    key = m[1].lower()
    shot = re.match(r"(?:screenshot|shot)_(\d{8})_?(\d{6})$", key)
    return f"shot_{shot[1]}{shot[2]}" if shot else key


def reconcile_photos(cfg, dry_run, root=None, hero=None, work=None):
    """A chosen photo whose original was renamed (moved into the hero's own folder, or renamed by the originals tool) is found again by its id and re-pointed:
    in workspaces.json ("photos"), in every generated workflow of that hero that loads it (repo and workspaces; a changed workspace file is backed up first), and its
    scaled image is copied into the input folder of each workspace that needed it. A photo whose original is gone, or sits in another hero's folder, is reported, never guessed."""
    by_name, by_key = collections.defaultdict(list), collections.defaultdict(list)
    heads = {p.name.lower() for _, p in headshot_library(cfg, work)}
    for folder, p in photo_library(cfg, work):
        by_name[p.name.lower()].append((folder, p))
        k = photo_key(p.name)
        if k:
            by_key[k].append((folder, p))
    renames = {}
    for h, name in sorted(cfg.get("photos", {}).items()):
        if hero and h.lower() != hero.lower():
            continue
        if name.lower() in heads:
            continue  # a headshot chosen on purpose
        m = photo_key(name)
        mine = [(f, p) for f, p in by_key.get(m, []) if f.lower() == h.lower()] if m else []
        if any(p.name == name for _, p in mine):
            continue
        if mine:
            renames[h] = (name, mine[0][1])
            print(f"  photo    {h:10} {name} -> {mine[0][1].name}")
        elif by_name.get(name.lower()):
            continue  # a photo kept in another folder on purpose (Female uses an Artists photo)
        elif m and by_key.get(m):
            print(f"  ELSEWHERE {h}: {name} is now in {', '.join(sorted({f for f, _ in by_key[m]}))}, not in {h}'s folder; move the original there, or choose it with: inputs set {h} --photo NAME")
        elif not find_image(cfg, name):
            if m:
                print(f"  MISSING  {h}: {name} is not in the library or any input folder (its original was removed?); choose another with: inputs set {h} --photo NAME")
            else:
                print(f"  NO PHOTO {h}: {name} is a placeholder; put originals in {h}'s library folder, run originals, then: inputs set {h} --photo NAME")
    for flow, spec in sorted(cfg.get("flows", {}).items()):
        for h, name in sorted(spec.get("photos", {}).items()):
            if (not hero or h.lower() == hero.lower()) and not find_image(cfg, name):
                print(f"  MISSING  {h} flow {flow}: {name} is not in the library or any input folder (its original was removed or renamed?); run originals, then: inputs set {h} --flow {flow} --photo NAME")
    if not renames:
        print("inputs photos: every chosen photo is where workspaces.json says")
        return 0
    touched = repoint_photos(cfg, renames, dry_run, root)
    print(f"inputs photos: {len(renames)} photo(s) re-pointed" + (" (dry run)" if dry_run else "") + "; workflows changed: " + (", ".join(f"{v} in {k}" for k, v in touched.items()) or "none"))
    return len(renames)


def repoint_photos(cfg, renames, dry_run, root=None):
    """renames: {hero: (old image name, path of the scaled new image)}. Point every generated workflow of that hero that loads the old name at the new one (repo and
    workspaces; a changed workspace file is backed up first), copy the new image into each workspace input folder that needed it, and write the new name into workspaces.json
    "photos". Returns {where: number of workflows changed}."""
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    repo, touched, copied = repo_files(cfg), collections.Counter(), set()

    def retarget(p, ws):
        wf = read_wf(p)
        ln = v2_workflows.loader_node(wf) if isinstance(wf, dict) else None
        if not ln:
            return
        for h, (old, newp) in renames.items():
            if ln["widgets_values"][0] == old and p.name.split("_", 1)[0].lower() == h.lower():
                touched[ws or "repo"] += 1
                if not dry_run:
                    if ws:
                        backup(cfg, stamp, ws, p, root)
                    ln["widgets_values"][0] = newp.name
                    if isinstance(ln.get("widgets_values_named"), dict) and "image" in ln["widgets_values_named"]:
                        ln["widgets_values_named"]["image"] = newp.name
                    write_wf(p, wf)
                if ws and (ws, newp.name) not in copied:
                    copied.add((ws, newp.name))
                    d = input_dir(cfg, ws)
                    print(f"  {'would copy' if dry_run else 'copied   '} {newp.name} -> {d}")
                    if not dry_run and not (d / newp.name).exists():
                        shutil.copy2(newp, d / newp.name)

    for name, (g, h, p) in repo.items():
        if h in renames:
            retarget(p, None)
    for ws in list(cfg["workspaces"]):
        if not workspace_ready(cfg, ws, root)[0]:
            continue
        for name, p in workspace_workflows(cfg, ws, root):
            if name in repo and repo[name][1] in renames and not is_hand_made(cfg, ws, p, root):
                retarget(p, ws)
    if not dry_run:
        for h, (old, newp) in renames.items():
            cfg.setdefault("photos", {})[h] = newp.name
        write_cfg(cfg)
    return touched


def cmd_inputs(args):
    """set: write a hero's chosen images into workspaces.json; reset: point the generated workflows back at those defaults; photos: re-point a chosen photo the originals tool renamed."""
    cfg = load_cfg()
    if args.set:
        set_inputs(cfg, args)
    elif args.reset:
        reset_inputs(cfg, args, args.workspace)
    else:
        reconcile_photos(cfg, args.dry_run, args.root, args.hero)


ASSETS = ROOT / "assets" / "art"


def subgraph_nodes(wf):
    for sg in wf.get("definitions", {}).get("subgraphs", []):
        yield from sg.get("nodes", [])


def cmd_nodes(args):
    """Install or update the filename-naming custom node in ComfyUI/custom_nodes; changed files are backed up first."""
    cfg = load_cfg()
    targets = args.workspace or [ws for ws in cfg["workspaces"] if workspace_flag(cfg, ws, "v2")]
    if args.workspace:
        bad = [n for n in args.workspace if n not in cfg["workspaces"]]
        if bad:
            sys.exit(f"Unknown workspace(s): {bad}. Known: {list(cfg['workspaces'])}")
    if not targets:
        print('No workspace has "v2": true in workflows/workspaces.json; name one with -w.')
        return
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    if sync_engines_module(cfg, args.dry_run):
        print(f"  engines  {ENGINES_MODULE.relative_to(ROOT).as_posix()} "
              + ("would be regenerated from workflows/workspaces.json (dry run)" if args.dry_run
                 else "regenerated from workflows/workspaces.json"))
    for ws in targets:
        comfy = comfy_dir(cfg, ws, args.root)
        if not (comfy / "custom_nodes").is_dir():
            print(f"{ws}: SKIP no ComfyUI/custom_nodes folder at {comfy}")
            continue
        if publish_workspace_name(cfg, ws, args.root, args.dry_run):
            print(f"  name     {ws}/ComfyUI/user/default/{WORKSPACE_FILE}" + ("  (dry run)" if args.dry_run else ""))
        if publish_slot_choices(cfg, ws, args.root, args.dry_run):
            print(f"  choices  {ws}/ComfyUI/user/default/{SLOT_CHOICES_FILE}" + ("  (dry run)" if args.dry_run else ""))
        changes = node_changes(cfg, ws, args.root)
        if not changes:
            print(f"{ws}: filename node current")
            continue
        target = comfy / "custom_nodes" / NODE_PACKAGE
        started = False
        for rel, kind in changes:
            print(f"  {kind:<8} {ws}/custom_nodes/{NODE_PACKAGE}/{rel}")
            if args.dry_run:
                continue
            if kind in ("update", "remove") and not started:
                start_backup_run(workspace_backup_root(cfg, ws, args.root), stamp)
                started = True
            path = target / rel
            if kind in ("update", "remove"):
                workspace_backup(cfg, stamp, workspace_backup_root(cfg, ws, args.root), comfy, path)
            if kind == "remove":
                path.unlink()
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(node_file_source(rel), path)
        print(f"{ws}: {len(changes)} node change(s) " + ("to make (dry run)" if args.dry_run else "made; restart ComfyUI and hard-refresh the browser"))


WRITES = ("deploy", "pull", "make", "inputs", "nodes")
INCLUDE_KINDS = ("custom", "staged")
DEPLOY_MODES = {"overwrite": "overwrite", "rebuild": "rebuild", "existing": "existing", "new_only": "new"}


def normalise(args):
    """Turn the readable options (deploy --include/--mode, pull --only, inputs ACTION) into the switches the commands read, and make every command that changes files
    preview unless --apply. Returns True when a command that would write ran as a preview, so the caller can say so."""
    if args.cmd == "deploy":
        for kind in filter(None, (args.include or "").split(",")):
            if kind not in INCLUDE_KINDS:
                sys.exit(f"--include knows {', '.join(INCLUDE_KINDS)}, not '{kind}'.")
            setattr(args, kind, True)
        if args.mode:
            setattr(args, {m: a for a, m in DEPLOY_MODES.items()}[args.mode], True)
    if args.cmd == "pull":
        args.templates = args.only == "templates"
    if args.cmd == "inputs":
        if args.action == "set":
            if not args.target:
                sys.exit("inputs set needs the hero:  inputs set Remiah --photo name.png")
            args.set = args.target
        elif args.action:
            setattr(args, args.action, True)
    if args.cmd not in WRITES:
        return False
    explicit = args.dry_run
    args.dry_run = args.dry_run or not args.apply
    return not args.apply and not explicit


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, targets=False, filters=False):
        p.add_argument("--root", help="override installsRoot (testing)")
        p.add_argument("--dry-run", action="store_true")
        if targets:
            p.add_argument("-w", "--workspace", action="append", help="a specific workspace (repeatable); for deploy it must be home for the set or accept it")
        if filters:
            p.add_argument("--hero")
            p.add_argument("--group", help="prompt group, e.g. drakn-sisters, angel-primes")
            p.add_argument("--stage", help="prompt folder, or stage class: studio or scene")
            p.add_argument("--engine", choices=[*ENGINES, "both"], help="restrict to one engine's workflows (make: which to build; default qwen; both = qwen and firered)")
            p.add_argument("--match", help="substring of the file name")

    s = sub.add_parser("status")
    common(s, True, True)
    s.add_argument("--lint", action="store_true")
    s.add_argument("--templates", action="store_true", help="also compare the ST?_ stage templates")
    s.add_argument("--check", action="store_true", help="exit nonzero if selected generated workflows are missing, stale, unreadable or duplicated")
    s.add_argument("--backup", metavar="RUN", help="verify this workspace-local backup run; requires exactly one --workspace")
    s.add_argument("-v", "--verbose", action="store_true")
    s = sub.add_parser("deploy")
    common(s, True, True)
    s.add_argument("--all", action="store_true", help="no filter: reconcile home sets and templates, restore missing customs; preserve workspace custom edits")
    s.add_argument("--templates", action="store_true", help="deploy the ST?_ stage templates instead of hero workflows")
    s.add_argument("--include", help="extra kinds, comma separated: custom (restore missing only), staged (scenes held back by default)")
    s.add_argument("--mode", choices=["new", "existing", "overwrite", "rebuild"],
                   help="default: update prompt values in place, keeping input, seed and toggles; new: only add files the workspace lacks; existing: only refresh files it already has; "
                        "overwrite: replace the whole file; rebuild: replace the whole file (and the stage templates) but keep the workspace's input image")
    s.add_argument("--workspace-backups", action="store_true", help=argparse.SUPPRESS)  # the default now; still accepted from older commands
    s.add_argument("--prune-customs", action="store_true",
                   help="with --all or --include custom: move _custom workflows the repo no longer has to <install>/.sovereign/retired")
    s.add_argument("--apply", action="store_true", help="really do it (default: preview only)")
    s.add_argument("--version", help="template version to deploy (default: the baseline); V3 adds workflows/_v3 beside their V2 twins, "
                                     "keeping differing files unless --mode rebuild/overwrite")
    s.set_defaults(custom=False, staged=False, existing=False, new_only=False, overwrite=False, rebuild=False)
    s = sub.add_parser("pull")
    common(s, True)
    s.add_argument("--match", help="case-insensitive substring or anchored regex of the workspace-relative path")
    s.add_argument("--force", action="store_true", help="only with --only templates: replace existing repository templates")
    s.add_argument("--only", choices=["templates"], help="pull ST stage templates instead of the _custom folders")
    s.add_argument("--apply", action="store_true", help="really do it (default: preview only)")
    s.set_defaults(templates=False)
    s = sub.add_parser("make")
    common(s, False, True)
    s.add_argument("--create", action="store_true", help="also build workflows that do not exist yet")
    s.add_argument("--prune", action="store_true",
                   help="delete generated workflows of these engines, within the filters, that no source or engine phase builds any more")
    s.add_argument("--rebuild", action="store_true",
                   help="rebuild existing workflows from their master template (its layout and nodes), keeping each input image")
    s.add_argument("--apply", action="store_true", help="really do it (default: preview only)")
    s.add_argument("--input", help="LoadImage file for created workflows")
    s.add_argument("--version", help="template version to build (default: the baseline); V3 writes short-named workflows under workflows/_v3")
    s.add_argument("-v", "--verbose", action="store_true")
    s = sub.add_parser("inputs")
    common(s, True)
    s.add_argument("action", choices=["set", "reset", "photos"],
                   help="set HERO --photo IMAGE: update a hero's original photo; reset: point every workflow back at its default image; "
                        "photos: re-point a chosen photo that the originals tool renamed or moved (workspaces.json, workflows, input folders)")
    s.add_argument("target", nargs="?", help="with set: the hero")
    s.add_argument("--apply", action="store_true", help="really do it (default: preview only)")
    s.add_argument("--force", action="store_true", help="with reset: overwrite images chosen in the workspaces that workspaces.json does not hold")
    s.add_argument("--hero", help="with --reset: only this hero")
    s.add_argument("--stage", help="with --reset: only this prompt folder (alpha, poses, armor ...)")
    s.add_argument("--match", help="with --reset: only workflows whose name contains this")
    s.add_argument("--photo", help="with --set: original photo file name")
    s.add_argument("--flow", help="with --set --photo: the configured alternate flow this photo belongs to")
    sub.choices["inputs"].set_defaults(reset=False, set=None, photos=False)
    s = sub.add_parser("nodes", help='install or update the filename-naming custom node (default: workspaces with "v2": true)')
    common(s, True)
    s.add_argument("--apply", action="store_true", help="really do it (default: preview only)")
    args = ap.parse_args(argv)
    previewed = normalise(args)
    global _run_memo
    _run_memo = {}
    try:
        {"status": cmd_status, "deploy": cmd_deploy, "pull": cmd_pull, "make": cmd_make, "inputs": cmd_inputs,
         "nodes": cmd_nodes}[args.cmd](args)
    finally:
        _run_memo = None
    if previewed:
        print("Preview only: add --apply to do it.")


if __name__ == "__main__":
    main()
