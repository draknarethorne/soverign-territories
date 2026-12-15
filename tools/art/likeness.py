#!/usr/bin/env python3
"""Compare the faces in the original-photo library and report on them by likeness; also the scoring API the rebase engine binds.

Faces are found and turned into an identity vector with OpenCV's YuNet and SFace models (two small files, downloaded once to
the configured per-user model cache; nothing leaves your machine). Every photo is cached by its content, so a rename or a move
costs nothing. Scores are COSINE SIMILARITY AFTER SUBTRACTING THE LIBRARY'S AVERAGE FACE: without that every glamour face looks alike to
the model. Read a score as a ranking inside your own library, not as a yes/no:

    about 0.55 and up   the same person (what a folder's own photos score against each other)
    0.30 to 0.45        very alike: you would think they were cousins; do not use both for different heroes
    below 0.15          different people

The library is <work root>/<Root>/<Name>/gallery. A folder of one person (Angels, Sisters, named Prospects) is a "person" folder;
Artists/* and Various hold many people and are "mixed": they are never used to describe a person, and Various is the pool normal intake places
(Various sits beside Angels; a Prospects/Various is still read). Sisters was called Models until Oct 10; both names work.
Each person folder keeps a z_ file with her name and history (see people.py; `likeness names` lists them).
Thresholds come from data/art/likeness-engine-policy.json; identity anchors and protection come from the library catalogue.

  likeness scan                       read every photo once (cached); lists photos with no usable face
  likeness calibrate                  how reliable the scores are on YOUR library (the thresholds in effect)
  likeness diagnostics                one-pass calibration and active-person folder reports (CSV + Markdown)
  likeness policy                     validate and show the shared, versioned likeness policy
  likeness audit-core [NAMES]         read-only core and low-score report, with catalogue anchors/protection applied
  likeness compare Angelica azaline   how alike two folders are, and the photos that match best
  likeness like path\\to\\photo.jpg      which folders a new photo looks like
  likeness crosscheck                 look-alikes across the lines kept apart (report only)
  likeness loosen                     what would change at looser thresholds (report only)
  likeness names                      who is in each folder (the z_ files); writes the missing ones with --apply
  likeness index | profile | who      the people table, profile edits and casting filters
  likeness promote PROSPECT HERO      swap a Prospect into an Angel folder (preview unless --apply)
  likeness rename PROSPECT NEW_NAME   rename a Prospect or Potential folder (preview unless --apply)

Commands that change files preview first; add --apply to do it. Library intake, cleanup and retirement belong to the
normal engine (normal-rebase.cmd, retire-empty.cmd, likeness-actions.cmd).
"""
import argparse
import collections
import csv
import datetime
import hashlib
import itertools
import json
import pathlib
import re
import shutil
import sys
import time
import types

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/workflows"))
sys.path.insert(0, str(ROOT / "tools/art"))
import comfy_workflows as cw  # noqa: E402
import originals  # noqa: E402
import screens  # noqa: E402
import people  # noqa: E402
import library_backup  # noqa: E402
from likeness_library import domains, metadata, rejections  # noqa: E402
from likeness_library.audit import audit_person, trusted_voter_ids  # noqa: E402
from likeness_library.sandbox import (  # noqa: E402
    is_sandbox_working_path,
    require_sandbox_cache,
    require_sandbox_output,
)
from likeness_library.reconciliation import plan_reconciliation  # noqa: E402
from likeness_library.policy import effective_settings, load_policy  # noqa: E402
from likeness_library.engine import (
    Cache,
    Photo,
    SETTINGS,
    Space,
    apart,
    cluster,
    human_rows,
    is_sister,
    matches,
    new_home,
    pool_home,
    read_library,
    settings,
)
from likeness_library.engine import Embedder as _Embedder  # noqa: E402
from likeness_library.scoring import nz  # noqa: E402
from likeness_library.identity import (
    folder_core,
    identity,
    identity_vec,
    kind_of,
)
from likeness_library.rendering import Renders  # noqa: E402

DATA = cw.model_cache_root()


def configuration():
    return domains.configuration(cw.load_cfg(), cw.PHOTO_ROOTS)


def _likeness_storage_root(work):
    if domains.CURRENT.get() is None:
        return None
    return cw.storage_root(cw.load_cfg(), "likeness", root=work)


def cache_path(args, work):
    if args.cache:
        return args.cache
    return (
        domains.state_path(work, "cache.json", _likeness_storage_root(work))
        or DATA / "likeness_cache.json"
    )


def history_path(work, name, *, legacy=False):
    path = (
        domains.state_path(work, name, _likeness_storage_root(work))
        or DATA / name
    )
    return DATA / name if legacy and not path.exists() else path


class Embedder(_Embedder):
    def __init__(self):
        super().__init__(DATA)
FIRST = ["Alina", "Bea", "Calla", "Dara", "Elise", "Faye", "Gia", "Hana", "Ivy", "Jade", "Kira", "Lena", "Maren", "Nia", "Odette", "Paige", "Quinn", "Rhea",
         "Sabine", "Tessa", "Una", "Vera", "Wren", "Xena", "Yara", "Zoe", "Anya", "Brynn", "Cleo", "Delia", "Esme", "Freya", "Greta", "Hollis", "Iris", "Jules",
         "Keira", "Lia", "Mara", "Neve", "Opal", "Petra", "Rina", "Sia", "Tove", "Uma", "Vienna", "Willa", "Yvette", "Zara"]
LAST = ["Ashby", "Brandt", "Calder", "Dale", "Ellery", "Fenn", "Gray", "Hale", "Ingram", "Jasper", "Keene", "Locke", "Marsh", "Nash", "Orr", "Pryce", "Quill",
        "Rowe", "Sloane", "Thorn", "Vale", "Wilde", "Yates", "Zane", "Ames", "Blythe", "Crane", "Drake", "Eden", "Frost", "Glenn", "Hart", "Ives", "Joyce",
        "Knox", "Lane", "Moss", "North", "Ogden", "Park", "Reyes", "Stone", "Tate", "Voss", "West", "Ford", "Beck", "Cole", "Dunn", "Lowe"]
FIRST.extend("""
Adelaide Ainsley Althea Amara Amelie Anika Annika Arden Ariadne Astrid Aurelia Avalon Beatrix Belle Bianca Blair Briony Cadence Celine Celeste Cerys Colette
Cordelia Dahlia Daphne Delphine Dorian Eira Elara Elodie Eloise Ember Emmeline Estelle Evangeline Fallon Farrah Fiona Florence Francesca Gwendolyn Helena Imogen Ingrid
Isadora Isolde Juno Kaia Kalista Lark Laurel Leona Lilith Linnea Lorelei Lucia Lyra Maeve Magnolia Marcella Margot Marlowe Melody Mira Mirabel Nadia Nelle Noelle
Nova Octavia Olympia Oriana Paloma Pearl Phoebe Rhiannon Romilly Rosalind Rowan Ruby Selene Serena Simone Solene Stella Sylvie Thalia Thea Valentina Vesper Viola Vivienne
Waverly Winona Xanthe Yvonne Zinnia Acacia Adara Afton Alondra Amethyst Anais Anouk April Aria Arwen Ashlyn Aviva Azalea Belen Bellamy Benedetta Briar Brisa
Calliope Camellia Carina Carmen Catarina Cecily Chandra Chiara Cressida Dahl Damaris Danica Davina Eleanora Elspeth Elva Enid Esmeralda Etta Fia Fiorella
Gaia Georgina Giselle Harlow Hestia Ilaria Iliana Ione Isabeau Jacinta Jessamine Jolie Kaori Katerina
""".split())
LAST.extend("""
Abbott Abernathy Adler Alden Alcott Albright Aldridge Amesbury Anders Anderton Archer Armitage Atwood Avery Baird Baldwin Banks Barrow Baxter Beaumont Bellamy
Bellrose Bellerose Berkley Bishop Blackwell Blanchard Bloom Bradford Branson Brantley Brawley Briarbridge Brighton Brookfield Brooks Caldwell Callahan Calloway
Camden Carlisle Carmichael Carrington Carver Chadwick Chambers Chandler Channing Chase Cheshire Cline Colebrook Collier Corbett Corbin Corwin Covington Crawford
Cross Dalton Davenant Davenport Devereux Dorsey Drayton Easton Ellington Elwood Everhart Fairchild Farley Finley Fitzgerald Fletcher Fontaine Forsythe Foster
Foxworth Garland Garrison Gentry Gilbert Godfrey Goodwin Granger Greer Hadley Hargrove Harrington Hartwell Hawthorne Hayward Hensley Holliday Holloway
Hollisworth Inglewood Irving Iverson Jameson Kendall Kingsley Kirkland Knight Langley Langston Larkspur Leighton Lennox Lockwood Lowell Madison Mallory
Manning Marlowe Merritt Middleton Montgomery Monroe Montrose Morrison Newberry Norwood Oakley Oakes Olander Pemberton Penrose Prescott Preston Radcliffe
Ramsey Rathbone Redmond Remington Renshaw Ridley Rivers Rockwell Rosenthal Rothwell Rutherford Sinclair Somerset Sterling Stratton Sutton Templeton Thorne
York
""".split())


