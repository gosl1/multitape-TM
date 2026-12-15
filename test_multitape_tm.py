import unittest

from multitape_tm import BLANK, MultiTapeTM, State, create_copy_machine, tape_text


def make_copy_machine():
    copy = State("q_copy")
    accept = State("q_accept")
    copy.set_next(["0", BLANK], ["0", "0"], ["R", "R"], "q_copy")
    copy.set_next(["1", BLANK], ["1", "1"], ["R", "R"], "q_copy")
    copy.set_next([BLANK, BLANK], [BLANK, BLANK], ["S", "S"], "q_accept")
    return MultiTapeTM([copy, accept], start="q_copy", accept="q_accept")


class StateTests(unittest.TestCase):
    def test_rejects_empty_state_name(self):
        with self.assertRaises(ValueError):
            State(" ")

    def test_rejects_duplicate_transition(self):
        state = State("q_copy")
        state.set_next(["0", BLANK], ["0", "0"], ["R", "R"], "q_copy")
        with self.assertRaises(ValueError):
            state.set_next(["0", BLANK], ["0", "0"], ["R", "R"], "q_copy")


class Member2ExampleTests(unittest.TestCase):
    def test_copy_machine_uses_required_state_names(self):
        machine = create_copy_machine()
        self.assertEqual(machine.start, "q_copy")
        self.assertEqual(machine.accept, "q_accept")
        self.assertEqual(set(machine.states), {"q_copy", "q_accept"})

    def test_tape_text_marks_unused_cells_as_blank(self):
        self.assertEqual(tape_text({0: "1", 1: "0", 2: "1"}, 5), "101__")


class MultiTapeTMTests(unittest.TestCase):
    def test_copy_accepts_binary_string(self):
        accepted, tapes, steps, final_state = make_copy_machine().run("1011")

        copy = "".join(tapes[1].get(i, BLANK) for i in range(4))
        self.assertTrue(accepted)
        self.assertEqual(copy, "1011")
        self.assertEqual(steps, 5)
        self.assertEqual(final_state, "q_accept")

    def test_empty_string_is_accepted(self):
        accepted, _, steps, final_state = make_copy_machine().run("")
        self.assertTrue(accepted)
        self.assertEqual(steps, 1)
        self.assertEqual(final_state, "q_accept")

    def test_missing_transition_rejects(self):
        machine = make_copy_machine()
        accepted, _, steps, final_state = machine.run("102")
        self.assertFalse(accepted)
        self.assertEqual(steps, 2)
        self.assertEqual(final_state, "q_copy")

    def test_unknown_start_state_is_rejected(self):
        copy = State("q_copy")
        accept = State("q_accept")
        with self.assertRaises(ValueError):
            MultiTapeTM([copy, accept], start="missing", accept="q_accept")


if __name__ == "__main__":
    unittest.main()
