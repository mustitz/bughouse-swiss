from ortools.sat.python import cp_model
from itertools import combinations as pairs
import random

def deny_same_partner(p1, p2, stats, groups):
    return 1 if p2 in stats[p1].partners else 0

def deny_same_opp(p1, p2, stats, groups):
    return stats[p1].opps.count(p2)

def pts_mismatch(p1, p2, stats, groups):
    return abs(stats[p1].points - stats[p2].points)

def team_same_points_pattern(p1, p2, stats, groups):
    s1, s2 = stats[p1], stats[p2]
    if s1.points != s2.points:
        return 0
    group = groups[s1.points]
    n, d = len(group), abs(group.index(p1) - group.index(p2))
    return abs(d - n / 2.0)

def opp_same_points_pattern(p1, p2, stats, groups):
    s1, s2 = stats[p1], stats[p2]
    if s1.points != s2.points:
        return 0
    group = groups[s1.points]
    n, d = len(group), abs(group.index(p1) - group.index(p2))
    return min(abs(d - n / 4.0), abs(d - 3.0 * n / 4.0))

team_fines = [
    (1000000, deny_same_partner),
    (   1000, pts_mismatch),
    (      1, team_same_points_pattern),
]

opp_fines = [
    (1000, deny_same_opp),
    (1000, pts_mismatch),
    (   1, opp_same_points_pattern),
]

class PlayerStats:
    def __init__(self, srank):
        self.points = 0
        self.bh = 0
        self.qmatches = 0
        self.byes = 0
        self.opps = []
        self.partners = []
        self.srank = srank
        self.crank = 0

def seed(players):
    def get_elo(p):
        if isinstance(p, str):
            return None
        return getattr(p, 'elo', getattr(p, 'ELO', None))

    with_elo, no_elo = [], []
    for k, v in players.items():
        elo = get_elo(v)
        if elo is not None:
            with_elo.append((k, elo))
        else:
            no_elo.append(k)

    with_elo.sort(key=lambda x: x[1], reverse=True)
    random.shuffle(no_elo)
    return [k for k, elo in with_elo] + no_elo

def calc_stats(tournament):
    stats = {k: PlayerStats(i) for i, k in enumerate(seed(tournament.players))}

    for m in tournament.history:
        a1, a2, b1, b2 = [stats[k] for k in m.players]
        va, vb = m.result

        for k in m.players:
            stats[k].qmatches += 1

        a1.points += va
        a1.partners.append(m.players[1])
        a1.opps.extend([m.players[2], m.players[3]])

        a2.points += va
        a2.partners.append(m.players[0])
        a2.opps.extend([m.players[2], m.players[3]])

        b1.points += vb
        b1.partners.append(m.players[3])
        b1.opps.extend([m.players[0], m.players[1]])

        b2.points += vb
        b2.partners.append(m.players[2])
        b2.opps.extend([m.players[0], m.players[1]])

    for k, s in stats.items():
        s.byes = tournament.qrnd - s.qmatches
        s.bh = sum(stats[o].points for o in s.opps)

    ordered = sorted(stats.keys(), key=lambda k: (stats[k].points, stats[k].bh, -stats[k].srank), reverse=True)
    for i, k in enumerate(ordered):
        stats[k].crank = i

    return stats

def choose_squad(stats):
    qplayers = len(stats)
    if qplayers < 4:
        return []
    candidates = sorted(stats.keys(), key=lambda k: (stats[k].byes, stats[k].points, -stats[k].srank))
    num_byes = qplayers % 4
    return candidates[num_byes:]

def make_schedule(tournament):
    stats = calc_stats(tournament)
    squad = choose_squad(stats)
    squad.sort(key=lambda k: stats[k].crank)
    qactive = len(squad)
    if qactive < 4:
        return []

    groups = {}
    for k in squad:
        groups.setdefault(stats[k].points, []).append(k)
    for pts_val in groups:
        groups[pts_val].sort(key=lambda k: stats[k].crank)

    model = cp_model.CpModel()
    is_team, is_opp = {}, {}

    def team(i, j):
        return is_team[min(i, j), max(i, j)]
    def opp(i, j):
        return is_opp[min(i, j), max(i, j)]

    for i, j in pairs(range(qactive), 2):
        is_team[i, j] = model.NewBoolVar(f't_{i}_{j}')
        is_opp[i, j] = model.NewBoolVar(f'o_{i}_{j}')
        model.Add(team(i, j) + opp(i, j) <= 1)

    for i in range(qactive):
        model.AddExactlyOne([team(i, j) for j in range(qactive) if i != j])
        model.Add(sum(opp(i, j) for j in range(qactive) if i != j) == 2)

    for i, j in pairs(range(qactive), 2):
        for k in range(qactive):
            if k == i or k == j:
                continue
            model.Add(opp(i, k) == opp(j, k)).OnlyEnforceIf(team(i, j))

    obj_terms = []
    for i, j in pairs(range(qactive), 2):
        p1, p2 = squad[i], squad[j]
        t_cost = sum(w * f(p1, p2, stats, groups) for w, f in team_fines)
        o_cost = sum(w * f(p1, p2, stats, groups) for w, f in opp_fines)
        obj_terms.append(team(i, j) * int(t_cost))
        obj_terms.append(opp(i, j) * int(o_cost))

    model.Minimize(sum(obj_terms))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 20.0
    status = solver.Solve(model)

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        games, used = [], [False] * qactive
        for i in range(qactive):
            if used[i]:
                continue
            j = next(c for c in range(qactive) if i != c and solver.Value(team(i, c)))
            opps_idx = [c for c in range(qactive) if c != i and c != j and solver.Value(opp(i, c))]
            o1, o2 = opps_idx
            games.append((squad[i], squad[j], squad[o1], squad[o2]))
            used[i] = used[j] = used[o1] = used[o2] = True
        games.sort(key=lambda g: min(stats[p].crank for p in g))
        return games
    return []
