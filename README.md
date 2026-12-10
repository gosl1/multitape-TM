# Multitape Turing Machine

A small Python program for the CMSC 141 Multitape TM task. It copies a binary
string from Tape 1 to Tape 2, then accepts.

## Run

```text
python multitape_tm.py
```

Expected output:

```text
Input: 1011
Tape 2: 1011
Steps: 5
Result: Accepted
```

## How it works

- `State` stores the rules for one state.
- `MultiTapeTM` follows those rules and moves each tape head.
- A rule says what symbols to read, what to write, how to move (`L`, `R`, or
  `S`), and which state comes next.
- The example copies one symbol per step. When Tape 1 reaches a blank, it
  enters `q_accept`.

## Pair responsibilities

- **Member 1:** `State` and `MultiTapeTM` — states, rules, tape heads, and
  machine execution.
- **Member 2:** The example machine and defense — explain the copy task and
  choose or encode the answer for the assigned problem.

Replace the member labels in the TODO comments with the pair members' names.
