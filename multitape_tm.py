BLANK = "_"


# TODO (Member 1): Build the states and transitions for the chosen TM problem.
class State:
    def __init__(self, name):
        self.name = name
        self.next = {}

    def set_next(self, read, write, moves, next_state):
        """Add a rule: read these symbols, write these, move, then change state."""
        self.next[tuple(read)] = (tuple(write), tuple(moves), next_state)

    def delta(self, symbols):
        return self.next.get(tuple(symbols))


# TODO (Member 1): Run the machine by updating tapes, heads, and current state.
class MultiTapeTM:
    def __init__(self, states, start, accept, tape_count=2):
        self.states = {state.name: state for state in states}
        self.start = start
        self.accept = accept
        self.tape_count = tape_count

    def run(self, text):
        # Tape 1 holds the input; all other tape cells begin blank.
        tapes = [dict(enumerate(text))] + [{} for _ in range(self.tape_count - 1)]
        heads = [0] * self.tape_count
        state = self.start
        steps = 0

        while state != self.accept:
            read = [tape.get(head, BLANK) for tape, head in zip(tapes, heads)]
            rule = self.states[state].delta(read)
            if rule is None:
                return False, tapes, steps

            write, moves, state = rule
            for i in range(self.tape_count):
                tapes[i][heads[i]] = write[i]
                heads[i] += {"L": -1, "R": 1, "S": 0}[moves[i]]
            steps += 1

        return True, tapes, steps


# TODO (Member 2): Choose the final-project example and explain its rules in
# the defense. This example copies a binary input from Tape 1 to Tape 2.
copy = State("q_copy")
accept = State("q_accept")

copy.set_next(["0", BLANK], ["0", "0"], ["R", "R"], "q_copy")
copy.set_next(["1", BLANK], ["1", "1"], ["R", "R"], "q_copy")
copy.set_next([BLANK, BLANK], [BLANK, BLANK], ["S", "S"], "q_accept")

machine = MultiTapeTM([copy, accept], start="q_copy", accept="q_accept")
answer, tapes, steps = machine.run("1011")

print("Input: 1011")
print("Tape 2:", "".join(tapes[1].get(i, BLANK) for i in range(4)))
print("Steps:", steps)
print("Result:", "Accepted" if answer else "Rejected")
