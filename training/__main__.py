"""Train or compare PyRate waypoint policies from the repository root."""

import argparse
import json
from pathlib import Path

from training.baselines import RandomPolicy, SteeringPolicy
from training.evaluate import evaluate
from training.methods import load_method
from training.waypoints import WaypointEnv

DEFAULT_CHECKPOINT = Path("training/runs/ppo.zip")
BASELINES = {"random", "steering"}


def positive_int(value: str) -> int:
    result = int(value)
    if result < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return result


def nonnegative_int(value: str) -> int:
    result = int(value)
    if result < 0:
        raise argparse.ArgumentTypeError("must be a nonnegative integer")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    train = commands.add_parser("train", help="train a policy and save a checkpoint")
    train.add_argument("--method", default="ppo", help="ppo or an importable method module")
    train.add_argument("--steps", type=positive_int, default=50_000)
    train.add_argument("--seed", type=nonnegative_int, default=0)
    train.add_argument("--checkpoint", type=Path)

    score = commands.add_parser("evaluate", help="score a policy on seeded courses")
    score.add_argument("--method", default="ppo", help="ppo, random, steering, or a method module")
    score.add_argument("--episodes", type=positive_int, default=30)
    score.add_argument("--seed", type=nonnegative_int, default=10_000, help="first course seed")
    score.add_argument("--checkpoint", type=Path)

    args = parser.parse_args()
    if args.method in BASELINES:
        if args.command == "train":
            parser.error(f"{args.method} is an evaluation baseline.")
        if args.checkpoint is not None:
            parser.error(f"{args.method} does not use a checkpoint.")
    elif args.checkpoint is None and args.method != "ppo":
        parser.error("Pass --checkpoint for a custom method.")

    checkpoint = args.checkpoint or DEFAULT_CHECKPOINT
    env = WaypointEnv()
    try:
        if args.command == "train":
            method = load_method(args.method)
            checkpoint.parent.mkdir(parents=True, exist_ok=True)
            print(f"Training {args.method} for at least {args.steps:,} steps (seed {args.seed}).", flush=True)
            method.train(env, steps=args.steps, seed=args.seed, checkpoint=checkpoint)
            print(f"Saved checkpoint to {checkpoint}")
            return

        if args.method == "random":
            policy = RandomPolicy(env.action_space.n)
        elif args.method == "steering":
            policy = SteeringPolicy()
        else:
            if not checkpoint.exists():
                parser.error(f"Checkpoint does not exist: {checkpoint}")
            policy = load_method(args.method).load(checkpoint)
        seeds = range(args.seed, args.seed + args.episodes)
        print(json.dumps({"method": args.method, **evaluate(env, policy, seeds)}, indent=2))
    finally:
        env.close()


if __name__ == "__main__":
    main()
