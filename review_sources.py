import argparse
from pathlib import Path

from navigator.retrieval import load_sources, snapshot_hash


def compare(trusted, candidate):
    def fingerprints(sources):
        return {
            source['id']: snapshot_hash({key: value for key, value in source.items() if key != 'checked'})
            for source in sources
        }

    before = fingerprints(trusted)
    after = fingerprints(candidate)
    changes = []
    for source_id in sorted(before.keys() | after.keys()):
        if before.get(source_id) == after.get(source_id):
            continue
        status = 'added' if source_id not in before else 'removed' if source_id not in after else 'changed'
        changes.append((source_id, status, before.get(source_id), after.get(source_id)))
    return changes


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Compare a manually prepared source snapshot with the trusted corpus.')
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    changes = compare(load_sources(), load_sources(args.candidate))
    for source_id, status, before, after in changes:
        print(f'REVIEW [{status}]: {source_id}\n  previous: {before or "-"}\n  candidate: {after or "-"}')
    if changes:
        raise SystemExit(1)
    print('No content or metadata changes other than checked dates.')
