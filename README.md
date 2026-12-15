# Multitape Turing Machine

This is a small object-oriented Python program for the CMSC 141 **Multitape TM**
final-project task. The included machine has two tapes:

- **Tape 1** contains the binary input.
- **Tape 2** starts blank and receives a copy of the input.
- The machine uses `q_copy` as the start state and `q_accept` as the accepting
  state.

## Requirements

- Python 3.10 or newer
- No third-party packages

## How to run the program

Open a terminal in this project folder and enter:

```text
python multitape_tm.py
```

The program asks for a binary input. A zero or more characters are allowed:

```text
Enter a binary input (for example, 1011): 1011

Input: 1011
Tape 1: 1011
Tape 2: 1011
Steps: 5
Final state: q_accept
Result: Accepted
```

Press Enter without typing anything to test the empty string:

```text
Enter a binary input (for example, 1011):

Input: (empty string)
Tape 1: 
Tape 2: 
Steps: 1
Final state: q_accept
Result: Accepted
```

Any character other than `0` or `1` is outside the input alphabet. The program
prints `Rejected: input alphabet is only 0 and 1.` instead of running the
machine.

## How to understand the machine

### The classes

**`State`** represents one state. It stores a transition table in `next`. The
`set_next()` method adds a rule, and `delta()` finds a rule using the symbols
currently under all tape heads.

One transition contains:

1. **Read symbols** — symbols under each tape head.
2. **Write symbols** — symbols written to each tape.
3. **Moves** — `L` moves left, `R` moves right, and `S` stays in place.
4. **Next state** — the state entered after the transition.

**`MultiTapeTM`** represents the complete machine. `run(text)` places the input
on Tape 1, puts both heads at position 0, and repeatedly applies transitions
until the machine reaches `q_accept`, reaches `q_reject`, lacks a transition,
or reaches the step limit.

Blank tape cells are represented by `_`. The machine does not need to store an
entire blank tape: when a tape position has no value, `run()` reads `_`.

### The encoded copy-machine rules

`create_copy_machine()` creates the example machine. Both tape heads begin at
position 0.

| State | Read `(Tape 1, Tape 2)` | Write `(Tape 1, Tape 2)` | Move `(Tape 1, Tape 2)` | Next state |
|---|---|---|---|---|
| `q_copy` | `(0, _)` | `(0, 0)` | `(R, R)` | `q_copy` |
| `q_copy` | `(1, _)` | `(1, 1)` | `(R, R)` | `q_copy` |
| `q_copy` | `(_, _)` | `(_, _)` | `(S, S)` | `q_accept` |

For input `1011`:

1. The machine reads `1` and `_`, writes `1` on both tapes, and moves both heads
   right.
2. It reads `0` and `_`, writes `0` on both tapes, and moves both heads right.
3. It repeats for the remaining `1` symbols.
4. At the end of Tape 1 it reads `_` under both heads and enters `q_accept`.
5. Tape 2 contains `1011`.

For the empty string, the heads initially read `_` on both tapes. The first rule
already entered is enough to move directly to `q_accept`.

## What happens during execution

The `run(text)` method returns:

```text
(accepted, tapes, steps, final_state)
```

- `accepted` is `True` when the final state is `q_accept`.
- `tapes` is a list of dictionary-based tape contents.
- `steps` is the number of transitions applied.
- `final_state` is the state reached at the end.

## Run the tests

```text
python -m unittest test_multitape_tm
```

The tests cover state validation, duplicate transitions, copying a binary
string, accepting the empty string, missing transitions, unknown state names,
and tape formatting.

## Pair responsibilities

- **Member 1:** `State` and `MultiTapeTM` — state names and transition storage,
  tape dictionaries, tape heads, machine validation, and execution.
- **Member 2:** `create_copy_machine()`, `tape_text()`, and
  `demonstrate_member2()` — encode the `q_copy`/`q_accept` example, validate
  the input, and present the result for defense.

After the pair is finalized, replace `Member 1` and `Member 2` in the source
TODO comments with the two names.
