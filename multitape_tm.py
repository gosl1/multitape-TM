"""Multitape Turing Machine - CMSC 141 Final Project, task XII.

This follows the class layout in the project instructions:
  - class State        (name, next, delta, setNext)
  - class MultiTapeTM  (sigma, q, f, tape, tapeHead, deltaHat)
The main purpose of the task (setting up the machine, then accepting or
rejecting the string) is done OUTSIDE the classes.

The program is NOT tied to one machine. At the defense you describe YOUR
machine (state names, tapes, rules) and the program runs it. The copy machine
is only a ready-made example.

Who explains what in the defense:
  MEMBER 1 - THE PARTS: State, the MultiTapeTM constructor and its checks, the
             tapes, and buildMachine (turning the written rules into a machine).
  MEMBER 2 - RUNNING AND THE ANSWER: deltaHat (runs the machine), the example
             machine, and the program (menu, running inputs, printing results).

After the pair is finalized, replace "MEMBER 1" and "MEMBER 2" below with the
two names.
"""

from copy import deepcopy

# The blank symbol. A cell nobody has written on holds this.
BLANK = "_"


# =============================================================================
# MEMBER 1 - THE PARTS
#
# In layman's terms: a Turing machine is a little worker with a rulebook and
# some paper strips. A State is ONE PAGE of the rulebook. The tapes are the
# paper strips, and each strip has its own pen (a "head") that reads, writes,
# and slides left or right.
#
# Be ready to answer:
#   - Why is "next" a dictionary?   (look up a rule instantly by what is read)
#   - Why deepcopy?                 (the machine keeps its own private copy)
#   - Why does the tape grow?       (a Turing tape is endless; we add blanks
#                                    whenever the head gets near an edge)
#   - Why extra tape symbols?       (a machine may need helper marks such as X;
#                                    they are allowed on the tape, but they are
#                                    not part of the input alphabet)
# =============================================================================
class State:
    """One state: its name, and the rules that say what to do when leaving it."""

    def __init__(self, name):
        # The exact name of the state, for example "q_copy".
        self.name = name
        # "next" is this state's row of the transition table (a dictionary).
        #   key   = the symbols under ALL the heads, one per tape, e.g. ("1", "_")
        #   value = (the next State, the symbols to write, the head moves)
        self.next = {}

    def setNext(self, read, write, moves, nextState):
        """Add one rule: if the heads read `read`, write `write`, move `moves`,
        then go to `nextState`. A move is "L" (left), "R" (right) or "S" (stay)."""
        key = tuple(read)
        if key in self.next:
            # The machine is deterministic: one situation gets only one rule.
            raise ValueError(f"Duplicate rule for {key} in state {self.name}")
        self.next[key] = (nextState, tuple(write), tuple(moves))

    def delta(self, symbols):
        """Look up the rule for the symbols under the heads.

        Returns a list [(next State, write, moves)]. The list is empty when there
        is no rule. (The instructions ask for a list so that NFA-style machines
        can reuse this class; ours is deterministic, so it has at most one rule.)
        """
        rule = self.next.get(tuple(symbols))
        return [rule] if rule is not None else []


