"""Command-line entry point of the research toolkit."""

from __future__ import annotations

import argparse

from opstate.models import MODELS


def _train(args: argparse.Namespace) -> None:
    from opstate.train import TrainConfig, train

    name = args.name or f"{args.model}_{args.labels}_s{args.size}_seed{args.seed}"
    config = TrainConfig(
        name=name,
        model=args.model,
        labels=args.labels,
        size=args.size,
        epochs=args.epochs,
        balance=args.balance,
        seed=args.seed,
    )
    result = train(config)
    test = result["test"]
    print(
        f"{name}: best epoch {result['best_epoch']}, "
        f"test accuracy {test['accuracy']:.4f}, macro-F1 {test['macro_f1']:.4f}, "
        f"{result['train_minutes']} min"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="opstate", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    train = commands.add_parser("train", help="train an expression model on FER+")
    train.add_argument("--model", choices=sorted(MODELS), default="resnet_lite_32")
    train.add_argument("--labels", choices=("distribution", "majority"), default="distribution")
    train.add_argument("--size", type=int, default=64)
    train.add_argument("--epochs", type=int, default=60)
    train.add_argument("--balance", type=float, default=0.5)
    train.add_argument("--seed", type=int, default=0)
    train.add_argument("--name")
    train.set_defaults(handler=_train)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.handler(args)


if __name__ == "__main__":
    main()