def invent_name(seed, taken):
    """A made-up first and last name, the same for the same seed, that no existing folder (or its prefix) already uses.

    Prefer unused surnames when generating distinct person names.
    """
    h = int(hashlib.sha1(seed.encode()).hexdigest(), 16)
    used = {originals.prefix_of(t) for t in taken}
    surnames = {str(t).replace("\\", "/").rsplit("/", 1)[-1].split()[-1].casefold()
                for t in taken if len(str(t).replace("\\", "/").rsplit("/", 1)[-1].split()) >= 2}
    total = len(FIRST) * len(LAST)
    for fresh_surname in (True, False):
        for i in range(total):
            n = (h + i * 7919) % total
            last = LAST[(n // len(FIRST)) % len(LAST)]
            if fresh_surname and last.casefold() in surnames:
                continue
            name = f"{FIRST[n % len(FIRST)]} {last}"
            if originals.prefix_of(name) not in used:
                return name
    return f"Prospect {h % 10000}"


# ---------- plans ----------

class Move:
    def __init__(self, photo, to, reason, score=None, bucket="gallery", force=False):
        self.photo, self.to, self.reason, self.score, self.bucket, self.force = photo, to, reason, score, bucket, force  # force: a photo going home to its artist, which `apart` would otherwise stop

    def as_dict(self):
        return {"file": str(self.photo.path), "to": self.to, "bucket": self.bucket, "reason": self.reason, "score": None if self.score is None else round(self.score, 3)}


def chosen_keys(cfg):
    selected = list(cfg.get("photos", {}).values())
    for flow in cfg.get("flows", {}).values():
        selected.extend(flow.get("photos", {}).values())
    return {photo_key for name in selected if (photo_key := cw.photo_key(name))}


def configured_storage_path(cfg, name, work):
    root = pathlib.Path(work).resolve()
    return cw.storage_root(cfg, name, root=root)


def record_history(done, work):
    """done: [(Move, source folder)] that really moved. Each destination person folder gets one dated line per source (the pool, Various, keeps no file);
    a new folder takes the name its source had when the whole source moved in, else the invented one it was given."""
    groups = collections.OrderedDict()
    for m, src in done:
        groups.setdefault((m.to, m.bucket, str(src)), []).append(m)
    junk_prefix = configured_storage_path(configuration(), "junk", work).relative_to(
        pathlib.Path(work).resolve()
    ).as_posix()
    for (to, bucket, src), ms in groups.items():
        if (
            to.split("/")[-1].lower() == "various"
            or to == junk_prefix
            or to.startswith(junk_prefix + "/")
            or (to.startswith("Artists/") and to.count("/") == 1)
        ):
            continue  # the pool, the junk and an artist's own gallery are not people: no z_ file
        dst = pathlib.Path(work) / to
        src = pathlib.Path(src)
        whole = not any(originals.images(src / sub) for sub in ("gallery", "review"))  # only a folder that moved out entirely passes her name on; a few photos split off a sister are someone else
        inherited = None if src.name.lower() == "various" or not whole else people.name_of(src)
        where = src.relative_to(work).as_posix() if src.is_relative_to(work) else src.name
        if inherited and inherited.lower() != src.name.lower():
            where += f" ({inherited})"
        review = " into review" if bucket == "review" else ""
        people.note(dst, f"+{len(ms)}{review} from {where}: {ms[0].reason}", name=inherited or dst.name)


def execute(moves, work, apply, cache, log=True):
    """Move the files into <to>/<bucket> (gallery, or review for photos to look at; a duplicate of what is already there goes to the source folder's gallery_org in _archive, a different file with the same name is kept under a new one).
    Each destination person folder records the move in its z_ file."""
    domains.require_moves(work, moves)
    rejections.require_legacy_moves(work, moves)
    batch = {"id": datetime.datetime.now().strftime("%Y%m%d-%H%M%S"), "moves": []}
    made, done = 0, []
    for m in moves:
        src = m.photo.path
        if apart(m.photo.key, m.to) and not m.force:
            print(f"  kept apart: {src.name} would go from {m.photo.key} to {m.to} (prospects and artists are never mixed); it stays")
            continue
        dest_dir = pathlib.Path(work) / m.to / m.bucket
        dst = dest_dir / src.name
        if dst == src:
            continue
        if apply:
            dest_dir.mkdir(parents=True, exist_ok=True)
            if dst.exists():
                if cache.sha(dst) == m.photo.sha:
                    keep = originals.archive_dir(src.parent.parent, work, "gallery_org")
                    keep.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(src), str(keep / src.name))
                    print(f"  duplicate already in {m.to}: {src.name} set aside in _archive")
                    continue
                dst = dest_dir / f"{src.stem}_{m.photo.sha[:6]}{src.suffix}"
            shutil.move(str(src), str(dst))
            batch["moves"].append({"from": str(src), "to": str(dst), "sha": m.photo.sha})
            done.append((m, src.parent.parent))
        made += 1
    if apply:
        record_history(done, work)
    if apply and log and batch["moves"]:
        path = history_path(work, "likeness_moves.json")
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(old + [batch], indent=1), encoding="utf-8")
    return made


def after_moves(args, applied):
    if applied and not args.no_originals:
        print("\nrunning originals (rename, scale, prune, re-point) ...")
        originals.main(["--apply", "--no-repoint"] + (["--root", args.root] if args.root else []),
                       configuration=configuration())


# ---------- sheet ----------

