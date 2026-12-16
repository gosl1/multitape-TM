
from copy import deepcopy

# Symbol used for unvisited tape cells.
BLANK = "_"

# One state and its transition rules.
class State:
    """Stores a state and the transitions that can be taken from it.

    Transitions are indexed by the symbols currently read on all tapes,
    allowing the machine to find the applicable rule for its current state.
    """

    # Initialize state name and rule table
    def __init__(self, name):
        self.name = name
        self.next = {}

    # Add one deterministic transition rule.
    def setNext(self, read, write, moves, nextState):
        """Register a transition for a specific combination of read symbols.

        Each transition defines what to write, how each head moves, and
        which state the machine enters next.
        """
        key = tuple(read)
        if key in self.next:
            raise ValueError(f"Duplicate rule for {key} in state {self.name}")
        self.next[key] = (nextState, tuple(write), tuple(moves))

    # Look up rule for current head symbols.
    def delta(self, symbols):
        """Return the transition matching the symbols read by the tape heads.

        An empty list indicates that no transition is defined for the
        current combination of symbols.
        """
        rule = self.next.get(tuple(symbols))
        return [rule] if rule is not None else []

# Building and validating the machine.
class MultiTapeTM:
    """Represents and executes a deterministic multi-tape Turing machine.

    The class stores the machine's states, alphabets, tapes, and head
    positions, and provides the operations needed to run an input string.
    """

    # Store machine setup and validate rules.
    def __init__(self, states, finals, symbols=None, tapeCount=2, extraSymbols=None):
        self.sigma = deepcopy(symbols) if symbols is not None else ["0", "1"]
        self.q = deepcopy(states)
        self.f = deepcopy(finals)
        self.tapeCount = tapeCount
        self.gamma = self.sigma + (deepcopy(extraSymbols) if extraSymbols else []) + [BLANK]
        self.maxSteps = 100000

        self.tape = []
        self.tapeHead = []
        self.current = None
        self.steps = 0

        self.valid = True
        self.checkTransitions()

    # Print error and mark machine invalid.
    def error(self, message):
        """Report a machine configuration error and prevent execution.

        The validity flag allows the rest of the program to detect an
        invalid machine before attempting to process an input.
        """
        print("Error:", message)
        self.valid = False

    # Validations
    def checkTransitions(self):
        """Check whether the machine's states and transition rules are valid.

        This verifies state references, tape counts, symbols, and head
        movements before the machine is used.
        """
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
                if len(read) != self.tapeCount or len(write) != self.tapeCount \
                        or len(moves) != self.tapeCount:
                    self.error(f"{state.name} has a rule that does not fit {self.tapeCount} tapes")
                if any(symbol not in self.gamma for symbol in read + write):
                    self.error(f"{state.name} uses a symbol that is not allowed: {read} -> {write}")
                if any(move not in ("L", "R", "S") for move in moves):
                    self.error(f"{state.name} has a move that is not L, R or S: {moves}")
                if nextState not in self.q:
                    self.error(f"{state.name} goes to a state that is not in the list")

    # Put input on first tape, blank others, and start heads at index 2.
    def loadInput(self, text):
        """Initialize the tapes and head positions for a new input string.

        The input is placed on Tape 1, while the remaining tapes start
        blank; all heads begin at the first input position.
        """
        self.tape = [[BLANK] * 2 + list(text) + [BLANK] * 2]
        self.tape += [[BLANK] * 2 for _ in range(self.tapeCount - 1)]
        self.tapeHead = [2] * self.tapeCount
        for i in range(self.tapeCount):
            self.keepPadding(i)

    # Keep blank buffer around tape head.
    def keepPadding(self, i):
        """Extend tape i with blank cells when its head approaches an edge.

        This maintains enough space around each head to simulate the
        unbounded tape used in the Turing machine model.
        """
        while self.tapeHead[i] < 2:
            self.tape[i].insert(0, BLANK)
            self.tapeHead[i] += 1
        while self.tapeHead[i] > len(self.tape[i]) - 3:
            self.tape[i].append(BLANK)

    # Move head and extend tape if needed.
    def moveHead(self, i, move):
        """Move the head on tape i according to its transition instruction.

        After moving, the tape is checked and extended if additional
        blank cells are needed.
        """
        if move == "L":
            self.tapeHead[i] -= 1
        elif move == "R":
            self.tapeHead[i] += 1
        self.keepPadding(i)

    # Where the TM Runs
    def deltaHat(self, text):
        """Execute the machine on an input string and return its result.

        Each iteration reads all tapes, applies the matching transition,
        updates the tapes and heads, and checks for an accepting state.
        """
        # Initialization
        if not self.valid:
            return False
        if any(symbol not in self.sigma for symbol in text):
            return False

        self.loadInput(text)
        self.current = self.q[0]
        self.steps = 0

        # Transition Loop
        while self.current.name not in self.f:
            if self.steps >= self.maxSteps:
                return False

            # Collect the symbols currently under all tape heads.
            symbols = [self.tape[i][self.tapeHead[i]] for i in range(self.tapeCount)]

            # asks the current state to find the rule for the symbols just read.
            rules = self.current.delta(symbols)
            if not rules:
                return False

            # Apply the transition rule to every tape (write and move), then advance state.
            nextState, write, moves = rules[0]
            for i in range(self.tapeCount):
                self.tape[i][self.tapeHead[i]] = write[i]
                self.moveHead(i, moves[i])

            self.current = nextState
            self.steps += 1

        return True