class MultiTapeTM:
    """A deterministic Turing machine with several tapes, one head on each."""

    def __init__(self, states, finals, symbols=None, tapeCount=2, extraSymbols=None):
        # The three parameters from the instructions: the list of states, the list
        # of final-state NAMES, and the list of input symbols (default 0 and 1).
        # deepcopy gives the machine its OWN copy, so changing the lists that were
        # passed in cannot secretly change the machine.
        self.sigma = deepcopy(symbols) if symbols is not None else ["0", "1"]
        self.q = deepcopy(states)    # list of State; the FIRST one is the start state
        self.f = deepcopy(finals)    # names of the accepting states
        self.tapeCount = tapeCount   # how many tapes
        # Everything allowed on a tape: input symbols, helper marks, and the blank.
        self.gamma = self.sigma + (deepcopy(extraSymbols) if extraSymbols else []) + [BLANK]
        self.maxSteps = 100000       # safety stop so a looping machine cannot run forever

        # These are filled in every time deltaHat runs:
        self.tape = []       # one list of cells per tape
        self.tapeHead = []   # the head position (cell number) on each tape
        self.current = None  # the state the machine is in right now
        self.steps = 0       # how many transitions have been used

        self.valid = True
        self.checkTransitions()

    def error(self, message):
        """Print an error message and mark the machine as not runnable."""
        print("Error:", message)
        self.valid = False

    def checkTransitions(self):
        """The optional check from the instructions: print an error for any bad rule."""
        names = [state.name for state in self.q]
        if not names:
            self.error("the machine needs at least one state")
        if len(set(names)) != len(names):
            self.error("state names must be unique")
        if self.tapeCount < 1:
            self.error("the machine needs at least one tape")
        if BLANK in self.sigma:
            self.error(f"the blank symbol {BLANK} cannot be an input symbol")
        for name in self.f:
            if name not in names:
                self.error(f"final state {name} is not in the list of states")

        for state in self.q:
            for read, (nextState, write, moves) in state.next.items():
                # One read, one write and one move for EACH tape.
                if len(read) != self.tapeCount or len(write) != self.tapeCount \
                        or len(moves) != self.tapeCount:
                    self.error(f"{state.name} has a rule that does not fit {self.tapeCount} tapes")
                # Only tape symbols (input symbols, extra marks, blank) may be used.
                if any(symbol not in self.gamma for symbol in read + write):
                    self.error(f"{state.name} uses a symbol that is not allowed: {read} -> {write}")
                if any(move not in ("L", "R", "S") for move in moves):
                    self.error(f"{state.name} has a move that is not L, R or S: {moves}")
                if nextState not in self.q:
                    self.error(f"{state.name} goes to a state that is not in the list")

    def loadInput(self, text):
        """Put the input on Tape 1 and start every head on the first cell of its tape."""
        # Two blank cells on each end of the input, as the instructions suggest.
        self.tape = [[BLANK] * 2 + list(text) + [BLANK] * 2]
        # Every other tape starts completely blank.
        self.tape += [[BLANK] * 2 for _ in range(self.tapeCount - 1)]
        # Cell 2 is the first cell after the two left blanks (the first input symbol).
        self.tapeHead = [2] * self.tapeCount
        for i in range(self.tapeCount):
            self.keepPadding(i)

    def keepPadding(self, i):
        """Make sure head i always has at least two cells on each side of it.

        When the head gets close to an edge, blanks are added, so the tape never
        runs out and looks endless (like the infinite tape of a Turing machine)."""
        while self.tapeHead[i] < 2:
            self.tape[i].insert(0, BLANK)   # add a blank on the left...
            self.tapeHead[i] += 1           # ...and shift the head so it stays on its cell
        while self.tapeHead[i] > len(self.tape[i]) - 3:
            self.tape[i].append(BLANK)      # add a blank on the right

    def moveHead(self, i, move):
        """Slide head i one cell: "L" left, "R" right, "S" stay."""
        if move == "L":
            self.tapeHead[i] -= 1
        elif move == "R":
            self.tapeHead[i] += 1
        self.keepPadding(i)

    # =========================================================================
    # MEMBER 2 - RUNNING THE MACHINE
    #
    # In layman's terms: the worker looks at what is under every pen, finds the
    # matching line on the current rulebook page, writes on every strip, slides
    # every pen, and flips to the next page. It keeps going until it lands on
    # an accepting page (accept) or finds no matching line (reject).
    #
    # Be ready to answer:
    #   - Walk through an input.            (see the example machine below)
    #   - What happens with no input?       (all heads see blanks; whatever rule
    #                                        covers "all blanks" is used)
    #   - What if no rule matches?          (the machine is stuck: reject)
    #   - What is the step limit for?       (stops a machine that loops forever)
    # =========================================================================
    def deltaHat(self, text):
        """Run the machine on `text`. Returns True if accepted, False otherwise."""
        # A machine with printed errors refuses to run.
        if not self.valid:
            return False
        # Reject at once if the input uses a symbol outside the alphabet.
        if any(symbol not in self.sigma for symbol in text):
            return False

        # Start fresh: input on Tape 1, heads at the start, first state, zero steps.
        self.loadInput(text)
        self.current = self.q[0]
        self.steps = 0

        # One trip around this loop is one transition. Stop as soon as the machine
        # is in a final (accepting) state.
        while self.current.name not in self.f:
            if self.steps >= self.maxSteps:
                return False

            # 1. Read the symbol under each head.
            symbols = [self.tape[i][self.tapeHead[i]] for i in range(self.tapeCount)]

            # 2. Find the matching rule on this state's page. None = stuck = reject.
            rules = self.current.delta(symbols)
            if not rules:
                return False

            # 3. Do the rule on every tape: write first, then slide that tape's head.
            nextState, write, moves = rules[0]
            for i in range(self.tapeCount):
                self.tape[i][self.tapeHead[i]] = write[i]
                self.moveHead(i, moves[i])

            # 4. Flip to the next page of the rulebook.
            self.current = nextState
            self.steps += 1

        return True


