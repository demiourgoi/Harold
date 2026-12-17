# Worked suites

Three suites, each one file, each verified end to end (Harold's `maude_run` and plain `maude`
produce the same report). They follow the layout of the upstream MUnit examples: a module file next
to a `*_test.maude` file, with the vendored library copied in by `scripts/munit_setup.py`.

The upstream repository (`ariesco/MUnit`, pinned at `5fa2fd8`) is the reference for further
material: `examples/add_even.maude` + `examples/add_even_test.maude` (the smallest complete pair),
`examples/wrla18.maude` + `examples/wrla18_test.maude` (sort discipline, searches with variables,
object-style modules), `examples/VASIJAS.maude` and `examples/geo2D/` (larger suites across several
modules). This skill paraphrases their lessons; read them upstream for the originals.

## 1. Arithmetic: a functional module imported by a system module

`counter.maude`:

```maude
fmod NUMERALS is
  pr NAT .

  vars N M : Nat .

  op even : Nat -> Bool .
  eq even(0) = true .
  eq even(s N) = not even(N) .

  op add : Nat Nat -> Nat .
  eq add(0, N) = N .
  eq add(s M, N) = s add(M, N) .

  op double : Nat -> Nat .
  eq double(N) = add(N, N) .
endfm

mod COUNTDOWN is
  pr NUMERALS .

  sort Countdown .
  op n : Nat -> Countdown [ctor] .

  var N : Nat .
  rl [down] : n(s N) => n(N) .
endm
```

`counter_test.maude` — the header names the **system** module, so both the functional operators and
the rules are in scope:

```maude
munit COUNTDOWN is
  assertEqual(3, add(1, 2))
  assertTrue(even(8))
  assertTrue(even(7))
  assertTrueMsg(even(8), "eight is even")
  assertDifferent(double(2), 5)
  assertLeqSort(3, Nat)
  assertReachableBnd(n(3), n(0), 5)
  hasSolution(n(3), n(0), *, unbounded, true = true)
endu
```

Report (one intentional failure):

```text
8 test cases were executed.

1 failures.

assertEqual(3, add(1, 2)) passed.

assertTrue(even(8)) passed.

assertTrue(even(7)) failed.
Term reduced to false
...
```

Points this suite demonstrates:

- `assertTrue(even(7))` fails without stopping anything: the suite runs to the end and every
  outcome is reported.
- The failure carries the reason (`Term reduced to false`), so no separate debugging run is needed.
- `assertTrueMsg` adds `---> eight is even` after its outcome line.
- A mixed functional/search suite works because the header names the module that has the rules.

## 2. Search: reading a state space

`token-ring.maude`:

```maude
mod TOKEN-RING is
  pr NAT .

  sort Ring .
  op ring : Nat Nat -> Ring [ctor] .

  vars A B : Nat .
  rl [move] : ring(s A, B) => ring(A, s B) .
endm
```

`token-ring_test.maude`:

```maude
munit TOKEN-RING is
  assertReachableBnd(ring(3, 0), ring(2, 1), 1)
  assertReachable(ring(3, 0), ring(2, 1))
  hasSolution(ring(3, 0), ring(N:Nat, s N:Nat), *, 3, true = true)
  hasSolution(ring(3, 0), ring(N:Nat, N:Nat), *, 3, true = true)
  noSolution(ring(3, 0), ring(0, 0), *, 2, true = true)
endu
```

Results:

| Assertion | Outcome | Why |
| --- | --- | --- |
| `assertReachableBnd(ring(3, 0), ring(2, 1), 1)` | passed | one `move` step |
| `assertReachable(ring(3, 0), ring(2, 1))` | passed | same, unbounded search |
| `hasSolution(ring(3, 0), ring(N:Nat, s N:Nat), *, 3, true = true)` | passed | e.g. `ring(2, 1)` with `N = 2` |
| `hasSolution(ring(3, 0), ring(N:Nat, N:Nat), *, 3, true = true)` | **failed** | the sum stays `3`, so no `ring(k, k)` is ever reached |
| `noSolution(ring(3, 0), ring(0, 0), *, 2, true = true)` | passed | within two steps only `ring(1, 2)` is reachable |

Points:

- Patterns may bind variables (`N:Nat`); the *same* variable in two positions expresses an equality
  constraint, which is how you state a property rather than a single state.
- `*` means zero or more steps, `+` one or more, `!` final states; `bound` is a number of steps
  or `unbounded`.
- Prefer a bound when the state space is not obviously finite: an unbounded search that diverges
  turns into the tool's timeout instead of a verdict.
- MUnit's own message may omit the bound it searched with (`noSolution(..., *, true = true)` above);
  that is only the rendering, the bound was applied.

## 3. Sort discipline: exact sort, subsort, and the kind level

`stock.maude`:

```maude
fmod STOCK is
  pr NAT .

  sort Item .
  sorts Item? Fresh .
  subsort Item < Item? .
  subsort Fresh < Item .
  op apple : -> Item .
  op pear : -> Item .
  op box : -> Item? [ctor] .

  --- Intentionally partial: tally(true) stays at the kind level.
  op tally : Bool -> [Nat] .
  eq tally(false) = 0 .
endfm
```

`stock_test.maude`:

```maude
munit STOCK is
  assertSort(apple, Item)
  assertLeqSort(apple, Item?)
  assertSort(box, Item?)
  assertSort(box, Item)
  assertNoSort(tally(true))
endu
```

Points:

- `assertSort` demands the **exact** sort: `box` has sort `Item?`, so `assertSort(box, Item)`
  fails (`Its sort is Item?.`), while `assertLeqSort(apple, Item?)` passes through the subsort
  relation.
- `assertNoSort` is the kind-level check: a partial operator (`[Nat]` result) applied outside its
  domain produces a term of a kind, not a sort — a missing case in disguise.
- A term that is ill-sorted outright (`1 + true`) does not reach this check: it is a parse error
  inside the assertion (`No parse for 1 + true`), reported as a failing test case.

## Test-first workflow

1. Write the module, however small.
2. Write `<module>_test.maude` with one assertion per property you expect.
3. `python3 <skill>/scripts/munit_setup.py --project . --test <module>_test.maude`
4. Run the printed `maude_run` call; read the report; fix the module or the expectation.
5. Commit `munit/`, `run-<slug>.maude` and `ci-run-<slug>.maude`; add the CI step
   (`maude ci-run-<slug>.maude`).

Keep suites small and focused: one file per module (or per behavioural area), one assertion per
property, and a message on the assertions whose intent is not obvious from the terms.
