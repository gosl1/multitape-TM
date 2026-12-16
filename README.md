# Multitape Turing Machine

CMSC 141 Final Project, **task XII (Multitape TM)**, written in Python.

The program is not tied to one machine. At the defense you describe **your**
machine (its tapes, state names and rules) and the program runs it on any input
you type. A copy machine is included only as a ready-made example.

## Requirements

- Python 3.10 or newer
- No third-party packages

## How to run

```text
python multitape_tm.py
```

The program first asks which machine to use:

```text
1 - Use the example copy machine
2 - Type in my own machine
3 - Load my machine from a text file
Choose 1, 2 or 3:
```

Then it keeps asking for input strings. Press Enter alone to test the empty
string, and type `quit` to stop.

Example with the copy machine (option 1):

```text
Enter an input string: 1011
Input: 1011
Tape 1: 1011
Tape 2: 1011
Steps: 5
Final state: q_accept
Result: Accepted

Enter an input string:
Input: (empty string)
Tape 1: (blank)
Tape 2: (blank)
Steps: 1
Final state: q_accept
Result: Accepted

Enter an input string: 10a1
Rejected: the input symbols are only 0, 1.
```

## Setting up your own machine at the defense

Choose option 2 and answer the questions. State names are whatever you type.

| The program asks | What to type |
|---|---|
| How many tapes? | for example `2` |
| Input symbols | for example `0 1`, or press Enter for `0 1` |
| Extra tape symbols | helper marks such as `X Y`, or press Enter for none |
| State names | for example `q0 q1 q2`. **The first one is the start state.** |
| Final state names | for example `q2` |
| Rules | one per line, then an empty line to finish |

A rule has five parts separated by `|`:

```text
state | read | write | moves | next state
```

- `read`, `write` and `moves` have **one entry per tape, separated by commas**,
  in tape order. Tape 1 comes first.
- The blank symbol is `_`.
- A move is `L` (left), `R` (right) or `S` (stay).

For example, `q_copy | 0,_ | 0,0 | R,R | q_copy` means: in state `q_copy`, if
Tape 1 shows `0` and Tape 2 shows a blank, write `0` on Tape 1 and `0` on
Tape 2, move both heads right, and stay in `q_copy`.

If something is wrong (an unknown state, a symbol that is not allowed, the wrong
number of entries), the program prints what is wrong and goes back to the menu.

### Option 3: load the machine from a file

Typing rules live can be slow, so you can write them in a text file beforehand.
The file uses the same lines the questions build:

```text
# a comment
tapes: 2
alphabet: 0 1
extra symbols: X
states: q0 q1 q2
finals: q2
q0 | 0,_ | 0,0 | R,R | q0
q0 | _,_ | _,_ | S,S | q2
```

`alphabet:` and `extra symbols:` are optional. Empty lines and lines starting
with `#` are ignored. `EXAMPLE_MACHINE` near the bottom of `multitape_tm.py` is
the copy machine written this way.

## Run the tests

```text
python -m unittest test_multitape_tm
```

The tests include machines other than the copy example (a reverse-copy machine,
one and three tapes, a custom alphabet, and extra tape symbols).

## How the code follows the instructions

The instructions say: *follow the classes listed, and do the main purpose of the
task outside the classes.* Task XII says `MultiTapeTM` is the same as `DTM` (IX)
and `State` is the same as IX, with a multitape transition function and `next`
variable.

| The instructions say | Where it is in the code |
|---|---|
| `sigma`: list of input symbols (default 0 and 1) | `MultiTapeTM.sigma` |
| `q`: list of `State` objects | `MultiTapeTM.q` (the first state is the start state) |
| `f`: list of final-state names | `MultiTapeTM.f` |
| Constructor takes `[State]`, `[String]`, `[char]`, with `deepcopy` | `MultiTapeTM(states, finals, symbols, tapeCount, extraSymbols)` |
| Optional check that the transitions are correct, printing an error if not | `checkTransitions()` |
| `Boolean deltaHat(String)` | `MultiTapeTM.deltaHat(text)` |
| `tape` variable, input on it | `MultiTapeTM.tape` (one list per tape) |
| Blank symbols instead of end markers, about two on each end | `loadInput()` and `keepPadding()` |
| `tapeHead` variable | `MultiTapeTM.tapeHead` (one head position per tape) |
| `State(String)` with `name` | `State.__init__` |
| `next` variable, a dictionary | `State.next` (key: symbols under all heads, value: next state, symbols to write, moves) |
| `[State] delta(symbol)` returns a list | `State.delta(symbols)` returns a list with the matching rule, or an empty list |
| `setNext(...)` | `State.setNext(read, write, moves, nextState)` |
| Do the main purpose outside the classes | `buildMachine()`, `chooseMachine()`, `runMachine()` and `main()` |

Because this is a Turing machine, a rule holds more than a next state. It also
holds what to write on each tape and how to move each head (`L`, `R` or `S`).
That is the "multitape transition function and next variable" the task asks for.

## How the machine works (layman's terms)

A State is one page of the machine's rulebook. Each tape is a paper strip with
its own pen. The machine reads the symbol under every pen, finds the matching
line on its current page, writes on every strip, slides every pen, and flips to
the next page. If it lands on a final state it accepts. If no line matches what
the pens see, it is stuck and rejects. A step limit (`maxSteps`) stops a machine
that loops forever.

The example copy machine has two states and three rules:

| State | Read `(Tape 1, Tape 2)` | Write `(Tape 1, Tape 2)` | Move `(Tape 1, Tape 2)` | Next state |
|---|---|---|---|---|
| `q_copy` | `(0, _)` | `(0, 0)` | `(R, R)` | `q_copy` |
| `q_copy` | `(1, _)` | `(1, 1)` | `(R, R)` | `q_copy` |
| `q_copy` | `(_, _)` | `(_, _)` | `(S, S)` | `q_accept` |

For input `1011`:

1. The machine reads `1` and `_`, writes `1` on both tapes, and moves both heads right.
2. It does the same for `0`, `1` and `1`. That is 4 steps.
3. Both heads now see a blank. The third rule moves it to `q_accept`. That is step 5.
4. Tape 2 holds `1011`, so the copy is correct and the string is accepted.

For the empty string, both heads see a blank straight away, so the third rule
accepts after one step.

## Pair responsibilities (for the defense)

Replace `Member 1` and `Member 2` with the two names.

- **Member 1: the parts.** `State` (name, `next`, `setNext`, `delta`), the
  `MultiTapeTM` constructor with `deepcopy` and `checkTransitions()`, the tapes
  (`loadInput`, `keepPadding`, `moveHead`), and `buildMachine()`, which turns the
  written rules into a machine.
- **Member 2: running it and the answer.** `deltaHat`, the example machine, and
  the program itself (`chooseMachine`, `runMachine`, `main`).

Each section of `multitape_tm.py` starts with a comment block in plain language
and a short "Be ready to answer" list of likely questions.
