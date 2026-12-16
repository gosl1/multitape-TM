import contextlib
import io
import unittest

from multitape_tm_practice import BLANK, EXAMPLE_MACHINE, MultiTapeTM, State, buildMachine, showTape


def exampleMachine():
    return buildMachine(EXAMPLE_MACHINE.splitlines())


class CopyMachineTests(unittest.TestCase):
    def test_example_has_its_own_state_names(self):
        machine = exampleMachine()
        self.assertEqual([state.name for state in machine.q], ["q_copy", "q_accept"])
        self.assertEqual(machine.f, ["q_accept"])
        self.assertEqual(machine.sigma, ["0", "1"])

    def test_copies_binary_string(self):
        machine = exampleMachine()
        self.assertTrue(machine.deltaHat("1011"))
        self.assertEqual(showTape(machine.tape[0]), "1011")
        self.assertEqual(showTape(machine.tape[1]), "1011")
        self.assertEqual(machine.steps, 5)
        self.assertEqual(machine.current.name, "q_accept")

    def test_accepts_empty_string(self):
        machine = exampleMachine()
        self.assertTrue(machine.deltaHat(""))
        self.assertEqual(showTape(machine.tape[1]), "(blank)")
        self.assertEqual(machine.steps, 1)

    def test_rejects_symbol_outside_alphabet(self):
        machine = exampleMachine()
        self.assertFalse(machine.deltaHat("10a1"))

    def test_can_run_twice(self):
        machine = exampleMachine()
        machine.deltaHat("11")
        self.assertTrue(machine.deltaHat("0"))
        self.assertEqual(showTape(machine.tape[1]), "0")


class OwnMachineTests(unittest.TestCase):
    """The program must run machines other than the copy example."""

    REVERSE = """
        tapes: 2
        states: go back done
        finals: done
        go   | 0,_ | 0,_ | R,S | go
        go   | 1,_ | 1,_ | R,S | go
        go   | _,_ | _,_ | L,S | back
        back | 0,_ | 0,0 | L,R | back
        back | 1,_ | 1,1 | L,R | back
        back | _,_ | _,_ | S,S | done
    """

    def test_reverse_machine_with_different_state_names(self):
        machine = buildMachine(self.REVERSE.splitlines())
        self.assertEqual([state.name for state in machine.q], ["go", "back", "done"])
        self.assertTrue(machine.deltaHat("110"))
        self.assertEqual(showTape(machine.tape[0]), "110")
        self.assertEqual(showTape(machine.tape[1]), "011")
        self.assertEqual(machine.steps, 8)

    def test_extra_tape_symbols_and_one_tape(self):
        machine = buildMachine("""
            tapes: 1
            extra symbols: X
            states: a b
            finals: b
            a | 0 | X | R | a
            a | _ | _ | S | b
        """.splitlines())
        self.assertTrue(machine.deltaHat("00"))
        self.assertEqual(showTape(machine.tape[0]), "XX")

    def test_three_tapes(self):
        machine = buildMachine("""
            tapes: 3
            states: s t
            finals: t
            s | 1,_,_ | 1,1,1 | R,R,R | s
            s | _,_,_ | _,_,_ | S,S,S | t
        """.splitlines())
        self.assertTrue(machine.deltaHat("11"))
        self.assertEqual(showTape(machine.tape[2]), "11")

    def test_custom_alphabet(self):
        machine = buildMachine("""
            tapes: 1
            alphabet: a b
            states: s t
            finals: t
            s | a | a | R | s
            s | b | b | R | s
            s | _ | _ | S | t
        """.splitlines())
        self.assertTrue(machine.deltaHat("abba"))
        self.assertFalse(machine.deltaHat("abc"))

    def test_comments_blank_lines_and_lowercase_moves_are_fine(self):
        machine = buildMachine("""
            # a comment

            tapes: 1
            states: s t
            finals: t
            s | 1 | 1 | r | s
            s | _ | _ | s | t
        """.splitlines())
        self.assertTrue(machine.deltaHat("11"))


