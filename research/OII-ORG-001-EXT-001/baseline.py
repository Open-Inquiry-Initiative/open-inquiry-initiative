import json
from random import Random

SEEDS = (11, 23, 47, 71, 97)
WIDTH = 16
TRIALS = (240, 120)
PERMUTATIONS = 19
MODES = ("reservoir", "no_recurrence", "input_summary")


def trials(seed, task, count):
    rng = Random(seed)
    labels = [i % 2 for i in range(count)]
    rng.shuffle(labels)
    for label in labels:
        signal = [[rng.randint(-8, 8) for _ in range(2)] for _ in range(10)]
        first = rng.choice((1, 2))
        second = rng.choice((4, 5))
        if task == "spatial":
            signal[second][label] += 100
        else:
            signal[first][label] += 100
            signal[second][1 - label] += 100
        signal[-1] = [0, 0]
        yield signal, label


def features(signal, mode, weights):
    if mode == "input_summary":
        return tuple(map(sum, zip(*signal)))
    state = [0] * WIDTH
    for left, right in signal:
        state = [
            max(-512, min(512, a * left + b * right + memory))
            for (a, b), memory in zip(
                weights,
                [(3 * x + y) // 5 for x, y in zip(state, state[-1:] + state[:-1])]
                if mode == "reservoir" else [0] * WIDTH,
            )
        ]
    return tuple(state)


def score(train, labels, test, truth):
    centers = [
        tuple(sum(column) // labels.count(group) for column in zip(
            *(row for row, label in zip(train, labels) if group == label)
        ))
        for group in (0, 1)
    ]
    correct = 0
    for row, label in zip(test, truth):
        distances = [sum((x - y) ** 2 for x, y in zip(row, center)) for center in centers]
        correct += int(distances[1] < distances[0]) == label
    return correct


def run():
    records = []
    for seed in SEEDS:
        rng = Random(seed)
        weights = [(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(WIDTH)]
        for task in ("spatial", "temporal"):
            train, truth = [list(trials(seed * 100 + offset, task, count))
                            for offset, count in zip((1, 2), TRIALS)]
            labels = [y for _, y in train]
            test_labels = [y for _, y in truth]
            for mode in MODES:
                x = [features(signal, mode, weights) for signal, _ in train]
                z = [features(signal, mode, weights) for signal, _ in truth]
                hits = score(x, labels, z, test_labels)
                null = []
                permutation_rng = Random(seed * 100 + 3)
                for _ in range(PERMUTATIONS):
                    shuffled = labels.copy()
                    permutation_rng.shuffle(shuffled)
                    null.append(score(x, shuffled, z, test_labels))
                records.append(dict(seed=seed, task=task, mode=mode, correct=hits,
                                    total=len(truth), shuffled_correct=null))
    return {"evidence": "simulated", "runs": records}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
