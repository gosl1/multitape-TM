BLANK = "_"


# MEMBER 1 — MACHINE ENGINE
# Explain this section in the defense: State holds the rules for one state;
# MultiTapeTM applies those rules to the tapes and decides whether to accept.
class State:
    """A state and the transitions that can leave it."""

    def __init__(self, name):
        # Each state is identified by its name and stores rules in a dictionary.
        State._validate_name(name)
        self.name = name
        self.next = {}

    @staticmethod
    def _validate_name(name):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("State name cannot be empty")

    def set_next(self, read, write, moves, next_state):
        """Add a rule: read tuple -> write tuple, move tuple, next state."""
        State._validate_name(next_state)

        # All three tuples must describe the same number of tapes.
        if len(read) != len(write) or len(read) != len(moves):
            raise ValueError("A transition must have one read, write, and move per tape")
        if any(move not in ("L", "R", "S") for move in moves):
            raise ValueError("Moves must be L, R, or S")

        # A deterministic state can have only one rule for each read tuple.
        key = tuple(read)
        if key in self.next:
            raise ValueError(f'Duplicate transition for ({", ".join(read)}) in {self.name}')
        self.next[key] = (tuple(write), tuple(moves), next_state)

    def delta(self, symbols):
        """Look up the rule matching the symbols under every tape head."""
        return self.next.get(tuple(symbols))


class MultiTapeTM:
    """Run a deterministic Turing machine with one head on each tape."""

    def __init__(self, states_list, start, accept, reject=None, tape_count=2):
        # Index states by name so a transition can quickly find its next state.
        if tape_count < 1:
            raise ValueError("The machine needs at least one tape")

        self.states = {state.name: state for state in states_list}
        if len(self.states) != len(states_list):
            raise ValueError("State names must be unique")
        if start not in self.states:
            raise ValueError(f"Unknown start state: {start}")
        if accept not in self.states:
            raise ValueError(f"Unknown accepting state: {accept}")

        self.start = start
        self.accept = accept
        self.reject = reject
        self.tape_count = tape_count
        self.blank = BLANK
        self._validate_transitions()

    def _validate_transitions(self):
        """Check that every rule fits this machine's tape count and states."""
        for state in self.states.values():
            for read, (write, moves, next_state) in state.next.items():
                if len(read) != self.tape_count:
                    raise ValueError(f"{state.name} transitions must read {self.tape_count} tapes")
                if len(write) != self.tape_count or len(moves) != self.tape_count:
                    raise ValueError(f"{state.name} transitions must control {self.tape_count} tapes")
                if next_state not in self.states:
                    raise ValueError(f"Unknown next state: {next_state}")

    def run(self, text, max_steps=1000):
        """Run input; return acceptance, tape contents, steps, and final state."""
        if not isinstance(text, str):
            raise TypeError("Input must be a string")

        # Store only non-blank cells: a missing dictionary position reads as "_".
        # The input goes on Tape 1; the remaining tapes start empty and blank.
        tapes = [dict(enumerate(text))] + [{} for _ in range(self.tape_count - 1)]
        heads = [0] * self.tape_count
        state_name = self.start
        steps = 0

        # One loop iteration is one TM transition.
        while state_name != self.accept:
            # Reject immediately in a designated reject state or if no rule matches.
            if self.reject is not None and state_name == self.reject:
                return False, tapes, steps, state_name
            if steps >= max_steps:
                raise RuntimeError(f"Step limit reached: {max_steps}")

            # Read one symbol under each head, then find this state's matching rule.
            state = self.states[state_name]
            read = [tape.get(head, self.blank) for tape, head in zip(tapes, heads)]
            rule = state.delta(read)
            if rule is None:
                return False, tapes, steps, state_name

            # Apply the rule to every tape: write first, then move that tape's head.
            write, moves, state_name = rule
            for tape_number in range(self.tape_count):
                tapes[tape_number][heads[tape_number]] = write[tape_number]
                if moves[tape_number] == "L":
                    heads[tape_number] -= 1
                elif moves[tape_number] == "R":
                    heads[tape_number] += 1

            steps += 1

        return True, tapes, steps, state_name


# MEMBER 2 — ENCODED ANSWER AND DEMONSTRATION
# Explain this section in the defense: these three rules copy each input bit
# from Tape 1 to Tape 2, then accept when both heads see a blank.
def create_copy_machine():
    """Build the two-tape machine using the assigned state names."""
    copy = State("q_copy")
    accept = State("q_accept")

    # Read a 0: preserve it on Tape 1, copy it to Tape 2, and move right.
    copy.set_next(["0", BLANK], ["0", "0"], ["R", "R"], "q_copy")
    # Read a 1: preserve it on Tape 1, copy it to Tape 2, and move right.
    copy.set_next(["1", BLANK], ["1", "1"], ["R", "R"], "q_copy")
    # End of input: both heads see blank, so stop and accept.
    copy.set_next([BLANK, BLANK], [BLANK, BLANK], ["S", "S"], "q_accept")

    return MultiTapeTM([copy, accept], start="q_copy", accept="q_accept")


def tape_text(tape, length):
    """Display the requested tape cells in order, showing blanks as underscores."""
    return "".join(tape.get(i, BLANK) for i in range(length))


def demonstrate_member2():
    """Ask for an input, run the example machine, and show its result."""
    # The example's input alphabet is binary; the empty string is also valid.
    text = input("Enter a binary input (for example, 1011): ").strip()

    if any(symbol not in ("0", "1") for symbol in text):
        print("Rejected: input alphabet is only 0 and 1.")
        return

    machine = create_copy_machine()
    # The result includes the answer, both tape dictionaries, step count, and final state.
    accepted, tapes, steps, final_state = machine.run(text)

    # Print the configuration in plain language for the project demonstration.
    print("\nInput:", text if text else "(empty string)")
    print("Tape 1:", tape_text(tapes[0], len(text)))
    print("Tape 2:", tape_text(tapes[1], len(text)))
    print("Steps:", steps)
    print("Final state:", final_state)
    print("Result:", "Accepted" if accepted else "Rejected")


if __name__ == "__main__":
    demonstrate_member2()