# The Parser.
def buildMachine(lines):
    """Build a MultiTapeTM from a text-based machine description.

    It reads the machine settings and transition rules, creates the state
    objects, connects their transitions, and returns the configured machine. Parser.
    """
    settings = {}
    ruleLines = []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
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

    # Checks and creates State objects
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

        # Split each transition field into one entry per tape.
        split = lambda text: [symbol.strip() for symbol in text.split(",")]
        states[name].setNext(split(read), split(write), [m.upper() for m in split(moves)],
                             states[nextName])

    return MultiTapeTM([states[name] for name in names], settings["finals"],
                       alphabet, tapeCount, extra)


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

# Trim outer blanks for display.
def showTape(cells):
    """Format a tape for display by hiding unused blank cells at its edges."""
    shown = "".join(cells).strip(BLANK)
    return shown if shown else "(blank)"


# collect input present input rules for (2)
def askForMachine():
    """Collect a machine description interactively from the user.

    The entered settings and transitions are returned as lines in the
    same format accepted by buildMachine().
    """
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

# choose machine to run
def chooseMachine():
    """Select a built-in, manually entered, or file-based machine description.

    The selected description is passed to buildMachine(), which creates
    and validates the corresponding MultiTapeTM object.
    """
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


# input loop and alphabet check / calls simulation and shows results.
def runMachine(machine):
    """Process input strings using the selected machine and display each result.

    For every input, it runs deltaHat() and reports the final tapes,
    number of transitions, final state, and acceptance result.
    """
    print("\nType an input string and press Enter.")
    print("Press Enter alone to test the empty string. Type quit to stop.")
    while True:
        text = input("\nEnter an input string: ").strip()
        if text == "quit":
            break

        if any(symbol not in machine.sigma for symbol in text):
            print("Rejected: the input symbols are only " + ", ".join(machine.sigma) + ".")
            continue

        # Runs the actual Turing machine simulation by calling deltaHat().
        accepted = machine.deltaHat(text)

        # print results
        print("Input:", text if text else "(empty string)")
        for i in range(machine.tapeCount):
            print(f"Tape {i + 1}:", showTape(machine.tape[i]))
        print("Steps:", machine.steps)
        print("Final state:", machine.current.name)
        if not accepted and machine.steps >= machine.maxSteps:
            print("(The machine hit the step limit, so it may loop forever.)")
        print("Result:", "Accepted" if accepted else "Rejected")


def main():
    """Set up a valid machine and start the input-processing loop.

    If the selected machine description is invalid or cannot be loaded,
    the program reports the problem and asks the user to try again.
    """
    machine = None
    while machine is None:
        try:
            machine = chooseMachine()
        except (ValueError, OSError) as problem:
            print("Error:", problem, "\n")
            continue
        if not machine.valid:
            print("Please fix the problems above and try again.\n")
            machine = None
    runMachine(machine)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