# =============================================================================
# MEMBER 1 - SETTING THE MACHINE UP FROM A WRITTEN DESCRIPTION (outside the classes)
#
# In layman's terms: the rulebook is written as plain text, one line per rule.
# buildMachine reads that text and creates the State pages and the machine
# from it. So to run a DIFFERENT machine you change the text, not the engine.
#
# The text looks like this (the first state in "states:" is the start state):
#
#   tapes: 2
#   alphabet: 0 1                (optional, default 0 1)
#   extra symbols: X Y           (optional helper marks)
#   states: q_start q_done
#   finals: q_done
#   state | read | write | moves | next state       <- one line per rule
#   q_start | 0,_ | 0,0 | R,R | q_start
#
# Be ready to answer:
#   - What do the commas mean?   (one symbol per tape, in tape order)
#   - Where is the start state?  (the first one listed in "states:")
#   - What if I make a typo?     (the program prints what is wrong and does not run)
# =============================================================================
def buildMachine(lines):
    """Turn a written description (a list of text lines) into a MultiTapeTM."""
    settings = {}    # the "name: values" lines
    ruleLines = []   # the lines that contain "|"
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue                              # skip empty lines and comments
        if "|" in line:
            ruleLines.append(line)
        elif ":" in line:
            key, value = line.split(":", 1)
            settings[key.strip().lower()] = value.split()
        else:
            raise ValueError(f"I do not understand this line: {line}")

    for needed in ("tapes", "states", "finals"):
        if not settings.get(needed):
            raise ValueError(f'The description needs a "{needed}:" line')

    try:
        tapeCount = int(settings["tapes"][0])
    except ValueError:
        raise ValueError('"tapes:" must be a number, for example "tapes: 2"')

    alphabet = settings.get("alphabet", ["0", "1"])
    extra = settings.get("extra symbols", [])
    for symbol in alphabet + extra:
        if len(symbol) != 1:
            raise ValueError(f"Symbols must be single characters, not {symbol!r}")

    # One State object for every name, so rules can point to them directly.
    names = settings["states"]
    if len(set(names)) != len(names):
        raise ValueError("State names must be unique")
    states = {name: State(name) for name in names}

    for line in ruleLines:
        parts = [part.strip() for part in line.split("|")]
        if len(parts) != 5:
            raise ValueError(f"A rule needs 5 parts (state | read | write | moves | next): {line}")
        name, read, write, moves, nextName = parts
        if name not in states:
            raise ValueError(f"Unknown state {name!r} in rule: {line}")
        if nextName not in states:
            raise ValueError(f"Unknown next state {nextName!r} in rule: {line}")
        # "0,_" becomes ["0", "_"]: one symbol per tape.
        split = lambda text: [symbol.strip() for symbol in text.split(",")]
        states[name].setNext(split(read), split(write), [m.upper() for m in split(moves)],
                             states[nextName])

    return MultiTapeTM([states[name] for name in names], settings["finals"],
                       alphabet, tapeCount, extra)