def make_sheet(rows, out, size=(112, 140)):
    """rows: [(label, [Photo])] -> a PNG of the faces, one labelled row per entry."""
    from PIL import Image, ImageDraw, ImageOps
    per = 10
    lines = [(lab, ps[i:i + per]) for lab, ps in rows for i in range(0, max(len(ps), 1), per)]
    W, H = size
    sheet = Image.new("RGB", (160 + W * per, (H + 18) * len(lines)), (250, 250, 250))
    d = ImageDraw.Draw(sheet)
    for r, (lab, ps) in enumerate(lines):
        y = r * (H + 18)
        d.text((6, y + H // 2 - 6), lab[:24], fill=(0, 0, 0))
        for c, p in enumerate(ps):
            try:
                im = ImageOps.exif_transpose(Image.open(p.path)).convert("RGB")
                if p.box:
                    bx, by, bw, bh = p.box
                    x0, y0, x1, y1 = bx - 0.3 * bw, by - 0.45 * bh, bx + 1.3 * bw, by + 1.35 * bh
                    im = im.crop((int(max(x0, 0) * im.width), int(max(y0, 0) * im.height), int(min(x1, 1) * im.width), int(min(y1, 1) * im.height)))
                sheet.paste(ImageOps.fit(im, size), (160 + c * W, y))
                d.text((160 + c * W + 2, y + H + 2), p.name[-18:], fill=(90, 90, 90))
            except Exception:  # noqa: BLE001
                pass
    sheet.save(out)
    print(f"sheet saved: {out}")


# ---------- commands ----------

def build(args, with_mixed=False):
    cfg = configuration()
    st = effective_settings(cfg, load_policy(getattr(args, "policy", None)))
    work = pathlib.Path(args.root) if args.root else cw.work_root(cfg)
    st["poolHome"] = next((k for k in st["pool"] if (work / k / "gallery").is_dir()), st["pool"][0])
    if is_sandbox_working_path(work):
        require_sandbox_cache(work, cache_path(args, work))
    cache = Cache(cache_path(args, work))
    if domains.CURRENT.get() and cache.centering_domain != domains.CURRENT.get():
        if cache.centering_mean is not None:
            print(f"Ignoring saved centering from {cache.centering_domain or 'an unstamped legacy domain'}; "
                  f"recompute inside {domains.CURRENT.get()} only.")
        cache.centering_mean = None
    cache.centering_domain = domains.CURRENT.get()
    embed = args.embedder or Embedder()
    photos = read_library(cfg, work, cache, embed, st,
                          with_mixed=with_mixed or domains.CURRENT.get() == "artists")
    mean = cache.centering_mean
    if domains.CURRENT.get() == "artists" and mean is None:
        population = [photo.raw for photo in photos if photo.usable(st["minFace"])]
        mean = np.mean(population, axis=0) if population else None
    return cfg, st, work, cache, Space(photos, st, mean=mean)


def folder_key(space, name):
    n = name.lower()
    hits = [k for k in space.keys if k.lower() == n or k.split("/", 1)[1].lower() == n]
    if not hits:
        hits = [k for k in space.keys if k.split("/")[-1].lower() == n]
    if len(hits) != 1:
        sys.exit(f"'{name}' matches {hits or 'no person folder'}; known: {', '.join(k.split('/', 1)[1] for k in space.keys)}")
    return hits[0]


def cmd_scan(args):
    cfg, st, work, cache, space = build(args)
    bad = [p for p in space.photos if not p.usable(st["minFace"])]
    print(f"{len(space.photos)} photo(s) in {len(space.keys)} person folder(s) and the pool; {len(space.person)} usable")
    for p in bad:
        why = "no face found" if p.faces == 0 else "unreadable" if p.faces < 0 else f"face too small ({p.px}px)"
        print(f"  not usable: {p.key}/{p.name}  ({why})")
    return int(bool(bad)) if getattr(args, "check", False) else 0


def cmd_audit_core(args):
    cfg, st, work, cache, space = build(args)
    catalog = metadata.load_catalog(metadata.path_for_root(work))
    policy = load_policy(getattr(args, "policy", None))
    id_counts = collections.Counter(
        photo_id for photo_id in (metadata.photo_id_from_name(p.name) for p in space.photos) if photo_id
    )
    people_by_folder = collections.defaultdict(list)
    for person_id, person in catalog["people"].items():
        people_by_folder[person["folder"]].append((person_id, person))
    ambiguous_ids = {photo_id for photo_id, count in id_counts.items() if count > 1}
    stale_ids = set()
    for photo in space.photos:
        photo_id = metadata.photo_id_from_name(photo.name)
        if not photo_id or photo_id not in catalog["photos"] or photo_id in ambiguous_ids:
            continue
        photo_record = catalog["photos"][photo_id]
        if metadata.content_sha256(photo.path) != photo_record["contentSha256"]:
            stale_ids.add(photo_id)

    names = {name.lower() for name in (args.names or [])}
    person_keys = sorted({photo.key for photo in space.photos if not matches(photo.key, st["mixed"])})
    keys = [
        key for key in person_keys
        if (not names or key.split("/")[-1].lower() in names)
        and (not args.group or key.split("/", 1)[0].lower() == args.group.lower())
    ]
    print(
        f"Read-only identity-core audit: {len(keys)} folder(s); "
        f"current low-score threshold {st['odd']:.2f}, keep threshold {args.keep:.2f}"
    )
    print("No images are moved. The embedding cache may be updated during the scan.")
    if not names and not args.group:
        active_folders = set(person_keys)
        for person in catalog["people"].values():
            if person["folder"] not in active_folders:
                print(
                    f"Catalogue folder not found: {person['displayName']} -> {person['folder']}; "
                    "identity decisions are not applied"
                )
    for key in keys:
        folder_photos = [p for p in space.photos if p.key == key]
        usable = [p for p in folder_photos if p.usable(st["minFace"])]
        records = people_by_folder.get(key, [])
        folder_conflict = len(records) > 1
        person = records[0][1] if len(records) == 1 else None
        anchor_ids = set(person["identityAnchors"]) if person else set()
        usable_ids = {metadata.photo_id_from_name(photo.name) for photo in usable}
        effective_anchors = (anchor_ids & usable_ids) - stale_ids - ambiguous_ids

        if folder_conflict:
            print(f"\n{key}: catalogue conflict ({len(records)} people records); anchor decisions ignored")
        else:
            mode = "trusted anchors" if effective_anchors else "provisional"
            print(f"\n{key}: {len(folder_photos)} photo(s), {len(usable)} usable; {mode} core")
        if not records:
            print("  no catalogue person record; this is a provisional audit")

        photo_ids = [metadata.photo_id_from_name(photo.name) for photo in usable]
        result = audit_person(
            np.array([photo.vec for photo in usable]),
            photo_ids,
            anchor_ids=anchor_ids if not folder_conflict else (),
            retained_ids=trusted_voter_ids(
                catalog, records[0][0] if person else None,
                [metadata.photo_id_from_name(photo.name) for photo in usable
                 if getattr(photo, "faces", -1) == 1 and getattr(photo, "f2", 0.) <= st.get("multiFace", 0.3)],
                stale_ids=stale_ids, ambiguous_ids=ambiguous_ids,
            ),
            stale_ids=stale_ids,
            ambiguous_ids=ambiguous_ids,
            core_minimum=policy["categoryPolicies"][status_of(key)]["identityCoreMinimumSimilarity"],
            seed_floor=policy["categoryPolicies"][status_of(key)]["identityCoreMinimumSimilarity"],
            minimum_core=policy["categoryPolicies"][status_of(key)]["minimumUsablePhotosForOutlierActions"],
        )
        present_ids = {metadata.photo_id_from_name(photo.name) for photo in folder_photos}
        missing_anchors = sorted(anchor_ids - present_ids)
        if missing_anchors:
            print(f"  catalogue anchors not found in this folder: {', '.join(missing_anchors)}")
        unusable_anchors = sorted((anchor_ids & present_ids) - set(photo_ids))
        if unusable_anchors:
            print(f"  catalogue anchors not usable for scoring: {', '.join(unusable_anchors)}")
        if result["mode"] == "none":
            print("  no eligible core; add usable photos or resolve stale/ambiguous metadata")
        else:
            kind = "trusted" if result["mode"] == "trusted" else "provisional"
            core_names = [usable[i].name for i in result["core_indices"]]
            print(
                f"  {kind} core: {len(core_names)} photo(s)"
                + ("" if result["sufficient"] else " (below the 3-photo audit minimum)")
            )
            if core_names:
                print("  core members: " + ", ".join(core_names))

        core_indices = set(result["core_indices"])
        score_by_photo = {id(photo): result["scores"][i] for i, photo in enumerate(usable)}
        index_by_photo = {id(photo): i for i, photo in enumerate(usable)}

        def photo_row(photo):
            photo_id = metadata.photo_id_from_name(photo.name)
            score = score_by_photo.get(id(photo))
            index = index_by_photo.get(id(photo))
            if photo_id in stale_ids:
                reason = "stale metadata; anchor/protection ignored"
            elif photo_id in ambiguous_ids:
                reason = "duplicate stable photo ID; excluded from core and catalogue decisions"
            elif photo_id in anchor_ids and index is None:
                reason = "anchor file not usable for scoring"
            elif index is not None and index in result["anchor_indices"]:
                reason = "trusted identity anchor"
            elif not photo.usable(st["minFace"]):
                reason = "not usable for face scoring"
            elif score is None:
                reason = "no independent core score"
            elif not result["sufficient"]:
                reason = "small core; score only, no outlier suggestion"
            elif key.startswith("Prospects/") and score < st["odd"]:
                reason = "possible Prospect outlier; report only"
            elif key.startswith("Prospects/") and score < args.keep:
                reason = "borderline Prospect; inspect only"
            elif score < st["odd"]:
                reason = "low score; inspect only, no automatic move"
            elif index in core_indices:
                reason = "provisional core member"
            else:
                reason = "consistent with core"
            return score, photo.name, reason

        ordered = sorted((photo_row(photo) for photo in folder_photos),
                         key=lambda row: (row[0] is None, row[0] if row[0] is not None else 0, row[1].casefold()))
        for rank, (score, name, reason) in enumerate(ordered, 1):
            score_text = "--" if score is None else f"{score:.2f}"
            print(f"  {rank:3}. {score_text:>5}  {name}  [{reason}]")


def cmd_calibrate(args):
    cfg, st, work, cache, space = build(args)
    right = wrong = total = ok = 0
    own, oth = [], []
    for k in space.keys:
        ps = space.by_key[k]
        if len(ps) < 2:
            continue
        for p in ps:
            rank = space.ranking(p.vec, skip=p, own=k, source=k)
            mine = next(s for s, key in rank if key == k)
            best_other = next(((s, key) for s, key in rank if key != k), None)
            if best_other is None:
                continue
            own.append(mine)
            oth.append(best_other[0])
            total += 1
            ok += mine > best_other[0]
            if mine >= st["assign"] and mine - best_other[0] >= st["margin"]:
                right += 1
            if best_other[0] >= st["assign"] and best_other[0] - mine >= st["margin"]:
                wrong += 1
    print(f"{len(space.person)} photos in {len(space.keys)} person folders; leave-one-out against folders with 2 or more photos ({total} photos):")
    if not total:
        print("Calibration needs at least two independent person folders and repeated photos; no statistics fabricated.")
        return 1
    print(f"  the right folder is the best match: {ok}/{total} = {ok / total:.0%}")
    print(f"  own folder score  p10 {np.percentile(own, 10):.2f}  median {np.median(own):.2f}  p90 {np.percentile(own, 90):.2f}")
    print(f"  best other folder p10 {np.percentile(oth, 10):.2f}  median {np.median(oth):.2f}  p90 {np.percentile(oth, 90):.2f}")
    print(f"  with assign >= {st['assign']} and margin >= {st['margin']} (what `sort` moves on its own): {right} confidently right, {wrong} confidently wrong")
    _, pairs = space.pair_matrix()
    v = np.array(list(pairs.values()))
    print(f"folder against folder (different people), {len(v)} pairs: median {np.median(v):.2f}  p90 {np.percentile(v, 90):.2f}  p95 {np.percentile(v, 95):.2f}  max {v.max():.2f}   alike >= {st['alike']}")
    same, diff = [], []
    for k in space.keys:
        ps = space.by_key[k]
        same += [float(a.vec @ b.vec) for a, b in itertools.combinations(ps, 2)]
    ks = space.keys
    for a, b in itertools.combinations(ks, 2):
        diff += [float(x.vec @ y.vec) for x in space.by_key[a][:4] for y in space.by_key[b][:4]]
    print(f"photo against photo: same folder median {np.median(same):.2f} (p10 {np.percentile(same, 10):.2f}); different folders median {np.median(diff):.2f} (p90 {np.percentile(diff, 90):.2f}, p99 {np.percentile(diff, 99):.2f}); cluster >= {st['cluster']}")


def cmd_diagnostics(args):
    from likeness_utils.diagnostics import collect_diagnostics, write_report

    started = time.perf_counter()
    sandbox_root = bool(args.root and is_sandbox_working_path(args.root))
    if sandbox_root:
        require_sandbox_cache(args.root, args.cache)
        if args.out:
            require_sandbox_output(args.root, args.out)
    cfg, st, work, cache, space = build(args)
    loaded = time.perf_counter()
    policy = load_policy(args.policy)
    active_categories = [
        category for category in policy["categoryOrder"] if domains.includes(category)
    ]
    calibration, calibration_photos, folders, photos = collect_diagnostics(
        space, st, active_roots=active_categories
    )
    scored = time.perf_counter()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    report_kind = "artists-diagnostics" if domains.CURRENT.get() == "artists" else "diagnostics"
    reports_root = cw.storage_root(cfg, "reports", root=work)
    output_dir = (
        pathlib.Path(args.out)
        if args.out
        else reports_root / "diagnostics" / f"{report_kind}-{stamp}"
    )
    if not output_dir.is_absolute():
        output_dir = reports_root / output_dir
    reports_root = reports_root.resolve()
    output_dir = output_dir.resolve()
    try:
        output_dir.relative_to(reports_root)
    except ValueError as exc:
        raise ValueError(
            f"diagnostics output must be under the configured reports root: {reports_root}"
        ) from exc
    if sandbox_root:
        require_sandbox_output(args.root, output_dir)
    timings = {
        "load_seconds": loaded - started,
        "score_seconds": scored - loaded,
        "total_seconds": scored - started,
    }
    storage_receipt = cw.storage_configuration_receipt(
        cfg, work, {"diagnosticsOutput": output_dir}
    )
    paths = write_report(
        output_dir, calibration, calibration_photos, folders, photos, timings,
        storage_receipt=storage_receipt,
    )
    eligible = sum(row["eligible"] for row in folders)
    print(
        f"diagnostics: {calibration['eligible_photo_count']} calibrated photos, "
        f"{eligible}/{len(folders)} active folders evaluated, "
        f"{len(photos)} per-photo folder scores"
    )
    print(
        f"elapsed: load/cache {timings['load_seconds']:.2f}s; "
        f"diagnostic scoring {timings['score_seconds']:.2f}s; "
        f"total {timings['total_seconds']:.2f}s"
    )
    print(f"report: {paths['markdown']}")
    print(f"calibration CSV: {paths['calibration_csv']}")
    print(f"calibration photo CSV: {paths['calibration_photo_csv']}")
    print(f"folder summary CSV: {paths['folder_csv']}")
    print(f"folder photo CSV: {paths['photo_csv']}")


def cmd_policy(args):
    policy = load_policy(args.policy)
    print(f"likeness policy: {policy['version']} ({policy['status']})")
    print(json.dumps(policy, indent=2, ensure_ascii=True))


def cmd_compare(args):
    cfg, st, work, cache, space = build(args)
    a, b = folder_key(space, args.a), folder_key(space, args.b)
    _, pairs = space.pair_matrix()
    v = np.array(list(pairs.values()))
    s = pairs.get((a, b)) if (a, b) in pairs else pairs.get((b, a))
    verdict = "the same person" if s >= 0.55 else "very alike" if s >= st["alike"] else "different people" if s < st["odd"] else "somewhat alike"
    print(f"{a}  vs  {b}: {s:.2f}   ({verdict}; more alike than {np.mean(v <= s):.0%} of all pairs)")
    xs = sorted(((float(x.vec @ y.vec), x, y) for x in space.by_key[a] for y in space.by_key[b]), key=lambda t: -t[0])[:5]
    for sc, x, y in xs:
        print(f"    {sc:.2f}  {x.name}  ~  {y.name}")
    if args.sheet:
        make_sheet([(a.split("/", 1)[1], space.by_key[a][:10]), (b.split("/", 1)[1], space.by_key[b][:10])], args.sheet)


def cmd_like(args):
    cfg, st, work, cache, space = build(args)
    embed = args.embedder or Embedder()
    for path in args.paths:
        data = embed(pathlib.Path(path))
        if not data or not data.get("v"):
            print(f"{path}: no face found")
            continue
        vec = nz(np.array(data["v"]) - space.mean)
        print(f"{path}:")
        for s, k in space.ranking(vec)[:6]:
            print(f"    {s:.2f}  {k}")


def cmd_promote(args):
    """Swap a Prospect into an Angel folder and return the existing person to Prospects or Potentials by usable count."""
    cfg, st, work, cache, space = build(args)
    prospect = folder_key(space, args.prospect)
    if not prospect.startswith("Prospects/") or prospect == "Prospects/Various":
        sys.exit("promotion source must be a named Prospects folder")
    hero = next((name for name in cfg.get("photos", {}) if name.casefold() == args.hero.casefold()), None)
    if not hero:
        sys.exit(f"unknown hero '{args.hero}'; known: {', '.join(cfg.get('photos', {}))}")
    source = work / prospect
    current = work / "Angels" / hero
    if not current.is_dir():
        sys.exit(f"current Angel folder not found: {current}")
    if source.resolve() == current.resolve():
        sys.exit("the Prospect and Angel folders are the same")
    current_name = people.name_of(current) or current.name
    current_key = f"Angels/{hero}"
    returned_root = "Prospects" if candidate_photo_count(space, current_key, st) >= 5 else "Potentials"
    returned = work / returned_root / current_name
    if returned.resolve() == source.resolve():
        sys.exit(f"cannot swap folders: the current Angel and source Prospect would share {returned}")
    if returned.exists():
        sys.exit(f"cannot return the current Angel: Prospect folder already exists: {returned}")
    centroid = space.centroid(prospect)
    chosen = best_photo(space, prospect, centroid) if centroid is not None else None
    if chosen is None:
        sys.exit(f"no usable source photo found in {prospect}")
    old_photo = cfg["photos"][hero]
    old_flow_photos = {
        flow: spec["photos"][hero]
        for flow, spec in cfg.get("flows", {}).items()
        if hero in spec.get("photos", {})
    }
    print(f"{prospect} -> Angels/{hero} ({len(originals.images(source / 'gallery'))} gallery photo(s))")
    print(f"Angels/{hero} -> {returned_root}/{current_name} ({len(originals.images(current / 'gallery'))} gallery photo(s))")
    print(f"  selected source photo: {chosen.name}")
    if old_flow_photos:
        print(f"  flow-specific inputs to refresh: {', '.join(old_flow_photos)}")
    if not args.apply:
        print("preview only; add --apply to swap folders, update photo selections, refresh inputs and regenerate derived copies")
        return

    sha = chosen.sha
    moved_current = False
    try:
        returned.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(current), str(returned))
        moved_current = True
        shutil.move(str(source), str(current))
    except OSError as exc:
        if moved_current:
            try:
                shutil.move(str(returned), str(current))
            except OSError as rollback_error:
                sys.exit(f"promotion stopped ({exc}); current Angel rollback failed: {rollback_error}")
        sys.exit(f"promotion stopped; folder moves were rolled back: {exc}")

    people.note(current, f"now the Angel {hero}; promoted from Prospects")
    people.note(returned, f"returned to {returned_root}; replaced as {hero} by {people.name_of(current) or prospect.split('/')[-1]}")
    for cached_path in list(cache.stat):
        path = pathlib.Path(cached_path)
        if path == source or path.is_relative_to(source) or path == current or path.is_relative_to(current) or path == returned or path.is_relative_to(returned):
            cache.stat.pop(cached_path, None)
    cache.save()

    print("\nrunning originals (rename, scale, prune, re-point) ...")
    originals.main(["--apply", "--root", str(work), "--only", hero, "--only", current_name])
    chosen_path = next((p for p in originals.images(current / "gallery") if hashlib.sha1(p.read_bytes()).hexdigest() == sha), None)
    if chosen_path is None:
        sys.exit(f"promotion folders updated, but selected photo {chosen.name} was not found after originals; choose a photo with inputs set {hero}")
    width, height = cfg.get("standardSize") or (944, 1104)
    scaled = cw.derivative_dir(current, "full", (width, height)) / f"{chosen_path.stem}_{width}x{height}.png"
    if not scaled.is_file():
        sys.exit(f"promotion folders updated, but selected scaled photo is missing: {scaled}")

    cfg = cw.load_cfg()
    cw.repoint_photos(cfg, {hero: (old_photo, scaled)}, False)
    refreshed_cfg = cw.load_cfg()
    for flow, previous in old_flow_photos.items():
        if cw.photo_key(previous) != cw.photo_key(old_photo):
            continue
        frame = current / f"frame_{width}x{height}" / f"{chosen_path.stem}_frame_{width}x{height}.png"
        if not frame.is_file():
            print(f"  WARNING flow {flow}: new frame image is missing ({frame}); its previous photo setting was retained")
            continue
        refreshed_cfg.setdefault("flows", {}).setdefault(flow, {}).setdefault("photos", {})[hero] = frame.name
    cw.write_cfg(refreshed_cfg)
    reset_args = types.SimpleNamespace(root=None, hero=hero, stage=None, match=None, dry_run=False, force=True)
    cw.reset_inputs(refreshed_cfg, reset_args)
    print(f"promotion complete: run bin\\refresh.cmd {hero} to regenerate and deploy workflows to the home workspace")


# ---------- pairing ----------

# each angel and the Drakn sister of her element (the codex's pairs); Angelica is the Neutral herald and has no sister
PAIRS = {"Seraphine": "Drakniss", "Ravaelle": "Draknisa", "Haniya": "Drakniya", "Gavrielle": "Draknava", "Sandalyn": "Draknara",
         "Remiah": "Drakneta", "Azaline": "Draknira", "Camaris": "Draknora", "Sammara": "Draknoxa", "Nyxene": "Drakness"}


def cmd_crosscheck(args):
    """Who looks like whom across the lines that are kept apart: one artist's people against another artist's, and prospects against artists' people. Nothing is moved."""
    cfg, st, work, cache, space = build(args)
    thr = args.min if args.min is not None else st["alike"]
    cents, pairs = space.pair_matrix()

    def artist(k):
        parts = k.split("/")
        return parts[1] if parts[0] == "Artists" and len(parts) == 3 else None
    rows = []
    for (a, b), s in pairs.items():
        if s < thr:
            continue
        aa, ab = artist(a), artist(b)
        if aa and ab and aa != ab:
            rows.append((s, "artist ~ artist", a, b))
        elif (aa and b.startswith(("Prospects/", "Potentials/"))) or (ab and a.startswith(("Prospects/", "Potentials/"))):
            rows.append((s, "prospect ~ artist", a, b))
    rows.sort(reverse=True)
    lines = [f"# Likeness across the lines that are kept apart ({datetime.date.today()})", "",
             f"Pairs of people from different artists, or a prospect and an artist's person, scoring {thr:.2f} or more (0.55 is about the same person; 0.30 to 0.45 very alike). Nothing was moved.", "",
             "| score | kind | one | other |", "| --- | --- | --- | --- |"]
    for s, kind, a, b in rows:
        lines.append(f"| {s:.2f} | {kind} | {a} ({len(space.by_key[a])}) | {b} ({len(space.by_key[b])}) |")
        print(f"  {s:.2f}  {kind:18} {a}  ~  {b}")
    out = (
        pathlib.Path(args.out)
        if args.out
        else configured_storage_path(cfg, "reports", work) / "library" / "crosscheck.md"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(rows)} pair(s); written to {out}")


def best_photo(space, key, c):
    """The photo of this person to start a render from: a clear single face that looks like her, large, portrait."""
    from PIL import Image
    best = None
    for p in space.by_key[key]:
        try:
            with Image.open(p.path) as im:
                w, h = im.size
        except Exception:  # noqa: BLE001
            continue
        score = float(p.vec @ c) + min(p.px, 500) / 2500 - (0.15 if p.faces > 1 else 0) - (0.10 if w > h else 0)
        if best is None or score > best[0]:
            best = (score, p)
    return best[1] if best else None


def cleanup_hold(work, add=()):
    """Content hashes of photos `crop` set aside in a review folder because they need a clean-up it could not do: `review` leaves them there (they look like her, which is why they are there)."""
    path = pathlib.Path(work) / "_cleanup_hold.json"
    held = set(json.loads(path.read_text(encoding="utf-8")) if path.exists() else [])
    if set(add) - held:
        held |= set(add)
        path.write_text(json.dumps(sorted(held)), encoding="utf-8")
    return held


def load_review(cfg, work, space, cache, embed, st, wanted=(), include_empty=False):
    """[(folder key, file, Photo or None)] for every file in a person folder's review folder; None when the file has no usable face. Photos held for a clean-up (see cleanup_hold) are not listed."""
    out = []
    held = cleanup_hold(work)
    for group, name, folder in cw.photo_folders(cfg, work):
        key = group if group == name else f"{group}/{name}"
        if (key not in space.by_key and not include_empty) or (
            wanted and name.split("/")[-1].lower() not in wanted
        ):
            continue
        for f in originals.images(folder / "review"):
            sha = cache.sha(f)
            if sha in held:
                continue
            if sha not in cache.emb:
                cache.emb[sha] = embed(f) or {"faces": -1}
            ph = Photo(f, group, name, sha, cache.emb[sha])
            if ph.usable(st["minFace"]):
                ph.vec = nz(ph.raw - space.mean)
            else:
                ph = None
            out.append((key, f, ph))
    cache.save()
    return out


def cmd_loosen(args):
    """What would change if the comparison were looser: counts and examples at lower thresholds, for the photos waiting for a home (Various and the review folders) and for prospects that might be one person. Nothing moves."""
    cfg, st, work, cache, space = build(args)
    embed = args.embedder or Embedder()
    items = [(p.key, p, False) for p in space.photos if matches(p.key, st["pool"]) and p.usable(st["minFace"])]
    items += [(key, ph, True) for key, f, ph in load_review(cfg, work, space, cache, embed, st) if ph]
    info = []
    for key, ph, rev in items:
        rank = [r for r in space.ranking(ph.vec, source=key) if r[1] != key]
        own = float(ph.vec @ space.centroid(key)) if rev and space.centroid(key) is not None else None
        top = rank[0] if rank else (-1.0, "")
        second = max(rank[1][0] if len(rank) > 1 else -1.0, own if own is not None else -1.0)
        info.append({"rev": rev, "key": key, "ph": ph, "own": own, "top": top, "gap": top[0] - second})
    steps = [0.0, 0.05, 0.10, 0.15]
    pool, rev = [i for i in info if not i["rev"]], [i for i in info if i["rev"]]
    print(f"photos waiting for a home: {len(pool)} in Various, {len(rev)} in review folders (with a face)\n")
    print(f"{'setting':44}" + "".join(f"{'now' if s == 0 else '-%.2f' % s:>8}" for s in steps))
    print(f"{'assign (a match must score at least):':44}" + "".join(f"{st['assign'] - s:8.2f}" for s in steps))

    def placed(group, t):
        return [i for i in group if i["top"][0] >= t and i["gap"] >= st["margin"]]

    print(f"{'Various photos that get a home':44}" + "".join(f"{len(placed(pool, st['assign'] - s)):8}" for s in steps))
    print(f"{'review photos sent to someone else':44}" + "".join(f"{len(placed(rev, st['assign'] - s)):8}" for s in steps))
    print(f"{'review photos back to her (--back ' + str(0.20) + ')':44}" + "".join(f"{sum(1 for i in rev if i['own'] is not None and i['own'] >= 0.20 - s and i['own'] >= i['top'][0]):8}" for s in steps))
    print(f"{'review photos clearly not her (--out, odd):':44}" + "".join(f"{sum(1 for i in rev if i['own'] is not None and i['own'] < st['odd'] - s and i['top'][0] < st['assign'] - s):8}" for s in steps))
    now = {id(i) for i in placed(info, st["assign"])}
    extra = [i for i in placed(info, st["assign"] - 0.10) if id(i) not in now]
    print(f"\nat -0.10 these {len(extra)} more would move (the first 12, best match first):")
    for i in sorted(extra, key=lambda i: -i["top"][0])[:12]:
        print(f"  {i['top'][0]:.2f}  {i['key']}/{i['ph'].name[-34:]}  ->  {i['top'][1]}" + (f"   (her own folder {i['own']:.2f})" if i["own"] is not None else ""))
    dest = collections.Counter(i["top"][1] for i in extra)
    if dest:
        print("  where they would go: " + ", ".join(f"{k} {v}" for k, v in dest.most_common(8)))
    # people who may be one person under two folder names
    persons = [k for k in space.keys if len(space.by_key[k]) >= 3 and not k.startswith("Angels/") and not is_sister(k)]
    cents = {k: space.centroid(k) for k in space.keys if len(space.by_key[k]) >= 3}
    pairs = sorted(((float(cents[a] @ cents[b]), a, b) for a, b in itertools.combinations(sorted(cents), 2) if a in persons or b in persons), reverse=True)
    print(f"\nfolders that may be one person (centroid score; the same person is about 0.55 and up):")
    for t in (0.55, 0.45, 0.40, 0.35):
        print(f"  {t:.2f} and up: {sum(1 for s, _, _ in pairs if s >= t)} pair(s)")
    for s, a, b in [p for p in pairs if p[0] >= 0.40][:15]:
        print(f"  {s:.2f}  {a}  ~  {b}")


def junk_reason(p, st, multi=True):
    """Explain a quality exclusion, including a possible additional detected face."""
    if p.raw is None:
        return "no face found" if p.faces == 0 else "cannot be read"
    if p.px < st["minFace"]:
        return f"face too small ({p.px}px)"
    if multi and p.faces > 1 and p.f2 >= st.get("multiFace", 0.3):
        return "2+ faces: possible additional face detected; review required"
    if "_shot_" in p.name and p.box:
        from PIL import Image
        try:
            with Image.open(p.path) as im:
                if screens.is_reel_ui(im.convert("RGB")) and not screens.head_clear(p.box):
                    return "the app's bars cover her head (screenshot)"
        except OSError:
            return "cannot be read"
    return None


def candidate_photo_count(space, key, st):
    count = 0
    for photo in space.by_key.get(key, []):
        if hasattr(photo, "usable"):
            if not photo.usable(st["minFace"]):
                continue
            if junk_reason(photo, st):
                continue
        count += 1
    return count


def pairing_candidate_score(similarity, photo_count, target, low, high):
    """Return likeness fit, a bounded photo-variety bonus, and their combined ranking cost."""
    likeness_cost = abs(similarity - target) + 2 * max(0.0, low - similarity) + 2 * max(0.0, similarity - high)
    photo_bonus = 0.06 if photo_count >= 20 else 0.04 if photo_count >= 15 else 0.02 if photo_count >= 10 else 0.0
    return {
        "likeness_cost": likeness_cost,
        "photo_bonus": photo_bonus,
        "cost": likeness_cost - photo_bonus,
    }


INDEX_COLUMNS = ["status", "folder", "name", "photos", "headshots", "review", "best_prime_photo", "looks_like", "looks_like_score", "reserved", *people.PROFILE_KEYS]


def library_people(cfg, st, work):
    """[(key, path)] of every person folder (angel, sister, prospect, an artist's person), not the pool or an artist's own mixed folder."""
    out = []
    for group, name, folder in cw.photo_folders(cfg, work):
        if domains.CURRENT.get():
            domains.require_path(work, folder)
        key = group if group == name else f"{group}/{name}"
        if matches(key, st["mixed"]):
            continue
        out.append((key, folder))
    return out


def status_of(key):
    top = key.split("/")[0]
    return "Sisters" if top in cw.SISTER_ROOTS else top


def cmd_index(args):
    """The table to pick from: one row per person (angel, sister, prospect, an artist's person) with her name, photo counts, best Prime photo, who she looks like, whether she is reserved, and the profile you set
    (sex, type, roles, elements, tier, tags). Written to <work>/people_index.csv (opens in a spreadsheet) and .md. Edit the profile columns in the spreadsheet and run `index --import people_index.csv --apply`
    to write them back into the z_ files; the z_ file keeps the why."""
    cfg, st, work, cache, space = build(args)
    if args.imp:
        return import_profiles(args, cfg, st, work)
    top = [k for k in space.keys if k.startswith("Angels/") or is_sister(k)]
    rows = []
    for key, folder in library_people(cfg, st, work):
        pf = people.profile(folder)
        ps = space.by_key.get(key, [])
        c = space.centroid(key) if ps else None
        best = best_photo(space, key, folder_core(space, key)[3]) if len(ps) >= 2 else (ps[0] if ps else None)
        like = max(((float(c @ space.centroid(t)), t) for t in top if t != key and space.by_key.get(t)), default=(None, ""), key=lambda r: r[0]) if c is not None else (None, "")
        rows.append({
            "status": status_of(key), "folder": key.split("/", 1)[1], "name": people.name_of(folder) or "",
            "photos": len(originals.images(folder / "gallery")), "headshots": len({p.name.lower() for d in cw.gallery_derivative_dirs(folder, "head", cfg.get('standardSize', [944, 1104])) for p in d.glob("*.png")}),
            "review": len(originals.images(folder / "review")), "best_prime_photo": best.name if best else "",
            "looks_like": like[1].split("/", 1)[1] if like[1] and like[0] is not None and like[0] >= 0.20 else "", "looks_like_score": f"{like[0]:.2f}" if like[0] is not None and like[0] >= 0.20 else "",
            "reserved": "yes" if people.reserved(folder) else "",
            **{k: "; ".join(pf.get(k, [])) for k in people.PROFILE_KEYS},
        })
    order = {"Angels": 0, "Sisters": 1, "Prospects": 2, "Potentials": 3, "Artists": 4}
    rows.sort(key=lambda r: (order.get(r["status"], 9), r["folder"].lower()))
    import csv
    stem = "artists_index" if domains.CURRENT.get() == "artists" else "people_index"
    csv_path, md_path = work / f"{stem}.csv", work / f"{stem}.md"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=INDEX_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    classified = [r for r in rows if r["type"] or r["roles"] or r["elements"]]
    lines = ["# People index", "", f"{len(rows)} people; {len(classified)} classified. Edit the profile columns (sex, type, roles, elements, tier, tags) in `people_index.csv` and run `likeness index --import people_index.csv --apply`.", "",
             "| status | folder | name | photos | head | review | looks like | reserved | sex | type | roles | elements | tier | tags |", "| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        lines.append(f"| {r['status']} | {r['folder']} | {r['name']} | {r['photos']} | {r['headshots']} | {r['review']} | {(r['looks_like'] + ' ' + r['looks_like_score']).strip()} | {r['reserved']} | {r['sex']} | {r['type']} | {r['roles']} | {r['elements']} | {r['tier']} | {r['tags']} |")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(rows)} people ({len(classified)} classified): {csv_path}\n  and {md_path}")


def split_values(cell):
    """'a; b' or 'a, b' -> ['a', 'b']; '-' alone means nothing (clears the key)."""
    vals = [v.strip() for v in re.split(r"[;,]", cell or "") if v.strip()]
    return [] if vals == ["-"] else vals


def import_profiles(args, cfg, st, work):
    import csv
    path = pathlib.Path(args.imp)
    path = path if path.exists() else work / args.imp
    by_folder = {(status_of(k) + "/" + k.split("/", 1)[1]).lower(): f for k, f in library_people(cfg, st, work)}
    changed = unknown = 0
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            folder = by_folder.get(f"{row.get('status', '')}/{row.get('folder', '')}".lower())
            if folder is None:
                unknown += 1
                print(f"  not a person folder: {row.get('status')}/{row.get('folder')}")
                continue
            values = {k: split_values(row.get(k)) for k in people.PROFILE_KEYS if k in row}
            old = people.profile(folder)
            if all(values.get(k, []) == old.get(k, []) for k in people.PROFILE_KEYS if k in values):
                continue
            changed += 1
            print(f"  {row['status']}/{row['folder']}: " + "; ".join(f"{k}={', '.join(v) or '-'}" for k, v in values.items() if v != old.get(k, [])))
            if args.apply:
                people.set_profile(folder, values)
    print(f"{changed} profile(s) " + ("written" if args.apply else "would change (preview; add --apply)") + (f", {unknown} unknown row(s)" if unknown else ""))


def cmd_profile(args):
    """Set the profile of one or more people: likeness profile "Rhea Ives" "Mara Lowe" --type "dark elf" --roles rogue,assassin --elements Darkness --sex f (values replace; an empty value clears the key)."""
    cfg = configuration()
    st = settings(cfg)
    work = pathlib.Path(args.root) if args.root else cw.work_root(cfg)
    people_ = library_people(cfg, st, work)
    values = {k: split_values(getattr(args, k)) for k in people.PROFILE_KEYS if getattr(args, k) is not None}
    if not values:
        sys.exit("give at least one of --" + ", --".join(people.PROFILE_KEYS))
    for n in args.names:
        hits = [(k, f) for k, f in people_ if n.lower() in (k.lower(), k.split("/", 1)[1].lower(), k.split("/")[-1].lower())]
        if len(hits) != 1:
            sys.exit(f"'{n}' matches {len(hits)} people: {[k for k, _ in hits]}")
        k, folder = hits[0]
        print(f"{k}: " + ("changed" if people.set_profile(folder, values) else "already so"))


def cmd_who(args):
    """Who could play a part: filter the profile by sex, type, roles, elements, tier or tag (a word matches inside a value; every filter must match). Prospects and artists by default; --all adds angels and sisters.
    Reserved people (they look like a top-tier angel or sister) are marked: keep them off cards below the top tier."""
    cfg = configuration()
    st = settings(cfg)
    work = pathlib.Path(args.root) if args.root else cw.work_root(cfg)
    want = {k: getattr(args, k).lower() for k in people.PROFILE_KEYS if getattr(args, k)}
    shown = 0
    for key, folder in library_people(cfg, st, work):
        if not args.all and status_of(key) not in ("Prospects", "Artists"):
            continue
        pf = people.profile(folder)
        if any(not any(w in v.lower() for v in pf.get(k, [])) for k, w in want.items()):
            continue
        if not want and pf:
            continue  # with no filter: the people still to classify
        shown += 1
        print(f"  {status_of(key):9} {key.split('/', 1)[1]:26} {people.name_of(folder) or '':20} {len(originals.images(folder / 'gallery')):3} photos  "
              + "  ".join(f"{k}: {', '.join(v)}" for k, v in pf.items()) + ("   [reserved]" if people.reserved(folder) else ""))
    print(f"{shown} " + ("match" if want else "still to classify"))


def cmd_names(args):
    """Who is in each folder: the z_ file of every person folder. A folder without one gets it made from the move log (the name of the person most of its photos came from, else its own name)."""
    cfg, st, work, cache, space = build(args)
    log = history_path(work, "likeness_moves.json", legacy=True)
    batches = json.loads(log.read_text(encoding="utf-8")) if log.exists() else []
    came = collections.defaultdict(lambda: collections.defaultdict(int))  # folder -> (date, source folder) -> photos
    for b in batches:
        date = f"{b['id'][:4]}-{b['id'][4:6]}-{b['id'][6:8]}"
        for mv in b["moves"]:
            src, dst = pathlib.Path(mv["from"]), pathlib.Path(mv["to"])
            if not (src.is_relative_to(work) and dst.is_relative_to(work)):
                continue
            s, d = src.parent.parent.relative_to(work).as_posix(), dst.parent.parent.relative_to(work).as_posix()
            if s != d:
                came[d][(date, s)] += 1
    rows = []
    for key in sorted(space.keys):
        folder = work / key
        got = people.read(folder)
        if got:
            rows.append((key, got[0], len(got[1]), "has z_ file"))
            continue
        srcs = collections.defaultdict(int)
        for (date, s), n in came.get(key, {}).items():
            srcs[s] += n
        eligible = [s for s in srcs if not matches(s, st["pool"] + st["mixed"]) and s.split("/")[0] not in ("Angels", *cw.SISTER_ROOTS)]  # a person's name comes from a prospect or an artist's person, never from the pool or another angel
        best = max(eligible, key=lambda s: srcs[s], default=None)
        own = key.split("/")[-1]
        name = (people.name_of(work / best) if best and (work / best).is_dir() else None) or (best.split("/")[-1] if best else own.title() if own.islower() else own)
        hist = [f"{date} +{n} from {s}" for (date, s), n in sorted(came.get(key, {}).items())]
        rows.append((key, name, len(hist), "new z_ file"))
        if args.apply:
            people.write(folder, name, hist)
    print(f"{'folder':32} {'name':26} history  note")
    for key, name, n, note in rows:
        print(f"{key:32} {name:26} {n:7}  {note}")
    made = sum(1 for r in rows if r[3] == "new z_ file")
    print(f"\n{len(rows)} person folder(s); {made} without a z_ file" + ("; written" if args.apply and made else ("; add --apply to write them" if made else "")))


def cmd_rename(args):
    """Rename a Prospect or Potential folder and its recorded name, preserving history and updating photo names."""
    cfg = configuration()
    work = pathlib.Path(args.root) if args.root else cw.work_root(cfg)
    requested = args.prospect.strip()
    requested_root = next((root for root in ("Prospects", "Potentials")
                           if requested.casefold().startswith(f"{root.casefold()}/")), None)
    if requested_root:
        requested = requested[len(requested_root) + 1:]
    new_name = args.new_name.strip()
    invalid = '<>:"/\\|?*'
    if (not requested or not new_name or new_name != args.new_name
            or any(ch in invalid or ord(ch) < 32 for ch in new_name)
            or new_name.endswith((".", " "))):
        sys.exit("use a non-empty folder name without Windows path or filename characters")
    roots = [work / requested_root] if requested_root else [work / "Prospects", work / "Potentials"]
    matches = [p for root in roots if root.is_dir() for p in root.iterdir()
               if p.is_dir() and p.name.casefold() == requested.casefold()]
    if len(matches) != 1 or matches[0].name.casefold() == "various":
        sys.exit(f"not one Prospect or Potential person folder: {args.prospect}")
    folder = matches[0]
    root_name = folder.parent.name
    destination = folder.with_name(new_name)
    if destination != folder and destination.exists():
        sys.exit(f"Prospect folder already exists: {destination.name}")
    if destination == folder:
        print(f"Prospect already has this folder name: {new_name}")
        return
    old_recorded_name = people.name_of(folder) or folder.name
    print(f"{root_name}/{folder.name} -> {root_name}/{new_name}")
    print(f"  recorded name: {old_recorded_name} -> {new_name}")
    if not args.apply:
        print("preview only; add --apply to create a full backup and rename the folder")
        return

    backup = library_backup.create_backup(
        work,
        cfg.get("paths", {}).get("inputsRoot"),
        ROOT / "workflows" / "workspaces.json",
        apply=True,
    )
    print(f"full pre-rename snapshot: {backup}")
    old_record = people.find(folder)
    old_record_bytes = old_record.read_bytes() if old_record else None
    folder.rename(destination)
    try:
        people.adopt(destination, new_name, f"renamed prospect from {old_recorded_name}")
        old_key, new_key = f"{root_name}/{folder.name}", f"{root_name}/{new_name}"
        different = cfg.get("likeness", {}).get("different", [])
        changed = False
        for pair in different:
            for index, value in enumerate(pair):
                if value.casefold() == old_key.casefold():
                    pair[index] = new_key
                    changed = True
        if changed:
            cw.write_cfg(cfg)
    except Exception:
        destination.rename(folder)
        for record in (folder / "gallery").glob("z_*.txt"):
            if not old_record or record.name != old_record.name:
                record.unlink()
        if old_record_bytes is not None:
            (folder / "gallery" / old_record.name).write_bytes(old_record_bytes)
        raise
    after_moves(args, True)


def main(argv=None, embedder=None):
    ap = argparse.ArgumentParser(
        description="General library boundary (Artists excluded).\n" + __doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="the folder that holds Angels, Sisters, Prospects, Potentials, Artists and Various (default: workspaces.json paths.productionRoot)")
    ap.add_argument("--cache", help="embedding cache file; sandbox analysis must keep it inside Working")
    ap.add_argument("--no-originals", action="store_true", help="after a rename, do not run the originals tool")
    ap.add_argument("--dry-run", action="store_true", help="preview only; cannot combine with --apply")
    ap.add_argument("--check", action="store_true", help="read-only scan alias; use without a subcommand")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *positional, apply=False, sheet=False, **kw):
        s = sub.add_parser(name, **kw)
        for a in positional:
            s.add_argument(a)
        if apply:
            s.add_argument("--apply", action="store_true", help="really change the files (default: preview only)")
        if sheet:
            s.add_argument("--sheet", help="save a picture of the faces involved to this PNG")
        s.set_defaults(fn=fn)
        return s

    add("scan", cmd_scan)
    s = add("audit-core", cmd_audit_core)
    s.add_argument("names", nargs="*", help="folders to audit (default: all person folders)")
    s.add_argument("--policy", help="versioned likeness policy JSON (default: shared policy)")
    s.add_argument("--group", help="only folders under this group, such as Prospects or Angels")
    s.add_argument("--keep", type=float, default=0.25, help="score below which a Prospect is marked borderline (default: 0.25)")
    add("calibrate", cmd_calibrate)
    s = add("diagnostics", cmd_diagnostics)
    s.add_argument("--out", help="new output directory for Markdown and CSV evidence (default: configured reports root/diagnostics/diagnostics-<UTC timestamp>)")
    s.add_argument("--policy", help="versioned likeness policy JSON (default: shared policy)")
    s = add("policy", cmd_policy)
    s.add_argument("--policy", help="versioned policy JSON (default: data\\art\\likeness-engine-policy.json)")
    add("compare", cmd_compare, "a", "b", sheet=True)
    add("like", cmd_like).add_argument("paths", nargs="+")
    add("promote", cmd_promote, "prospect", "hero", apply=True)
    add("rename", cmd_rename, "prospect", "new_name", apply=True)
    s = add("crosscheck", cmd_crosscheck)
    s.add_argument("--min", type=float, help="report pairs at or above this score (default: settings alike, 0.30)")
    s.add_argument("--out", help="write the report here (default: configured reports root/library/crosscheck.md)")
    add("loosen", cmd_loosen)
    add("names", cmd_names, apply=True)
    s = add("index", cmd_index, apply=True)
    s.add_argument("--policy", help="versioned likeness policy JSON (use the saved run policy for sandbox reports)")
    s.add_argument("--import", dest="imp", help="read the profile columns of this CSV (as written by index) back into the z_ files")
    s = add("profile", cmd_profile)
    s.add_argument("names", nargs="+", help="folders")
    for k in people.PROFILE_KEYS:
        s.add_argument(f"--{k}", help=f"{k}: one or more values separated by commas")
    s = add("who", cmd_who)
    for k in people.PROFILE_KEYS:
        s.add_argument(f"--{k}", help=f"only people whose {k} contains this word")
    s.add_argument("--all", action="store_true", help="also angels and sisters")
    raw = list(sys.argv[1:] if argv is None else argv)
    if "--check" in raw and not any(token in sub.choices for token in raw):
        raw.append("scan")
    args = ap.parse_args(raw)
    if args.dry_run and getattr(args, "apply", False):
        ap.error("--dry-run cannot be combined with apply")
    if args.dry_run and args.cmd not in ("scan", "policy"):
        ap.error("--dry-run is supported for scan/policy only; reports write explicit outputs")
    args.embedder = embedder
    for k in ("apply", "sheet", "all"):
        if not hasattr(args, k):
            setattr(args, k, None if k == "sheet" else False)
    try:
        with domains.activate("general", read_only=args.check or args.dry_run):
            if args.cache is None:
                cfg = configuration()
                work = pathlib.Path(args.root) if args.root else cw.work_root(cfg)
                args.cache = str(cache_path(args, work))
            return args.fn(args)
    except (OSError, ValueError) as error:
        ap.exit(1, f"likeness general: {error}\n")


if __name__ == "__main__":
    sys.exit(main() or 0)
