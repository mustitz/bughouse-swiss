# Bughouse Swiss Scheduler

Organizing Bughouse (Crazyhouse) chess tournaments in clubs can be challenging when players do not have fixed partners.
Without a smart pairing system, you often end up with unbalanced matches where skill levels vary too much.
This project provides a professional Swiss-style scheduler specifically designed for Bughouse.
It ensures that every table has a competitive matchup by dynamically balancing teams.

## Key Features

- **Graph-Based Model**: Powered by Google OR-Tools to eliminate table symmetry and find mathematically optimal pairings.
- **Fair Pairing Pattern**: Implements a "Strong + Weak" partnership logic within score groups to keep teams balanced.
- **Swiss Integrity**: Standings are calculated using points and Buchholz tie-breaks, derived entirely from match history.
- **Built-in Simulator**: A tool to verify tournament dynamics using ELO-based match results.

## Getting Started

### Requirements
- Python 3.10+
- `ortools`

### Running Simulation
To see the engine in action with 16 players and 5 rounds:
```bash
python3 simulation.py 16 5
```

## Web Interface (Stateless GUI)

The project now includes a modern, stateless web interface for managing tournaments.
- **Stateless Backend**: The FastAPI server acts as a pure calculator. It does not store data on disk, making it lightweight and easy to deploy.
- **Client-Side Storage**: The entire tournament state (players, history, ELO) is managed in the browser.
- **Save/Load**: Export and import tournament data as JSON files directly from the UI.
- **Vanilla Frontend**: Built with standard HTML5, CSS3, and JavaScript (no heavy frameworks required).

### Running the Web GUI
1. Install dependencies:
   ```bash
   pip install fastapi uvicorn ortools
   ```
2. Start the server:
   ```bash
   python3 app.py
   ```
3. Open your browser at `http://127.0.0.1:8000`.

## Quality Assurance
The core scheduling logic is verified with 100% test coverage.
```bash
python3 -m unittest test_schedule.py
```

## Simulation Walkthrough

Below is an analysis of a 17-player tournament simulation.
The engine successfully handles the odd number of players using BYEs and maintains balanced tables.

### Round 1: Initial Seeding

```
P01+P09 vs P05+P13 : 2-0
P02+P10 vs P06+P14 : 2-0
P03+P11 vs P07+P15 : 2-1
P04+P12 vs P08+P16 : 2-1
BYE: P17

  #  Name    ELO   Pts  TB
==========================
  1. P03     1570    2   2
  2. P04     1557    2   2
  3. P11     1336    2   2
  4. P12     1246    2   2
  5. P01     1733    2   0
  6. P02     1602    2   0
  7. P09     1362    2   0
  8. P10     1351    2   0
  9. P07     1462    1   4
 10. P08     1371    1   4
 11. P15     1237    1   4
 12. P16     1235    1   4
 13. P05     1534    0   4
 14. P06     1475    0   4
 15. P13     1243    0   4
 16. P14     1239    0   4
 17. P17     1206    0   0
```

The engine seeds players by their initial ELO rating.
Teams are formed by pairing the strongest players with those in the middle of the pack (e.g., P01+P09).
This prevents "super-teams" from forming in the early stages and ensures all games are competitive.
Players like P17 receive a BYE according to the Swiss priority (lowest rank/points).

### Round 2: Battle of Winners

```
P03+P01 vs P11+P09 : 2-0
P04+P02 vs P12+P10 : 2-0
P07+P16 vs P08+P15 : 2-1
P05+P06 vs P13+P17 : 2-0
BYE: P14

  #  Name    ELO   Pts  TB
==========================
  1. P03     1570    4   9
  2. P04     1557    4   9
  3. P01     1733    4   6
  4. P02     1602    4   6
  5. P07     1462    3  10
  6. P16     1235    3  10
  7. P11     1336    2  13
  8. P12     1246    2  13
  9. P08     1371    2  12
 10. P15     1237    2  12
 11. P09     1362    2  10
 12. P10     1351    2  10
 13. P05     1534    2   6
 14. P06     1475    2   6
 15. P13     1243    0  10
 16. P14     1239    0   6
 17. P17     1206    0   4
```

Winners from Round 1 (2 points) are grouped together.
Within the 2-point group, the engine again applies the Strong+Weak pattern (e.g., P03+P01 vs P11+P09).
This tests whether the leaders can maintain their position when paired with different partners.

### Round 3: Defining the Leaders

```
P03+P02 vs P04+P01 : 0-2
P07+P06 vs P16+P12 : 2-0
P11+P10 vs P08+P05 : 0-2
P15+P14 vs P09+P17 : 0-2
BYE: P13

  #  Name    ELO   Pts  TB
==========================
  1. P04     1557    6  19
  2. P01     1733    6  18
  3. P07     1462    5  17
  4. P03     1570    4  25
  5. P02     1602    4  20
  6. P08     1371    4  20
  7. P05     1534    4  16
  8. P09     1362    4  16
  9. P06     1475    4  13
 10. P16     1235    3  23
 11. P12     1246    2  26
 12. P11     1336    2  25
 13. P10     1351    2  22
 14. P15     1237    2  20
 15. P17     1206    2  10
 16. P13     1243    0  18
 17. P14     1239    0  12
```

The top table features players with 4 points (P03, P02, P04, P01).
Matches become significantly tighter as the "Strong + Weak" logic now operates within a high-skill pool.
Notice how P04+P01 wins, creating a gap in the standings.

### Round 4: High-Stakes Pairing

```
P04+P07 vs P01+P06 : 1-2
P03+P05 vs P02+P08 : 1-2
P09+P10 vs P16+P11 : 1-2
P12+P13 vs P17+P14 : 2-0
BYE: P15

  #  Name    ELO   Pts  TB
==========================
  1. P01     1733    8  40
  2. P04     1557    7  43
  3. P07     1462    6  40
  4. P08     1371    6  39
  5. P02     1602    6  38
  6. P06     1475    6  35
  7. P03     1570    5  44
  8. P16     1235    5  39
  9. P05     1534    5  36
 10. P09     1362    5  31
 11. P11     1336    4  40
 12. P12     1246    4  38
 13. P10     1351    3  39
 14. P15     1237    2  27
 15. P13     1243    2  26
 16. P17     1206    2  19
 17. P14     1239    0  22
```

The scheduler continues to minimize point mismatches between teams.
At the top, P01 (8 pts) and P04 (7 pts) are pitted against each other to decide the potential tournament winner.
Secondary tables consist of players fighting to enter the top 3.

### Round 5: Final Standings

```
P01+P08 vs P04+P06 : 0-2
P07+P02 vs P16+P09 : 2-0
P03+P12 vs P05+P11 : 0-2
P15+P17 vs P13+P14 : 0-2
BYE: P10

  #  Name    ELO   Pts  TB
==========================
  1. P04     1557    9  61
  2. P01     1733    8  69
  3. P06     1475    8  57
  4. P02     1602    8  56
  5. P07     1462    8  54
  6. P05     1534    7  51
  7. P08     1371    6  64
  8. P11     1336    6  53
  9. P03     1570    5  65
 10. P16     1235    5  61
 11. P09     1362    5  55
 12. P12     1246    4  61
 13. P13     1243    4  36
 14. P10     1351    3  51
 15. P15     1237    2  37
 16. P17     1206    2  33
 17. P14     1239    2  30
```

In the final round, the engine ensures that the most worthy opponents meet.
P04 secures the 1st place with 9 points.
The Buchholz tie-break (TB) effectively separates players with equal points, reflecting the strength of their opposition throughout the event.
