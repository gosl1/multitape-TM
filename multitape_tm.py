BLANK = "_"


class State:
    """One state and the transition rules that leave it."""

    def __init__(self, name):
        State._validate_name(name)
        self.name = name
        self.next = {}

    @staticmethod
    def _validate_name(name):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("State name cannot be empty")

    def set_next(self, read, write, moves, next_state):
        """Store one multitape transition in this state's table."""
        State._validate_name(next_state)

        if len(read) != len(write) or len(read) != len(moves):
            raise ValueError("A transition must have one read, write, and move per tape")
        if any(move not in ("L", "R", "S") for move in moves):
            raise ValueError("Moves must be L, R, or S")

        key = tuple(read)
        if key in self.next:
            raise ValueError(f'Duplicate transition for ({", ".join(read)}) in {self.name}')
        self.next[key] = (tuple(write), tuple(moves), next_state)

    def delta(self, symbols):
        """Return the transition for the symbols under all tape heads."""
        return self.next.get(tuple(symbols))


class MultiTapeTM:
    """Deterministic Turing machine with one head on each tape."""

    def __init__(self, states_list, start, accept, reject=None, tape_count=2):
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
        for state in self.states.values():
            for read, (write, moves, next_state) in state.next.items():
                if len(read) != self.tape_count:
                    raise ValueError(f"{state.name} transitions must read {self.tape_count} tapes")
                if len(write) != self.tape_count or len(moves) != self.tape_count:
                    raise ValueError(f"{state.name} transitions must control {self.tape_count} tapes")
                if next_state not in self.states:
                    raise ValueError(f"Unknown next state: {next_state}")

    def run(self, text, max_steps=1000):
        """Run text and return (accepted, tapes, steps, final_state)."""
        if not isinstance(text, str):
            raise TypeError("Input must be a string")

        # Tape 1 starts with the input. Other tapes and unused tape cells are blank.
        tapes = [dict(enumerate(text))] + [{} for _ in range(self.tape_count - 1)]
        heads = [0] * self.tape_count
        state_name = self.start
        steps = 0

        while state_name != self.accept:
            if self.reject is not None and state_name == self.reject:
                return False, tapes, steps, state_name
            if steps >= max_steps:
                raise RuntimeError(f"Step limit reached: {max_steps}")

            state = self.states[state_name]
            read = [tape.get(head, self.blank) for tape, head in zip(tapes, heads)]
            rule = state.delta(read)
            if rule is None:
                return False, tapes, steps, state_name

            write, moves, state_name = rule
            for tape_number in range(self.tape_count):
                tapes[tape_number][heads[tape_number]] = write[tape_number]
                if moves[tape_number] == "L":
                    heads[tape_number] -= 1
                elif moves[tape_number] == "R":
                    heads[tape_number] += 1

            steps += 1

        return True, tapes, steps, state_name


def create_copy_machine():
    """Member 2: the encoded multitape TM copy-machine answer."""
    copy = State("q_copy")
    accept = State("q_accept")

    copy.set_next(["0", BLANK], ["0", "0"], ["R", "R"], "q_copy")
    copy.set_next(["1", BLANK], ["1", "1"], ["R", "R"], "q_copy")
    copy.set_next([BLANK, BLANK], [BLANK, BLANK], ["S", "S"], "q_accept")

    return MultiTapeTM([copy, accept], start="q_copy", accept="q_accept")


def tape_text(tape, length):
    """Member 2: format a tape so it is easy to show during defense."""
    return "".join(tape.get(i, BLANK) for i in range(length))


def demonstrate_member2():
    """Member 2: accept a binary string and print the complete result."""
    text = input("Enter a binary input (for example, 1011): ").strip()

    if any(symbol not in ("0", "1") for symbol in text):
        print("Rejected: input alphabet is only 0 and 1.")
        return

    machine = create_copy_machine()
    accepted, tapes, steps, final_state = machine.run(text)

    print("\nInput:", text if text else "(empty string)")
    print("Tape 1:", tape_text(tapes[0], len(text)))
    print("Tape 2:", tape_text(tapes[1], len(text)))
    print("Steps:", steps)
    print("Final state:", final_state)
    print("Result:", "Accepted" if accepted else "Rejected")


if __name__ == "__main__":
    demonstrate_member2()