# =============================================================================
# MEMBER 2 - THE EXAMPLE, THE PROGRAM, AND THE ANSWER (outside the classes)
#
# In layman's terms: the program asks which machine to use, builds it, then
# keeps asking for input strings. For each one it runs the machine and says
# whether the string was accepted or rejected, and shows what is on every tape.
#
# The example below has two strips. Tape 1 holds the input. The worker walks
# along both strips together, and for each symbol it sees on Tape 1 it writes
# the same symbol on Tape 2. When Tape 1 runs out (a blank), the copy is
# finished and the worker accepts.
#
# Be ready to answer:
#   - Why only three rules in the example?  (one for 0, one for 1, one for "end of input")
#   - Why "S" on the last rule?             (nothing left to do, so the heads stay put)
#   - How do you run the machine for your own problem? (choose option 2 and type
#                                                       its rules, or load a file)
# =============================================================================
EXAMPLE_MACHINE = """
# Example: copy the binary input on Tape 1 onto Tape 2.
tapes: 2
alphabet: 0 1
states: q_copy q_accept
finals: q_accept

# state | read (tape 1, tape 2) | write | moves | next state
q_copy | 0,_ | 0,0 | R,R | q_copy
q_copy | 1,_ | 1,1 | R,R | q_copy
q_copy | _,_ | _,_ | S,S | q_accept
"""


def showTape(cells):
    """Show a tape without the blank cells around it ("(blank)" if nothing is on it)."""
    shown = "".join(cells).strip(BLANK)
    return shown if shown else "(blank)"


def askForMachine():
    """Let the person type the machine in, one question at a time."""
    lines = ["tapes: " + input("How many tapes? ")]
    alphabet = input("Input symbols, separated by spaces (press Enter for 0 1): ")
    if alphabet.strip():
        lines.append("alphabet: " + alphabet)
    extra = input("Extra tape symbols besides the input symbols and blank (Enter for none): ")
    if extra.strip():
        lines.append("extra symbols: " + extra)
    lines.append("states: " + input("State names, separated by spaces (the FIRST is the start state): "))
    lines.append("finals: " + input("Final (accepting) state names: "))

    print("\nNow the rules, one per line, in this form (the blank symbol is _):")
    print("   state | read symbols | write symbols | moves | next state")
    print("   example: q_copy | 0,_ | 0,0 | R,R | q_copy")
    print("Press Enter on an empty line when you are done.")
    while True:
        rule = input("Rule: ")
        if not rule.strip():
            break
        lines.append(rule)
    return lines


def chooseMachine():
    """Ask which machine to use and build it. Raises ValueError if it is wrong."""
    print("1 - Use the example copy machine")
    print("2 - Type in my own machine")
    print("3 - Load my machine from a text file")
    choice = input("Choose 1, 2 or 3: ").strip()
    if choice == "1":
        lines = EXAMPLE_MACHINE.splitlines()
    elif choice == "2":
        lines = askForMachine()
    elif choice == "3":
        with open(input("File name: ").strip(), encoding="utf-8") as file:
            lines = file.read().splitlines()
    else:
        raise ValueError("Please choose 1, 2 or 3.")
    return buildMachine(lines)


def runMachine(machine):
    """Keep asking for input strings and show what the machine does with each."""
    print("\nType an input string and press Enter.")
    print("Press Enter alone to test the empty string. Type quit to stop.")
    while True:
        text = input("\nEnter an input string: ").strip()
        if text == "quit":
            break

        # Anything outside the input alphabet is rejected before running.
        if any(symbol not in machine.sigma for symbol in text):
            print("Rejected: the input symbols are only " + ", ".join(machine.sigma) + ".")
            continue

        accepted = machine.deltaHat(text)

        # Print the final picture in plain language for the demonstration.
        print("Input:", text if text else "(empty string)")
        for i in range(machine.tapeCount):
            print(f"Tape {i + 1}:", showTape(machine.tape[i]))
        print("Steps:", machine.steps)
        print("Final state:", machine.current.name)
        if not accepted and machine.steps >= machine.maxSteps:
            print("(The machine hit the step limit, so it may loop forever.)")
        print("Result:", "Accepted" if accepted else "Rejected")


def main():
    """Set up the machine, then accept or reject the strings the person types."""
    machine = None
    while machine is None:
        try:
            machine = chooseMachine()
        except (ValueError, OSError) as problem:
            print("Error:", problem, "\n")
            continue
        if not machine.valid:           # the machine already printed what is wrong
            print("Please fix the problems above and try again.\n")
            machine = None
    runMachine(machine)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
