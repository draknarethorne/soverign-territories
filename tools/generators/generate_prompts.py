#!/usr/bin/env python3
"""Generate selected art and video prompts from their source JSON cards."""
import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "generators"))
import gen_animation  # noqa: E402
import gen_prompt  # noqa: E402


def generate(render, paths, dry_run):
    failed = []
    outputs = set()
    for path in paths:
        try:
            outputs.add(render(path, dry_run=dry_run))
        except SystemExit as error:
            print(f"FAILED {path}: {error}")
            failed.append(path)
    return outputs, failed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", default="*", help="source group, e.g. drakn-sisters")
    parser.add_argument("--slug", default="*", help="hero/entity slug within the group")
    parser.add_argument("--stage", default="*", help="source stage folder or class: studio, scene")
    parser.add_argument("--family", help="source family folder")
    parser.add_argument("--cleanup", action="store_true", help="preview removal of stale art prompts in touched folders")
    parser.add_argument("--yes", action="store_true", help="with --cleanup, apply stale art-prompt removal")
    parser.add_argument("--dry-run", action="store_true", help="render selected prompts without writing")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--art-only", action="store_true", help="generate art prompts only")
    selection.add_argument("--video-only", action="store_true", help="generate video prompts only")
    args = parser.parse_args(argv)
    if args.yes and not args.cleanup:
        parser.error("--yes requires --cleanup")
    if args.cleanup and args.video_only:
        parser.error("--cleanup applies to art prompts; do not combine it with --video-only")

    art_paths = [] if args.video_only else [
        str(path.relative_to(ROOT)).replace("\\", "/")
        for path in gen_prompt.iter_card_paths(args.group, args.slug, args.stage, args.family)
    ]
    video_paths = [] if args.art_only else gen_animation.iter_card_paths(
        args.group, args.slug, args.stage, args.family
    )
    if not art_paths and not video_paths:
        parser.error("No art or animation cards matched the given filters.")

    if not args.video_only:
        gen_prompt.PROMPT_CHANGES.clear()
        art_outputs, art_failed = generate(gen_prompt.generate, art_paths, args.dry_run)
        print("art prompts: " + gen_prompt.change_summary() + (" (dry run)" if args.dry_run else ""))
        if art_failed:
            sys.exit(f"ERROR: {len(art_failed)} art prompt generation(s) failed; later phases were not run.")

        if args.cleanup:
            found = gen_prompt.cleanup_orphans(art_outputs, apply=args.yes and not args.dry_run)
            if found:
                verb = "removed" if args.yes and not args.dry_run else "would remove"
                print(f"art prompt cleanup: {verb} {len(found)} orphaned file(s):")
                for path in found:
                    print(f"  - {path}")
            else:
                print("art prompt cleanup: no orphaned files found")

    if not args.art_only:
        gen_prompt.PROMPT_CHANGES.clear()
        try:
            art_sources = gen_animation.art_source_paths() if video_paths else {}
        except ValueError as error:
            sys.exit(f"ERROR: cannot resolve animation art sources: {error}")
        _video_outputs, video_failed = generate(
            lambda path, **options: gen_animation.generate(path, art_sources=art_sources, **options),
            video_paths, args.dry_run,
        )
        print("video prompts: " + gen_prompt.change_summary() + (" (dry run)" if args.dry_run else ""))
        if video_failed:
            sys.exit(f"ERROR: {len(video_failed)} video prompt generation(s) failed.")


if __name__ == "__main__":
    main()
