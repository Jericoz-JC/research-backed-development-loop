"""Independent small-domain checks and witnesses for each fault. Standard library only."""
from itertools import combinations, product
from score import ORACLES, TASKS


def spread_examples():
    for n in range(6):
        for xs in product((0, 1, 32768, 65535), repeat=n):
            yield [[x, 1] for x in xs], sum(abs(a - b) for a, b in combinations(xs, 2))
    yield [[65535, 2048], [0, 2048]], 65535 * 2048 ** 2


def windows_examples():
    edges = (-2, 0, 1, 2, 3, 5, 9, 10, 12, 13)
    options = [[a, b] for a in edges for b in edges if a <= b]
    for size in (0, 1, 2):
        for items in product(options, repeat=size):
            occupied = {i for a, b in items for i in range(a, b)}
            yield list(items), next((t for t in range(10) if occupied.isdisjoint(range(t, t + 3))), -1)


def revisions_examples():
    for stamps in product(range(3), repeat=6):
        data = [[e, p, i] for i, e, p in zip([3, 1, 2], stamps[::2], stamps[1::2])]
        for t in range(3):
            answer = -1
            for row in sorted(data, key=lambda r: -r[2]):
                e, p, i = row
                if e <= t and p <= t and (answer == -1 or (e, p) >= best):
                    answer, best = i, (e, p)
            yield {"cutoff": t, "rows": data}, answer


def ranking_examples():
    for scores in product((-1, 0, 1), repeat=5):
        for sources in ([1, 2, 1, 3, 4], [4, 2, 5, 1, 3]):
            data = [list(r) for r in zip([5, 2, 3, 1, 4], sources, scores)]
            for drop in ([], [1], [8, 2]):
                selected = []
                blocked = set(drop)
                while len(selected) < 3:
                    candidates = [(v, -i, s) for i, s, v in data if s not in blocked]
                    if not candidates:
                        break
                    _, neg, source = max(candidates)
                    selected.append(-neg)
                    blocked.add(source)
                yield {"hits": data, "drop": drop}, selected


def check():
    streams = {"spread": spread_examples, "windows": windows_examples,
               "revisions": revisions_examples, "ranking": ranking_examples}
    if streams.keys() != TASKS.keys() or streams.keys() != ORACLES.keys():
        raise AssertionError("Task list differs")
    for name, stream in streams.items():
        witnessed = set()
        for n, (example, want) in enumerate(stream(), 1):
            answer, faults = ORACLES[name](example)
            if answer != want or len(faults) != 8:
                raise AssertionError((name, example, answer, want))
            witnessed.update(k for k, value in faults.items() if value != want)
        if witnessed != faults.keys():
            raise AssertionError((name, "unwitnessed", faults.keys() - witnessed))
        print(name, n, "oracle comparisons,", len(witnessed), "distinguishable faults")


if __name__ == "__main__":
    check()
