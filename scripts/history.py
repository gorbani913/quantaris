"""Explicit local public-history backup, non-overwriting restore and historical replay."""

import argparse
import json

from quantaris.persistence import EventStore


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    for operation in ("backup", "restore"):
        command = sub.add_parser(operation)
        command.add_argument("source")
        command.add_argument("destination")
    replay = sub.add_parser("replay")
    replay.add_argument("source")
    replay.add_argument("exchange")
    replay.add_argument("symbol")
    replay.add_argument("--at-ms", type=int)
    args = parser.parse_args()
    if args.operation == "restore":
        EventStore.restore(args.source, args.destination)
        print("Restore verified; existing destinations are never overwritten")
        return
    store = EventStore(args.source)
    try:
        if args.operation == "backup":
            store.backup(args.destination)
            print("Backup integrity verified; existing destinations are never overwritten")
        else:
            print(json.dumps(store.reconstruct(args.exchange, args.symbol, args.at_ms), indent=2))
    finally:
        store.close()


if __name__ == "__main__":
    main()
