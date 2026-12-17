"""Offline generate, validate, release, oracle and score entry points."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from .generate import generate_dataset, write_dataset, read_records, canonical_json
from .physics import load_config


def _dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0].startswith("--"):
        argv.insert(0, "generate")
    parser = argparse.ArgumentParser(description="AstroMind-TAES v2.1 (offline)")
    subparsers = parser.add_subparsers(dest="command", required=True)
    defaults = load_config()["generation"]
    for command in ("generate", "release"):
        sub = subparsers.add_parser(command)
        sub.add_argument("--split", choices=("dev", "test", "dryrun"), default="dev")
        sub.add_argument("--n-per-archetype", type=int, default=defaults["n_per_archetype"])
        sub.add_argument("--seed", type=int)
        sub.add_argument("--dev-seed", type=int, default=defaults["dev_seed"])
        sub.add_argument("--test-seed", type=int, default=defaults["test_seed"])
        sub.add_argument("--out", type=Path)
        if command == "release":
            sub.add_argument("--repeat-out", type=Path)
    sub = subparsers.add_parser("validate")
    sub.add_argument("directory", type=Path)
    sub.add_argument("--repeat-dir", type=Path, required=True)
    sub.add_argument("--output", type=Path, required=True)
    sub = subparsers.add_parser("oracle")
    sub.add_argument("prompt", type=Path)
    sub = subparsers.add_parser("score")
    sub.add_argument("directory", type=Path)
    sub.add_argument("predictions", type=Path, help="JSON condition -> item_id -> answer")
    sub.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command in ("generate", "release"):
        root = Path(__file__).resolve().parent
        out = args.out or root / "data" / ("dryrun_check" if args.split == "dryrun" else args.split)
        seed = args.seed if args.seed is not None else (args.test_seed if args.split == "test" else args.dev_seed)
        records = generate_dataset(args.split, args.n_per_archetype, seed, dev_seed=args.dev_seed, test_seed=args.test_seed)
        metadata = {"split": args.split, "seed": seed, "n_per_archetype": args.n_per_archetype,
                    "dev_seed": args.dev_seed, "test_seed": args.test_seed}
        summary = write_dataset(records, out, metadata)
        print(canonical_json(summary), flush=True)
        if args.command == "generate":
            return 0
        repeat = args.repeat_out or root / "data" / "determinism" / out.name
        if out.resolve() == repeat.resolve():
            parser.error("repeat output must be a distinct directory")
        # A fresh interpreter regenerates every artifact from the same master seed.
        environment = os.environ.copy()
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        command = [sys.executable, "-m", "astromind_taes", "generate", "--split", args.split,
                   "--n-per-archetype", str(args.n_per_archetype), "--seed", str(seed),
                   "--dev-seed", str(args.dev_seed), "--test-seed", str(args.test_seed), "--out", str(repeat)]
        subprocess.run(command, check=True, env=environment)
        return _validate(records, out, repeat, out.parent / f"{out.name}_gates.json", diagnostics=True)
    if args.command == "validate":
        return _validate(read_records(args.directory), args.directory, args.repeat_dir, args.output, diagnostics=True)
    if args.command == "oracle":
        from .oracle import solve
        print(canonical_json(solve(args.prompt.read_text(encoding="utf-8"))))
        return 0
    from .scoring import score, write_report
    predictions = json.loads(args.predictions.read_text(encoding="utf-8"))
    write_report(score(read_records(args.directory), predictions), args.output)
    return 0


def _validate(records, out, repeat, output, diagnostics=False):
    from . import validation
    evidence = validation.execute_counterexamples(records)
    gates = validation.run_gates(records, out, repeat, evidence)
    _dump(output, gates)
    _dump(Path(output).with_name(Path(output).stem + "_counterexamples.json"), evidence)
    if diagnostics:
        _dump(Path(output).with_name(Path(output).stem.replace("_gates", "") + "_diagnostics.json"), validation.diagnostics(records))
    print(canonical_json({key: value["passed"] for key, value in gates.items()}), flush=True)
    return 0 if all(value["passed"] for value in gates.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
