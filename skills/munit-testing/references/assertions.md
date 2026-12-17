# MUnit assertions

A test file holds exactly one unit:

```maude
munit <MODULE-NAME> is
  <assertion>
  <assertion>
  ...
endu
```

- `<MODULE-NAME>` is the module under test. It must be loaded in the same session as the runner
  wrapper, and it is the module in which **every assertion's arguments are parsed** — so an
  assertion may use any operator (or sort) that module imports, and nothing else.
- Search assertions (`assertReachable`, `assertReachableBnd`, `hasSolution`, `noSolution`) need a
  module **with rules**, so a suite that mixes functional and search cases targets the system module
  and lets it import the functional one (`pr NUMERALS .`).
- Assertions are separated by whitespace; there are no commas or semicolons between them.
- The file is read as text by the runner: nothing in it is executed by Maude on its own.

Each assertion is evaluated meta-level against the module: its arguments are parsed in the module's
grammar, reduced with the module's equations, and compared as described below. A failing assertion
**does not stop the suite**: every assertion runs, and the report lists each outcome.

Two failure shapes are common to all kinds:

- **`No parse for <text>`** — the assertion's arguments do not parse in the module under test
  (a typo, an operator defined in another module, or a missing `pr`/`inc`). The test case counts as
  a failure; the rest of the suite continues.
- **`... failed.`** plus a reason line — the assertion parsed and evaluated, and the expectation did
  not hold (for example `Term reduced to false`, or `First term reduced to 3` /
  `Second term reduced to 4`).

## Terms and sorts

- Terms are ordinary Maude terms in the module under test.
- Sorts are named by their sort name (`Nat`, `Bool`, `MySort`), **not** by a quoted identifier.
- There is no import or setup inside a test file: whatever the module imports is available.

## The twelve kinds

### `assertTrue(t)` — the normal form of `t` is `true`

```maude
assertTrue(even(8))
```

Fails with `Term reduced to <normal form>` when it reduces to anything else.

### `assertFalse(t)` — the normal form of `t` is `false`

```maude
assertFalse(even(7))
```

### `assertTrueMsg(t, "message")` — `assertTrue` with an annotation

```maude
assertTrueMsg(even(8), "eight must be even")
```

The message is printed as `---> <message>` after the outcome line, on both pass and fail, which
makes a suite read like documentation.

### `assertEqual(t, t')` — both terms have the same normal form

```maude
assertEqual(add(1, 2), 3)
```

Both sides are reduced; the kind and sort of the two normal forms do not have to agree. On failure
the report shows `First term reduced to ...` and `Second term reduced to ...`, which is the most
useful diagnostic in the toolkit.

### `assertDifferent(t, t')` — the normal forms differ

```maude
assertDifferent(add(1, 2), 4)
```

### `assertSort(t, s)` — the normal form has **exactly** sort `s`

```maude
assertSort(myTerm, MySort)
```

A sub-sort is not accepted: `assertSort(3, Nat)` may fail where `3` has a smaller sort such as
`Zero` or `NzNat` — use `assertLeqSort` when any subsort will do. On failure the report names the
normal form and its actual sort.

### `assertLeqSort(t, s)` — the normal form has a sort **less than or equal to** `s`

```maude
assertLeqSort(3, Nat)
```

The actual sort and `s` must also belong to the same kind; otherwise the failure message says the
kinds differ.

### `assertNoSort(t)` — the normal form is defined **only at the kind level**

```maude
--- in the module under test: op tally : Bool -> [Nat] . eq tally(false) = 0 .
assertNoSort(tally(true))
```

This is the kind-versus-sort check: it passes when reducing `t` produces a term whose type is a
kind, i.e. a term of a connected component that has no sort of its own — the classic Maude symptom
of a missing case, a partial operator (declared with a kind as its result sort, `[Nat]`) applied
outside its domain, or a malformed term. `t` itself must parse in the module under test; a plain
ill-sorted term such as `1 + true` is a parse error ("No parse for ..."), not a kind-level term.

### `assertReachable(t, t')` — `t'` is reachable from `t` by rewriting, unbounded

```maude
assertReachable(n(3), n(0))
```

Both sides are reduced first; then a search looks for a *reachable* instance of `t'` from `t`, with
any number of rule steps and no condition. This works only in a system module (one with rules).

> Unbounded searches can diverge. Inside `maude_run` the run then hits the call's timeout and
> surfaces as a tool-level timeout failure; prefer `assertReachableBnd` or `hasSolution(t, pat, *,
> <n>, ...)` with a bound when the state space is large.

### `assertReachableBnd(t, t', bnd)` — the same, within `bnd` rule steps

```maude
assertReachableBnd(n(3), n(0), 5)
```

The bound is a natural number written as a token (`5`, `12`), not a term.

### `hasSolution(t, pat, mode, bound, cond)` — a search solution exists

```maude
hasSolution(n(3), n(0), *, unbounded, true = true)
```

Searches from `t` for terms matching the pattern `pat` that satisfy `cond`, and passes if at least
one is found. The arguments mirror Maude's `search` command:

| Argument | Meaning |
| --- | --- |
| `t` | the starting term |
| `pat` | the pattern to match (may bind variables) |
| `mode` | `*` (zero or more steps), `+` (one or more), or `!` (final states only) |
| `bound` | `unbounded`, or a natural number of steps |
| `cond` | the condition, e.g. `true = true /\ N > 4 = true` |

### `noSolution(t, pat, mode, bound, cond)` — no such solution exists

```maude
noSolution(n(3), n(99), *, unbounded, true = true)
```

The dual of `hasSolution`: it passes when the search finds nothing, which is how you pin down the
*boundary* of a system ("this state is unreachable").

## Choosing a kind

| Goal | Assertion |
| --- | --- |
| A boolean function returns `true` / `false` | `assertTrue` / `assertFalse` |
| Two expressions denote the same value | `assertEqual` |
| Two expressions denote different values | `assertDifferent` |
| The exact sort matters (sort discipline, subsorting bugs) | `assertSort` |
| Any subsort of `s` is acceptable | `assertLeqSort` |
| A term is stuck at the kind level (parse-like errors) | `assertNoSort` |
| Reachability, any number of steps | `assertReachable` |
| Reachability within a bounded number of steps | `assertReachableBnd` || A search *has* solutions (with a bound or condition) | `hasSolution` |
| A search has *no* solutions (unreachability) | `noSolution` |

Prefer `assertEqual` over `assertTrue(t == u)`: it reports both normal forms on failure. Prefer a
bounded search (`assertReachableBnd`, or `hasSolution` with a number bound) over an unbounded one
whenever the state space is not obviously finite.
