# Is a flip more likely where the game's earlier answers still allow it?

Made by `scripts/s121_swap_show.py --open` from saved rows (no model run). The rules are in that script's header.

- THE CHECK, practice games 100 to 119: unsplit 42.8 (published 42.8); 154 kept pauses, 20 games
- THE CHECK, fresh games: unsplit 46.4 (published 46.4); 142 kept pauses, 20 games
- THE CHECK, the once-read games: unsplit 48.4 (published 48.4); 159 kept pauses, 20 games

**THE CHECK PASSES**

| Group | Score (95% range) | Real animal flips | Sham flips | Kept pauses | Games |
|---|---|---|---|---|---|
| animal fits | 50.0 (37.4 to 63.0) | 40 | 2 | 73 | 45 |
| answer fits | 52.0 (44.5 to 59.3) | 144 | 20 | 240 | 59 |
| allowed | 51.2 (45.0 to 57.3) | 184 | 22 | 313 | 60 |
| ruled out | 38.1 (28.8 to 48.1) | 50 | 3 | 130 | 58 |
| nothing fits | 26.2 (4.8 to 54.8) | 5 | 1 | 12 | 7 |

Allowed less ruled out, game by game: 14.0 (2.8 to 24.5; 58 games with both)

WHAT IS READ: NOT RELIABLE EVEN WHERE ALLOWED; A SMALL DIFFERENCE
