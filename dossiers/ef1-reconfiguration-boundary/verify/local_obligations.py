"""Exact integer checks for local EF1 and welfare-potential obligations."""

import z3


def verify_local_obligations(check):
    def prove(name, hypotheses, conclusion):
        solver = z3.Solver()
        solver.set(timeout=10000)
        solver.add(*hypotheses, z3.Not(conclusion))
        result = solver.check()
        details = f", model {solver.model()}" if result == z3.sat else ""
        check(result == z3.unsat, f"{name}: {result}{details}")

    size, own, cross, incoming, outgoing = z3.Ints("size own cross incoming outgoing")

    def observer(name, swap, restrictions):
        removed = int(swap)
        prove(name, [
            size >= removed, own >= 0, cross >= outgoing,
            cross - outgoing <= size - removed, cross <= own + 1,
            incoming >= 0, incoming <= 1, outgoing >= 0, outgoing <= removed,
            *restrictions,
        ], cross - outgoing + incoming <= own + 1)

    observer("transfer into an empty bundle", False, [size == 0])
    observer("transfer into a singleton", False, [size == 1, z3.Or(own >= 1, incoming == 0)])
    observer("transfer into a full-size minimum approver's bundle", False,
             [z3.Or(incoming == 0, own >= size)])
    observer("transfer with no approving third party", False, [incoming == 0])
    observer("swap into a singleton", True, [size == 1])
    observer("swap into a double with no zero-self approver", True,
             [size == 2, z3.Or(own >= 1, incoming == 0)])
    observer("swap into a double with the single possible blocker managed", True, [
        size == 2, z3.Implies(z3.And(own == 0, cross == 1, incoming == 1), outgoing == 1),
    ])
    observer("swap replacing a good with a universally unapproved good", True, [incoming == 0])
    observer("split a triple into the singleton containing a misplaced good", False, [
        size == 1, z3.Implies(own == 0, cross == 0),
    ])
    first, second = z3.Ints("first second")
    prove("a zero-self observer likes at most one of the double's goods",
          [first >= 0, first <= 1, second >= 0, second <= 1, first + second <= 1],
          z3.Or(1 + second <= 1, 1 + first <= 1))
    prove("participant losing only a disliked good",
          [own >= 0, cross <= own + 1, incoming >= 0, incoming <= 1],
          z3.And(cross <= own + incoming + 1, cross - incoming <= own + incoming + 1))
    print("Sparse cleanup: 11 exact EF1 obligations proved for the case analysis.")

    m, initial, final, strict, fills, splits = z3.Ints("m initial final strict fills splits")
    prove("the 4m cleanup bound", [
        m >= 0, initial >= 0, final <= m, strict >= 0, strict <= m,
        fills >= 0, splits >= 0, splits <= strict, final - initial >= fills - strict,
    ], strict + fills + splits <= 4 * m)
    print("Sparse cleanup: 4m bound proved by integer step accounting.")

    donor, receiver, deficit, shift = z3.Ints("donor receiver deficit shift")
    prove("clean transfer, donor views of unchanged bundles", [donor >= 1, cross <= donor],
          cross <= donor - 1 + 1)
    prove("clean transfer, donor view of the recipient", [donor >= receiver + 1],
          receiver + 1 <= donor - 1 + 1)
    observer("clean transfer, third party", False, [z3.Or(incoming == 0, own >= size)])
    prove("one-unit change of the squared-load potential", [],
          (donor - 1)**2 + (receiver + 1)**2 - donor**2 - receiver**2 == 2 * (receiver - donor + 1))
    prove("flow endpoint correction", [z3.Or(shift == 1, shift == -1)],
          (own + shift * deficit)**2 - own**2
          == deficit * (2 * own * shift + 1) + deficit * (deficit - 1))
    prove("nonnegative flow endpoint correction", [deficit >= 0],
          z3.And(deficit * (deficit - 1) >= 0,
                 z3.Implies(deficit * (deficit - 1) == 0, deficit <= 1)))
    observer("equal-load cycle, outsiders disapproving the moved good", True, [incoming == 0])
    prove("equal-load cycle, observer at ordinary load", [cross <= size + 1, own >= size],
          cross <= own + 1)
    prove("equal-load cycle, deficit observer", [size >= 1, own == size - 1, cross <= size],
          cross <= own + 1)
    print("Clean connectivity: 9 exact EF1 and squared-load obligations proved.")
