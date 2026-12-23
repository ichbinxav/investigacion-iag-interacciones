"""Conditional finite-state certificate using local distinguishing suffixes.

No target program, producer, search engine or oracle. See COTA.md. Validation
includes *all* supplied responses, even if a smaller transcript would suffice.
"""
from bisect import bisect_left

if __package__:
    from .finite_audit import _access, _matches, _program_size, _project
else:
    from finite_audit import _access, _matches, _program_size, _project


def check(program, bound, ids, transcript):
    """True certifies agreement given a faithful transcript and the state bound.

    ids[q] is a nonempty collection of nonempty distinguishing tag words for
    state q. transcript maps tag tuples to origin tuples. Prefixes are implicit.
    False includes malformed, incomplete or inconsistent evidence.
    """
    n = _program_size(program)
    if not n or type(bound) is not int or len(program) > bound:
        return False
    if not isinstance(transcript, dict) or not isinstance(ids, (list, tuple)):
        return False
    m = len(program)
    if len(ids) != m:
        return False
    reps, back = _access(program)
    if len(reps) != m:
        return False

    def valid(word):
        return len(word) <= 1_000_000 and all(
            type(a) is int and 0 <= a < n for a in word)

    experiments = []
    for row in ids:
        if not isinstance(row, (list, tuple)) or not row:
            return False
        if not all(isinstance(t, (list, tuple)) and t and valid(t) for t in row):
            return False
        experiments.append({tuple(t) for t in row})

    for word, answer in transcript.items():
        if not isinstance(word, tuple) or not valid(word):
            return False
        if not isinstance(answer, (list, tuple)):
            return False
        if not (_matches(program, word, answer) if word else not answer):
            return False
    keys = sorted(transcript)

    def witness(word):
        # Keys extending a prefix occupy one lexicographic interval. The
        # first possible key suffices because every full answer was checked.
        i = bisect_left(keys, word)
        if i < len(keys) and keys[i][:len(word)] == word:
            return keys[i]
        return None

    def tags(path):
        return tuple(a for a, _ in path)

    children = [[{ord(c)-65 for c in rule if c != 'x'} for rule in row]
                for row in program]

    # Project identifiers at the first access to each candidate state.
    # Measured words may be longer than the actual tests.
    signatures = []
    for q in range(m):
        path = reps[q]
        prefix = tags(path)
        sig = {}
        for t in experiments[q]:
            w = prefix + t
            key = witness(w)
            if key is None:
                return False
            raw = transcript[key]
            if key != w:
                raw = tuple(i for i in raw if i < len(w))
            sig[t] = _project(raw, path)
            if not sig[t]:
                return False
        for other in signatures:
            if not any(sig[t] != other[t] for t in sig.keys() & other.keys()):
                return False
        signatures.append(sig)
        for a, dests in enumerate(children[q]):
            if not dests and witness(prefix + (a, 0)) is None:
                return False

    # Tree edges already lead to representatives. Other edges start a
    # possibly longer walk. Equal tag prefixes and identical terminal states
    # share tests even if they were reached through different output gaps.
    index = {path: q for q, path in reps.items()}
    front = {(tags(path), index[dest]) for path, dest in back}
    remaining = bound - m
    while front:
        following = set()
        for prefix, q in front:
            for t in experiments[q]:
                if witness(prefix + t) is None:
                    return False
            if remaining:
                for a, dests in enumerate(children[q]):
                    if not dests and witness(prefix + (a, 0)) is None:
                        return False
                    for child in dests:
                        following.add((prefix + (a,), child))
        front = following
        remaining -= 1
    return True


if __name__ == '__main__':
    # xA copies every position. The one long answer covers all prefixes.
    identity = [['xA']]
    one = [[(0,)]]
    short = {(0, 0): (0, 1)}
    assert check(identity, 1, one, short)
    assert not check(identity, 2, one, short)
    assert check(identity, 2, one, {(0, 0, 0): (0, 1, 2)})
    assert not check(identity, 1, one, {(0, 0): (1, 0)})
    assert not check(identity, 1, one, {(0, 0): (0, 1), (0,): (0, 0)})
    assert not check([['x']], 1, one, {(0,): (0,)})
    assert check([['x']], 1, one, {(0, 0): (0,)})
    assert not check([['xB'], ['xB']], 2, one*2, short)
    assert not check([['x'], ['xx']], 2, one*2, short)
    # Two equal calls in distinct gaps, the second is a non-tree edge.
    branch = [['xBxB'], ['xx']]
    trace = {(0, 0, 0): (0, 1, 1, 0, 1, 1)}
    two = [[(0, 0)], [[0, 0]]]
    assert check(branch, 2, two, trace)
    assert not check(branch, 2, one*2, trace)  # both emit xx on length 1
    assert not check(branch, 2, one+two[1:], trace)  # no common identifier
    assert not check(branch, 2, two, {(0, 0, 0): (0, 1, 1, 0, 1)})
    assert not check(branch, 1, two, trace)
    assert not check([['AAx']], 1, one, short)
    assert not check(identity, 1, [[]], short)
    print('compact_check: 16 checks passed')
