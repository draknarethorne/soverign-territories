"""Compose identity evidence from photo cores, configured cast photos, and optional renders."""

import numpy as np

import comfy_workflows as cw
from likeness_library.scoring import core_scores, nz


SAME_LOOK = 0.35


def kind_of(key):
    group = key.split("/")[0]
    return "sister" if group in cw.SISTER_ROOTS else "angel" if group == "Angels" else None


def identity(space, cfg, rend, key):
    """Combine the configured cast photo vector with agreeing render evidence."""
    photos = space.by_key.get(key, [])
    hero = key.split("/")[-1]
    chosen = {
        cw.photo_key(name)
        for character, name in cfg.get("photos", {}).items()
        if character.lower() == hero.lower() and cw.photo_key(name)
    }
    chosen_photos = [photo for photo in photos if cw.photo_key(photo.name) in chosen]
    chosen_vector = nz(np.mean([photo.vec for photo in chosen_photos], axis=0)) if chosen_photos else None
    kind = kind_of(key)
    render = rend.centroid(hero, kind) if rend and kind else None
    render_vector = render[0] if render else None
    seeds, conflict = [], False
    if chosen_vector is not None:
        seeds.append(chosen_vector)
    if render_vector is not None:
        if chosen_vector is None or float(chosen_vector @ render_vector) >= SAME_LOOK:
            seeds.append(render_vector)
        else:
            conflict = True
    return {
        "chosen": chosen_photos,
        "c": chosen_vector,
        "r": render_vector,
        "nr": render[1] if render else 0,
        "seed": nz(np.sum(seeds, axis=0)) if seeds else None,
        "conflict": conflict,
    }


def folder_core(space, key, ident=None):
    photos = space.by_key[key]
    _scores, core, centroid = core_scores(
        np.array([photo.vec for photo in photos]),
        ident["seed"] if ident else None,
    )
    return photos, _scores, core, centroid


def identity_vec(centroid, ident):
    """Include the render vector only when it agrees with the photo identity core."""
    render = ident["r"] if ident else None
    return nz(centroid + render) if render is not None and float(centroid @ render) >= SAME_LOOK else centroid
