import unittest
from schedule import seed, calc_stats, choose_squad, make_schedule, PlayerStats, team_same_points_pattern, opp_same_points_pattern

class NoAttr:
    pass

class MockPlayer:
    def __init__(self, elo=None, ELO=None):
        if elo is not None:
            self.elo = elo
        if ELO is not None:
            self.ELO = ELO

class MockMatch:
    def __init__(self, rnd, players, result):
        self.round = rnd
        self.players = players
        self.result = result

class MockTournament:
    def __init__(self, players, history, qrnd):
        self.players = players
        self.history = history
        self.qrnd = qrnd

class TestSchedule(unittest.TestCase):
    def test_seed_elo_order(self):
        players = {
            "P1": MockPlayer(elo=1200),
            "P2": MockPlayer(elo=1800),
            "P3": MockPlayer(elo=1500)
        }
        res = seed(players)
        self.assertEqual(res, ["P2", "P3", "P1"])

    def test_seed_elo_variants(self):
        players = {"P1": MockPlayer(ELO=2000)}
        self.assertEqual(seed(players), ["P1"])

        players = {"P1": "StringPlayer"}
        self.assertEqual(seed(players), ["P1"])

        players = {"P1": NoAttr()}
        self.assertEqual(seed(players), ["P1"])

    def test_seed_mixed(self):
        players = {
            "N1": "StringPlayer",
            "E1": MockPlayer(elo=1000),
            "N2": MockPlayer()
        }
        res = seed(players)
        self.assertEqual(res[0], "E1")
        self.assertSetEqual(set(res[1:]), {"N1", "N2"})

    def test_seed_entropy(self):
        players = {f"P{i}": MockPlayer() for i in range(50)}
        res1 = seed(players)
        res2 = seed(players)
        self.assertNotEqual(res1, res2)

    def test_calc_stats_basic(self):
        players = {f"P{i}": MockPlayer() for i in range(4)}
        history = [MockMatch(1, ("P0", "P1", "P2", "P3"), (2, 0))]
        t = MockTournament(players, history, 1)
        stats = calc_stats(t)
        self.assertEqual(stats["P0"].points, 2)
        self.assertEqual(stats["P0"].qmatches, 1)
        self.assertEqual(stats["P1"].partners, ["P0"])

    def test_choose_squad_too_few(self):
        stats = {f"P{i}": PlayerStats(i) for i in range(3)}
        self.assertEqual(choose_squad(stats), [])

    def test_choose_squad_6_players(self):
        stats = {f"P{i}": PlayerStats(i) for i in range(6)}
        stats["P0"].byes = 1
        stats["P1"].byes = 1
        squad = choose_squad(stats)
        self.assertEqual(len(squad), 4)
        self.assertIn("P0", squad)
        self.assertIn("P1", squad)

    def test_choose_squad_priority(self):
        stats = {f"P{i}": PlayerStats(i) for i in range(5)}
        squad = choose_squad(stats)
        self.assertEqual(len(squad), 4)
        self.assertNotIn("P4", squad)

    def test_ideal(self):
        players = {f"P{i}": MockPlayer(elo=2000-i) for i in range(1, 21)}
        t = MockTournament(players, [], 0)
        games = make_schedule(t)
        self.assertEqual(len(games), 5)

        for i in range(1, 6):
            p = f"P{i}"
            g = next(m for m in games if p in m)
            t1, t2 = set(g[:2]), set(g[2:])
            partner = f"P{i+10}"
            opp1, opp2 = f"P{i+5}", f"P{i+15}"

            if p in t1:
                self.assertIn(partner, t1)
                self.assertTrue(opp1 in t2 or opp2 in t2)
            else:
                self.assertIn(partner, t2)
                self.assertTrue(opp1 in t1 or opp2 in t1)

    def test_patterns_diff_points(self):
        s1, s2 = PlayerStats(0), PlayerStats(1)
        s1.points, s2.points = 2, 0
        stats = {"P1": s1, "P2": s2}
        self.assertEqual(team_same_points_pattern("P1", "P2", stats, {}), 0)
        self.assertEqual(opp_same_points_pattern("P1", "P2", stats, {}), 0)

    def test_make_schedule_failed_or_empty(self):
        t = MockTournament({}, [], 0)
        self.assertEqual(make_schedule(t), [])

        players = {f"P{i}": MockPlayer() for i in range(2)}
        t = MockTournament(players, [], 0)
        self.assertEqual(make_schedule(t), [])

    def test_make_schedule_solver_fail(self):
        from unittest.mock import patch
        from ortools.sat.python import cp_model
        with patch('ortools.sat.python.cp_model.CpSolver.Solve') as mock_solve:
            mock_solve.return_value = cp_model.INFEASIBLE
            players = {f"P{i}": MockPlayer() for i in range(4)}
            t = MockTournament(players, [], 0)
            self.assertEqual(make_schedule(t), [])

if __name__ == '__main__':
    unittest.main()