class BuildMachineErrorTests(unittest.TestCase):
    def test_missing_states_line(self):
        with self.assertRaises(ValueError):
            buildMachine(["tapes: 2", "finals: f"])

    def test_missing_tapes_line(self):
        with self.assertRaises(ValueError):
            buildMachine(["states: a b", "finals: b"])

    def test_tapes_must_be_a_number(self):
        with self.assertRaises(ValueError):
            buildMachine(["tapes: two", "states: a", "finals: a"])

    def test_unknown_next_state(self):
        with self.assertRaises(ValueError):
            buildMachine(["tapes: 1", "states: a", "finals: a", "a | 0 | 0 | R | nowhere"])

    def test_unknown_state_in_rule(self):
        with self.assertRaises(ValueError):
            buildMachine(["tapes: 1", "states: a", "finals: a", "z | 0 | 0 | R | a"])

    def test_rule_with_wrong_number_of_parts(self):
        with self.assertRaises(ValueError):
            buildMachine(["tapes: 1", "states: a", "finals: a", "a | 0 | 0 | R"])

    def test_duplicate_state_names(self):
        with self.assertRaises(ValueError):
            buildMachine(["tapes: 1", "states: a a", "finals: a"])

    def test_duplicate_rule(self):
        with self.assertRaises(ValueError):
            buildMachine(["tapes: 1", "states: a", "finals: a",
                          "a | 0 | 0 | R | a", "a | 0 | 1 | R | a"])

    def test_symbols_must_be_single_characters(self):
        with self.assertRaises(ValueError):
            buildMachine(["tapes: 1", "alphabet: 00 1", "states: a", "finals: a"])

    def test_line_that_makes_no_sense(self):
        with self.assertRaises(ValueError):
            buildMachine(["hello there"])

    def test_bad_symbol_in_rule_prints_error_and_does_not_run(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            machine = buildMachine(["tapes: 1", "states: a b", "finals: b", "a | x | x | R | b"])
        self.assertIn("Error", output.getvalue())
        self.assertFalse(machine.valid)
        self.assertFalse(machine.deltaHat("0"))


class MachineBehaviorTests(unittest.TestCase):
    def test_missing_transition_rejects(self):
        start = State("q_start")
        accept = State("q_accept")
        start.setNext(["0", BLANK], ["0", "0"], ["R", "R"], start)  # no rule for "1"
        start.setNext([BLANK, BLANK], [BLANK, BLANK], ["S", "S"], accept)
        machine = MultiTapeTM([start, accept], ["q_accept"])
        self.assertFalse(machine.deltaHat("01"))
        self.assertEqual(machine.current.name, "q_start")

    def test_duplicate_transition_is_refused(self):
        state = State("q_start")
        state.setNext(["0", BLANK], ["0", "0"], ["R", "R"], state)
        with self.assertRaises(ValueError):
            state.setNext(["0", BLANK], ["1", "1"], ["R", "R"], state)

    def test_tape_grows_to_the_left(self):
        q0, q1, q2, accept = State("q0"), State("q1"), State("q2"), State("q_accept")
        q0.setNext([BLANK, BLANK], [BLANK, BLANK], ["L", "L"], q1)
        q1.setNext([BLANK, BLANK], [BLANK, BLANK], ["L", "L"], q2)
        q2.setNext([BLANK, BLANK], [BLANK, BLANK], ["S", "S"], accept)
        machine = MultiTapeTM([q0, q1, q2, accept], ["q_accept"])
        self.assertTrue(machine.deltaHat(""))
        self.assertEqual(machine.steps, 3)

    def test_step_limit_stops_a_loop(self):
        loop = State("q_loop")
        accept = State("q_accept")
        loop.setNext([BLANK, BLANK], [BLANK, BLANK], ["S", "S"], loop)
        machine = MultiTapeTM([loop, accept], ["q_accept"])
        machine.maxSteps = 50
        self.assertFalse(machine.deltaHat(""))
        self.assertEqual(machine.steps, 50)

    def test_machine_keeps_its_own_copy_of_the_states(self):
        original = State("q_start")
        accept = State("q_accept")
        machine = MultiTapeTM([original, accept], ["q_accept"])
        self.assertIsNot(machine.q[0], original)


class CheckTests(unittest.TestCase):
    def build(self, read, write, moves, includeNext=True):
        start = State("q_start")
        accept = State("q_accept")
        start.setNext(read, write, moves, accept if includeNext else State("q_lost"))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            machine = MultiTapeTM([start, accept], ["q_accept"])
        return machine, output.getvalue()

    def test_symbol_outside_alphabet_prints_error(self):
        machine, printed = self.build(["x", BLANK], ["x", "x"], ["R", "R"])
        self.assertIn("Error", printed)
        self.assertFalse(machine.valid)
        self.assertFalse(machine.deltaHat("0"))

    def test_wrong_number_of_tapes_prints_error(self):
        machine, printed = self.build(["0"], ["0"], ["R"])
        self.assertIn("Error", printed)
        self.assertFalse(machine.valid)

    def test_bad_move_prints_error(self):
        machine, printed = self.build(["0", BLANK], ["0", "0"], ["X", "R"])
        self.assertIn("Error", printed)

    def test_unknown_next_state_prints_error(self):
        machine, printed = self.build(["0", BLANK], ["0", "0"], ["R", "R"], includeNext=False)
        self.assertIn("Error", printed)

    def test_unknown_final_state_prints_error(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            machine = MultiTapeTM([State("q_start")], ["q_missing"])
        self.assertIn("Error", output.getvalue())
        self.assertFalse(machine.valid)

    def test_blank_cannot_be_an_input_symbol(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            machine = MultiTapeTM([State("q_start")], ["q_start"], ["0", BLANK])
        self.assertIn("Error", output.getvalue())
        self.assertFalse(machine.valid)


class ShowTapeTests(unittest.TestCase):
    def test_trims_blanks_around_tape(self):
        self.assertEqual(showTape(list("__101__")), "101")

    def test_empty_tape(self):
        self.assertEqual(showTape(list("____")), "(blank)")


if __name__ == "__main__":
    unittest.main()
