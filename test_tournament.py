import unittest

from tournament import (
    BughouseTournament, player_key, is_the_same_game,
    DuplicatePlayerError, UnknownPlayerError,
    NotPairedError, AlreadyPairedError,
    GameError, GameNotFoundError, RoundNotFinishedError
)

class Player:
    def __init__(self, name=None):
        if name:
            self.name = name

class TestBughouseTournament(unittest.TestCase):
    def test_player_key(self):
        self.assertEqual(player_key("P1"), "P1")
        self.assertEqual(player_key(Player("P2")), "P2")
        p3 = Player()
        self.assertTrue(player_key(p3).startswith("ID-"))

    def test_is_the_same_game(self):
        g1 = ("P1", "P2", "P3", "P4")
        self.assertTrue(is_the_same_game(g1, ("P3", "P4", "P1", "P2")))
        self.assertTrue(is_the_same_game(g1, ("P2", "P1", "P4", "P3")))
        self.assertFalse(is_the_same_game(g1, ("P1", "P3", "P2", "P4")))

    def test_tournament_errors(self):
        t = BughouseTournament()
        t.add_player("P1")

        with self.assertRaises(DuplicatePlayerError):
            t.add_player("P1")

        with self.assertRaises(UnknownPlayerError):
            t._player_key("X", False)

    def test_round_and_pairing_errors(self):
        t = BughouseTournament()
        players = ["P1", "P2", "P3", "P4"]
        for p in players: t.add_player(p)

        t.new_round([("P1", "P2", "P3", "P4")])

        with self.assertRaises(RoundNotFinishedError):
            t.new_round([])

        with self.assertRaises(AlreadyPairedError):
            t._add_game("P1", "P5", "P6", "P7")

    def test_not_paired_error(self):
        t = BughouseTournament()
        t.add_player("P1")
        with self.assertRaises(NotPairedError):
            t._player_key("P1", True)

    def test_game_errors(self):
        t = BughouseTournament()
        with self.assertRaises(GameError):
            t._add_game("P1", "P2", "P3")

        t.add_player("P1")
        t.add_player("P2")
        t.add_player("P3")
        t.add_player("P4")
        t.new_round([("P1", "P2", "P3", "P4")])

        with self.assertRaises(GameNotFoundError):
            t.add_result("P1", "P3", "P2", "P4", 1, 0)

    def test_add_result_success(self):
        t = BughouseTournament()
        players = ["P1", "P2", "P3", "P4"]
        for p in players:
            t.add_player(p)

        t.new_round([("P1", "P2", "P3", "P4")])
        t.add_result("P1", "P2", "P3", "P4", 2, 0)

        self.assertEqual(len(t.history), 1)
        self.assertEqual(t.history[0].result, (2, 0))
        self.assertEqual(t.history[0].players, ("P1", "P2", "P3", "P4"))

        self.assertEqual(len(t.rnd), 0)
        self.assertEqual(len(t.paired), 0)

    def test_standings_with_buchholz(self):
        t = BughouseTournament()
        for p in ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]:
            t.add_player(p)

        t.new_round([("P1", "P2", "P3", "P4"), ("P5", "P6", "P7", "P8")])
        t.add_result("P1", "P2", "P3", "P4", 2, 0)
        t.add_result("P5", "P6", "P7", "P8", 2, 1)

        rows = list(t.get_standings())
        self.assertIn(rows[0].player, {"P5", "P6"})
        self.assertEqual(rows[0].score, 2)
        self.assertEqual(rows[0].tb, 2)

        self.assertIn(rows[2].player, {"P1", "P2"})
        self.assertEqual(rows[2].score, 2)
        self.assertEqual(rows[2].tb, 0)

if __name__ == '__main__':
    unittest.main()
