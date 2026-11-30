# Contribution graph art

Draw a picture on your GitHub contribution graph. Run one command, pick a year,
pick a picture, look at the preview in your terminal, confirm. The script writes
the commits that make the picture show up.

<img src="hireme.jpeg" alt="hire me on a contribution graph"/>

Seven pictures ship with it: the text **hire me**, the Chrome dino, Mario, a
piano, Pac-Man, Snake and Pong, listed below. Adding your own is one text
file — see [Art file format](#art-file-format).

## Requirements

Git and Python 3. Nothing to install, no dependencies, no configuration.

## Which repository do the commits go into

Into the one `draw.py` sits in. Not the directory you run it from — the script
finds its own repository, and `--dry-run` prints the path above the confirmation
question so you can check before anything is written.

Two things decide whether the picture actually shows up on a graph:

1. **The repository must be standalone, not a fork.** GitHub does not count
   commits made in a fork towards anyone's contribution graph.
2. **The commit email must be verified on the account you want the graph on.**
   Check with `git config user.email` and compare against your
   [GitHub email settings](https://github.com/settings/emails). A repository can
   hold commits from several addresses, and only the matching ones count.

If this is already your own repository, set the email and skip to Quick start:

```bash
git config user.email you@example.com   # this repository only
```

### Starting from someone else's copy

You cannot commit to a repository you do not own, and forking will not help for
the reason above. Make your own instead:

1. Create a new empty repository on GitHub. Do not press Fork, and do not add a
   README — you want it empty.

2. Copy this project into it, without its history:

   ```bash
   git clone https://github.com/mdomansky/hireme.git mygraph
   cd mygraph
   rm -rf .git
   git init -b main
   git add -A
   git commit -m "start"
   git remote add origin git@github.com:YOUR-NAME/YOUR-REPO.git
   git push -u origin main
   ```

   Dropping the old `.git` matters twice over: it makes the repository
   standalone instead of a fork, and it throws away the commits that drew
   *hire me* on someone else's graph in 2025 and 2026.

3. Set the commit email and check it against your GitHub account:

   ```bash
   git config user.email you@example.com
   git config user.email
   ```

## Quick start

```bash
python3 draw.py
```

It asks two questions, shows you the result, and asks once more before writing
anything:

```
Year to draw in [2026]: 2020
Pictures:
  1. Chrome Dino (dino)
  2. hire me (hireme)
  3. Mario (mario)
  4. Pac-Man (pacman)
  5. Piano (piano)
  6. Pong (pong)
  7. Snake (snake)
Pick one [1-7]: 3

    Dec   Jan   Feb   Mar       Apr     May       Jun     Jul     Aug       Sep     Oct     Nov       Dec
    . . . . . . . . . . 4 4 4 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 
Mon . . . . . . . . . 4 4 4 4 4 . . . . . 4 4 4 . . . . . . . . . . . . . . . . . 4 4 4 . . . . . . . . . . 
    . . . . . . . . . . 1 1 1 . . . . . . 4 1 4 . . . . . . . . . . . . . . . . . 4 1 4 . . . . . . . . . . 
Wed . . . . . . . . . 1 4 4 4 1 . . . . . 4 4 4 . . . . . . . . . . 4 4 4 4 . . . 4 4 4 . . . . . . . . . . 
    . . . . . . . . . 1 3 3 3 1 . . . . . . . . . . . . 4 4 4 . . . . 4 4 . . . . . . . . . . . . . . . . . 
Fri . . . . . . . . . 4 4 . 4 4 . . . . . . . . . . . . 4 . 4 . . . . 4 4 . . . . . . . . . . . . . . . . . 
    . . . . . . . . 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 . . . . . . . . . 

Year 2020, art "Mario"
Painted 91 cells, 1145 commits (5 per level)
Dates 2020-02-29 .. 2020-10-24
Repository /home/you/mygraph, branch main
Create these commits? [y/N]: y
  1145/1145 commits
Created 1145 commits. Nothing was pushed. To publish them:
  git push origin main
```

The preview above is the `--no-color` one so the levels are visible. In a
terminal you get green squares in GitHub's own shades.

Nothing is pushed for you. Look at the result, then push yourself.

## The pictures

Seven ship with the project. The block under each one is the file in `art/`, so this is literally what you get.

### Chrome Dino

`--art dino` — 42x7, 94 cells, 1235 commits at the default setting.

```
......444.................................
......414.................................
......4444............4................4..
4.....444......4.....444.....4...4....444.
4444444.......444.....4.....444.444....4..
..44.44........4......4......4...4.....4..
111111111111111111111111111111111111111111
```

### hire me

`--art hireme` — 27x5, 64 cells, 1280 commits at the default setting.

```
4..4.4.444..444...4...4.444
4..4.4.4..4.4.....44.44.4..
4444.4.444..444...4.4.4.444
4..4.4.4.4..4.....4...4.4..
4..4.4.4..4.444...4...4.444
```

### Mario

`--art mario` — 35x7, 91 cells, 1145 commits at the default setting.

```
..444..............................
.44444.....444.................444.
..111......414.................414.
.14441.....444..........4444...444.
.13331............444....44........
.44.44............4.4....44........
11111111111111111111111111111111111
```

### Pac-Man

`--art pacman` — 40x7, 95 cells, 1735 commits at the default setting.

```
..444...................................
.44444................444....444....444.
4444.................41414..41414..41414
444......1.1.1.1.1...44444..44444..44444
4444.................44444..44444..44444
.44444...............4.4.4..4.4.4..4.4.4
..444...................................
```

### Piano

`--art piano` — 36x7, 252 cells, 2160 commits at the default setting.

```
141411414141141411414141141411414141
141411414141141411414141141411414141
141411414141141411414141141411414141
141411414141141411414141141411414141
111111111111111111111111111111111111
111111111111111111111111111111111111
111111111111111111111111111111111111
```

### Pong

`--art pong` — 30x7, 25 cells, 425 commits at the default setting.

```
..............1...............
.44...........1...............
.44........................44.
.44...........1.....44.....44.
.44...........1.....44.....44.
...........................44.
..............1...............
```

### Snake

`--art snake` — 31x5, 78 cells, 800 commits at the default setting.

```
2222222222222222222222222222222
..............................2
....222222222222222222222222222
....2..........................
....22222222222222224.....4....
```

## Options

Every question can be answered on the command line instead.

| Option | What it does |
|---|---|
| `--year YEAR` | Year to draw in. Default: this year |
| `--art ID` | Picture id, the first column of `--list` |
| `--list` | List the pictures and exit |
| `--dry-run` | Show the preview and exit. Touches nothing, needs no git |
| `--commits-per-level N` | Commits for one level. Default 5, so a level 4 cell gets 20 commits |
| `--yes` | Skip the confirmation question |
| `--no-color` | Draw the preview with characters instead of colours |

```bash
python3 draw.py --list
python3 draw.py --year 2024 --art dino --dry-run
python3 draw.py --year 2024 --art dino --yes
```

`--dry-run` is the emulator. Use it while you are drawing something of your own.

## How the graph works

The graph is 7 rows and 52 columns. Rows are days of the week, Sunday on top and
Saturday at the bottom. Columns are weeks, left to right.

Different years start on different weekdays, but the grid always looks the same,
because column 0 is anchored to the **Sunday on or before January 1st**. So the
very first cell of the grid is somewhere between December 26th of the previous
year and January 1st, depending on the year.

**The canvas is columns 1 to 50, 50 wide.** The first and last weeks are never
painted. They show up on the neighbouring years' graphs too, and a picture
bleeding into them would collide with whatever you draw there. Leaving them
alone also means every cell of the canvas is guaranteed to fall inside the year:
column 1 starts on January 2nd at the earliest, column 50 ends on December 23rd
at the latest.

Each cell has a level from 0 to 4, which is how dark the green is. The script
turns a level into commits:

```
commits = level * commits_per_level
```

With the default of 5 that is 0, 5, 10, 15 or 20 commits on a day. Level 4 sets
the maximum for the year, and GitHub shades everything else relative to it.

All commits for one day are dated `12:00:00+00:00` plus one second each, so no
commit can drift into the day before or after.

How long it takes: measured at about 80 ms per commit, because the script runs a
plain `git commit` for each one. That is under two minutes for *hire me* (1280
commits), about three for the piano (2160), and ten or so for a picture filling
the whole canvas. It prints a running count, so you can watch it work. Your own
repository will be slower than a fresh one if you have commit hooks.

Dates in the future are drawn like any other. The default year is the current
one, so part of the picture is normally still ahead of today.

## Art file format

Every picture is a plain text file in `art/`, with the `.art` extension, UTF-8,
LF line endings. The file name without the extension is the picture's id — that
is what you pass to `--art`.

You can open the file and see the picture. That is the whole point of the format.

### Example

`art/mario.art`:

```
# Mario, a question block, a goomba and a pipe.
# 4 is Mario's cap, shirt and shoes and the scenery, 3 the overalls,
# 1 the face, the block's mark and the ground line.
name: Mario
author: mdomansky
align: center
---
..444..............................
.44444.....444.................444.
..111......414.................414.
.14441.....444..........4444...444.
.13331............444....44........
.44.44............4.4....44........
11111111111111111111111111111111111
```

A file has three parts: a header, a `---` separator line, and the grid.

### Header

Lines of `key: value`, one per line. Blank lines and lines starting with `#` are
ignored.

| Key | Required | Default | Meaning |
|---|---|---|---|
| `name` | yes | — | Human readable name, shown in the picker |
| `author` | no | — | Free text, not used by the script |
| `align` | no | `center` | `left`, `center` or `right` — horizontal placement |
| `col` | no | — | Leftmost column, `1`–`50`. Overrides `align` |
| `row` | no | — | Topmost row, `0`–`6`. Default is vertically centred |

### Separator

A line of exactly three dashes: `---`. Everything after it is the grid, and `#`
no longer starts a comment there.

### Grid

Up to 7 lines, one character per cell. The character is the colour of the cell —
how dark the green is, which is how many commits that day gets.

| Character | Level | Meaning |
|---|---|---|
| `.` or space | 0 | No commits, empty cell |
| `1` | 1 | Lightest green |
| `2` | 2 | |
| `3` | 3 | |
| `4` | 4 | Darkest green, the most commits |
| `#` | 4 | Same as `4`, easier to type for solid shapes |

Rules:

- Lines may have different lengths. Short lines are padded with level 0 on the
  right.
- The picture's width is the length of its longest line. Maximum 50.
- The picture's height is the number of lines. Maximum 7.
- Blank lines at the end are dropped. A blank line in the middle is a row of
  zeroes.
- When centring leaves an odd remainder, the picture shifts left and up.

## Draw your own picture

1. Copy an existing file to start from:

   ```bash
   cp art/mario.art art/rocket.art
   ```

2. Edit the header. `name:` is the only one you have to set.

3. Draw in the grid. Seven lines at most, fifty characters at most. Use `.` for
   empty and `4` for solid; reach for `1`, `2` and `3` when a shape needs shading
   to read, the way Mario's face and overalls do.

4. Look at it:

   ```bash
   python3 draw.py --art rocket --dry-run
   ```

   The id is the file name without `.art`. Go back to step 3 until it reads the
   way you want. Seven rows is not much, so start from the silhouette and only
   then add shading.

5. When you like it, draw it for real:

   ```bash
   python3 draw.py --year 2024 --art rocket
   ```

## When it refuses

A broken picture file is named along with the line number:

| Message | What happened |
|---|---|
| `no name: in the header` | Add a `name:` line |
| `no --- separator` | The grid has to come after a `---` line |
| `the grid is empty` | Nothing after the separator |
| `unknown character 'Z' at position 2` | Only `.`, space, `1`–`4` and `#` are cells |
| `the grid is N cells wide, the maximum is 50` | Too wide for the canvas |
| `the grid is N rows tall, the maximum is 7` | The graph is seven days high |
| `col: 60 is outside 1-50` | `col`, `row` or `align` is out of range |
| `a 10 cell wide picture at col: 48 runs past column 50` | It fits on its own, but not where you put it |

And three reasons it will not touch git at all:

| Message | What to do |
|---|---|
| `... is not a git repository` | `draw.py` and `art/` have to sit inside the repository you want the commits in |
| `the working tree has uncommitted changes` | Commit or stash them. Thousands of commits would bury them |
| `you are on branch 'x', but GitHub only counts commits on the default branch` | Run the `git checkout` line it prints, then try again |

The script never switches branches and never pushes. Both are yours to do.
