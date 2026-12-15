# Multitape Turing Machine

A small Python program for the CMSC 141 Multitape TM task. It copies a binary
string from Tape 1 to Tape 2, then accepts.

## Run

```text
python multitape_tm.py
```

The program asks for a binary input. Example run:

```text
Enter a binary input (for example, 1011): 1011

Input: 1011
Tape 1: 1011
Tape 2: 1011
Steps: 5
Final state: q_accept
Result: Accepted
```

## How it works

- `State` stores the rules for one state.
- `MultiTapeTM` follows those rules and moves each tape head.
- A rule says what symbols to read, what to write, how to move (`L`, `R`, or
  `S`), and which state comes next.
- The example copies one symbol per step. When Tape 1 reaches a blank, it
  enters `q_accept`.

## Tests and pair responsibilities

Run the engine tests with:

```text
python -m unittest test_multitape_tm
```

- **Member 1:** `State` and `MultiTapeTM` — states, rules, tape heads, and
  machine execution.
- **Member 2:** `create_copy_machine`, `tape_text`, and `demonstrate_member2` —
  encode the copy task, validate the entered answer, and present the result for
  defense.

Replace the member labels in the TODO comments with the pair members' names.
