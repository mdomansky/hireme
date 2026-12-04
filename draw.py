#!/usr/bin/env python3
"""Draw a picture on your GitHub contribution graph."""

from __future__ import annotations

import argparse
import calendar
import collections
import datetime
import os
import pathlib
import random
import subprocess
import sys
from dataclasses import dataclass

GRID_ROWS = 7
GRID_COLS = 52
CANVAS_FIRST_COL = 1
CANVAS_LAST_COL = 50
CANVAS_COLS = 50

LEVEL_CHARS = {".": 0, " ": 0, "1": 1, "2": 2, "3": 3, "4": 4, "#": 4}
ALIGNMENTS = ("left", "center", "right")
SEPARATOR = "---"


class ArtError(Exception):
    """A picture file that cannot be used. The message is ready to print."""


class PreflightError(Exception):
    """A reason not to touch the repository. The message is ready to print."""


@dataclass
class Art:
    art_id: str
    name: str
    author: str | None
    align: str
    col: int | None
    row: int | None
    grid: list[list[int]]
    width: int
    height: int


def year_anchor(year: int) -> datetime.date:
    """The Sunday on or before January 1st. That is column 0 of the graph."""
    jan1 = datetime.date(year, 1, 1)
    return jan1 - datetime.timedelta(days=(jan1.weekday() + 1) % 7)


def cell_date(anchor: datetime.date, col: int, row: int) -> datetime.date:
    return anchor + datetime.timedelta(days=7 * col + row)


def _fail(path: pathlib.Path, lineno: int, message: str) -> None:
    where = f"{path.name}:{lineno}" if lineno else path.name
    raise ArtError(f"{where}: {message}")


def _header_int(path, header, lines, key, low, high):
    if key not in header:
        return None
    raw = header[key]
    try:
        value = int(raw)
    except ValueError:
        _fail(path, lines[key], f"`{key}:` must be a whole number, got {raw!r}")
    if not low <= value <= high:
        _fail(path, lines[key], f"`{key}: {value}` is outside {low}-{high}")
    return value


def parse_art(path: pathlib.Path) -> Art:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise ArtError(f"{path.name}: cannot read the file: {exc}") from None
    except UnicodeDecodeError:
        raise ArtError(f"{path.name}: this is not a UTF-8 text file. Save it as "
                       "UTF-8; Notepad calls that `UTF-8`, not `Unicode`.") from None

    lines = text.splitlines()
    separator = None
    for i, line in enumerate(lines):
        if line.strip() == SEPARATOR:
            separator = i
            break
    if separator is None:
        _fail(path, 0, "no `---` separator between the header and the grid")

    header: dict[str, str] = {}
    header_lines: dict[str, int] = {}
    for i, line in enumerate(lines[:separator], start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            _fail(path, i, f"header line is not `key: value`: {stripped!r}")
        key, _, value = stripped.partition(":")
        key = key.strip().lower()
        header[key] = value.strip()
        header_lines[key] = i

    name = header.get("name", "")
    if not name:
        _fail(path, 0, "no `name:` in the header")

    align = header.get("align", "center").lower()
    if align not in ALIGNMENTS:
        _fail(path, header_lines.get("align", 0),
              f"`align: {align}` is not one of {', '.join(ALIGNMENTS)}")

    body = [line.rstrip() for line in lines[separator + 1:]]
    while body and not body[-1]:
        body.pop()
    if not body:
        _fail(path, separator + 1, "the grid is empty")
    if len(body) > GRID_ROWS:
        _fail(path, separator + 1 + GRID_ROWS,
              f"the grid is {len(body)} rows tall, the maximum is {GRID_ROWS}")

    rows: list[list[int]] = []
    for i, line in enumerate(body, start=separator + 2):
        row = []
        for position, char in enumerate(line, start=1):
            if char not in LEVEL_CHARS:
                _fail(path, i, f"unknown character {char!r} at position {position}; "
                               "use . or space for empty, 1 2 3 4 for levels, # for 4")
            row.append(LEVEL_CHARS[char])
        rows.append(row)

    width = max(len(row) for row in rows)
    if width == 0:
        _fail(path, separator + 1, "the grid is empty")
    if width > CANVAS_COLS:
        _fail(path, separator + 2,
              f"the grid is {width} cells wide, the maximum is {CANVAS_COLS}")
    grid = [row + [0] * (width - len(row)) for row in rows]
    height = len(grid)

    col = _header_int(path, header, header_lines, "col", CANVAS_FIRST_COL, CANVAS_LAST_COL)
    row_key = _header_int(path, header, header_lines, "row", 0, GRID_ROWS - 1)
    if col is not None and col + width > CANVAS_LAST_COL + 1:
        _fail(path, header_lines["col"],
              f"a {width} cell wide picture at `col: {col}` runs past column "
              f"{CANVAS_LAST_COL}")
    if row_key is not None and row_key + height > GRID_ROWS:
        _fail(path, header_lines["row"],
              f"a {height} row tall picture at `row: {row_key}` runs past row "
              f"{GRID_ROWS - 1}")

    return Art(
        art_id=path.stem,
        name=name,
        author=header.get("author") or None,
        align=align,
        col=col,
        row=row_key,
        grid=grid,
        width=width,
        height=height,
    )


def place(art: Art) -> tuple[int, int]:
    """Where the picture sits on the 52x7 grid: (leftmost column, topmost row)."""
    if art.col is not None:
        left = art.col
    elif art.align == "left":
        left = CANVAS_FIRST_COL
    elif art.align == "right":
        left = CANVAS_LAST_COL + 1 - art.width
    else:
        left = CANVAS_FIRST_COL + (CANVAS_COLS - art.width) // 2
    top = art.row if art.row is not None else (GRID_ROWS - art.height) // 2
    return left, top


def painted_cells(art: Art) -> list[tuple[int, int, int]]:
    """Cells with a level above zero, in grid coordinates."""
    left, top = place(art)
    return [
        (left + x, top + y, level)
        for y, row in enumerate(art.grid)
        for x, level in enumerate(row)
        if level > 0
    ]


# Level 0 is the empty grey, 1..4 go from pale to full green.
LEVEL_COLORS = (238, 22, 29, 35, 41)
LEVEL_PLAIN = (".", "1", "2", "3", "4")
ROW_LABELS = ("", "Mon", "", "Wed", "", "Fri", "")
GUTTER = 4
REPO_ROOT = pathlib.Path(__file__).resolve().parent
ART_DIR = REPO_ROOT / "art"


def load_arts(art_dir: pathlib.Path) -> list[Art]:
    if not art_dir.is_dir():
        raise ArtError(f"{art_dir}: no art directory here. "
                       "It should sit next to draw.py, in the repository you cloned.")
    files = sorted(art_dir.glob("*.art"))
    if not files:
        raise ArtError(f"{art_dir}: no .art files here. "
                       "See the art file format section of README.md.")
    return [parse_art(f) for f in files]


def use_color(no_color_flag: bool) -> bool:
    if no_color_flag or os.environ.get("NO_COLOR"):
        return False
    return sys.stdout.isatty()


def _cell(level: int, color: bool) -> str:
    if color:
        return f"\x1b[48;5;{LEVEL_COLORS[level]}m  \x1b[0m"
    return LEVEL_PLAIN[level] + " "


def _month_header(anchor: datetime.date) -> str:
    slots = [" "] * (GRID_COLS * 2)
    previous_month = None
    pending_month = None
    labelled_at = -GRID_COLS
    for col in range(GRID_COLS):
        month = cell_date(anchor, col, 0).month
        if month != previous_month:
            previous_month = month
            pending_month = month
        # A month whose first column sits too close to the previous label waits
        # for the next column that has room, rather than losing its label.
        if pending_month == month and col - labelled_at >= 3:
            for offset, char in enumerate(calendar.month_abbr[month]):
                slots[col * 2 + offset] = char
            labelled_at = col
            pending_month = None
    return " " * GUTTER + "".join(slots).rstrip()


def render(art: Art, year: int, commits_per_level: int, color: bool) -> str:
    anchor = year_anchor(year)
    cells = painted_cells(art)
    levels = [[0] * GRID_COLS for _ in range(GRID_ROWS)]
    for col, row, level in cells:
        levels[row][col] = level

    lines = [_month_header(anchor)]
    for row in range(GRID_ROWS):
        label = ROW_LABELS[row].ljust(GUTTER)
        lines.append(label + "".join(_cell(levels[row][col], color)
                                     for col in range(GRID_COLS)))

    commits = sum(level * commits_per_level for _, _, level in cells)
    dates = [cell_date(anchor, col, row) for col, row, _ in cells]
    lines.append("")
    lines.append(f'Year {year}, art "{art.name}"')
    lines.append(f"Painted {len(cells)} cells, {commits} commits "
                 f"({commits_per_level} per level)")
    if dates:
        lines.append(f"Dates {min(dates)} .. {max(dates)}")
    return "\n".join(lines)


TODAY = datetime.date.today()
REPO_URL = "https://github.com/mdomansky/hireme"
MARKER_FILE = "random.txt"
# Above this a level 4 day would run past midnight into the next cell.
MAX_COMMITS_PER_LEVEL = 100
PUSH_HINT = "git push origin {branch}"
# GitHub seems to credit only the newest ~1000 commits of one push, so a bigger
# batch of new commits is published in several pushes of at most this many.
PUSH_LIMIT = 900
# A busy year needs a lot of commits a day to match its darkest cell. Past this
# the picture is not worth drawing there; pick another year.
MAX_DAILY_COMMITS = 50


def git(*args: str, env: dict[str, str] | None = None) -> str:
    result = subprocess.run(["git", *args], cwd=REPO_ROOT, env=env,
                            capture_output=True, text=True)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise PreflightError(f"git {' '.join(args)} failed: {detail}")
    return result.stdout.strip()


def default_branch() -> str | None:
    """The branch GitHub counts, or None when it cannot be worked out."""
    prefix = "refs/remotes/origin/"
    try:
        ref = git("symbolic-ref", prefix + "HEAD")
        if ref.startswith(prefix):
            return ref[len(prefix):]
    except PreflightError:
        pass
    try:
        return git("config", "--get", "init.defaultBranch") or None
    except PreflightError:
        return None


def current_branch() -> str:
    return git("rev-parse", "--abbrev-ref", "HEAD")


def commit_days(year: int, email: str | None = None) -> collections.Counter:
    """Commits per day in `year`. Dates are filtered here, not with --since:
    git stops walking at the first commit that is too old, and a history that
    was drawn out of order has old commits above newer ones."""
    args = ["log", "HEAD", "--format=%ad", "--date=short"]
    if email:
        args += ["--fixed-strings", f"--author={email}"]
    try:
        dates = git(*args).split()
    except PreflightError:
        return collections.Counter()
    return collections.Counter(d for d in dates if d.startswith(f"{year}-"))


def commits_in_year(year: int) -> int:
    return sum(commit_days(year).values())


def busiest_day(year: int) -> int:
    """Most commits the configured git user made on one day of the year, here."""
    try:
        email = git("config", "user.email") or None
    except PreflightError:
        email = None
    return max(commit_days(year, email).values(), default=0)


def pick_commits_per_level(year: int) -> tuple[int, int]:
    """Commits per level that keep level 4 as dark as the user's busiest day.

    GitHub shades a cell against the busiest day of the year, so one commit per
    level is plenty in a quiet year and invisible in a busy one.
    """
    busiest = busiest_day(year)
    per_level = max(1, min(MAX_COMMITS_PER_LEVEL, -(-busiest // 4)))
    return per_level, busiest


def push_commands(start: str | None, branch: str) -> list[str]:
    """Pushes that publish everything after `start`, PUSH_LIMIT commits at a time."""
    span = f"{start}..HEAD" if start else "HEAD"
    revs = git("rev-list", "--reverse", span).split()
    steps = revs[PUSH_LIMIT - 1::PUSH_LIMIT]
    if steps and steps[-1] == revs[-1]:
        steps.pop()
    commands = [f"git push origin {rev}:refs/heads/{branch}" for rev in steps]
    commands.append(PUSH_HINT.format(branch=branch))
    return commands


def preflight() -> str:
    """Refuse to work unless this is a clean checkout of the default branch."""
    try:
        git("rev-parse", "--git-dir")
    except PreflightError:
        raise PreflightError(
            f"{REPO_ROOT} is not a git repository. draw.py and art/ have to "
            "sit inside the repository you want the commits in; see README.md."
        ) from None

    dirty = git("status", "--porcelain")
    if dirty:
        listed = "\n  ".join(dirty.splitlines()[:5])
        raise PreflightError(
            "the working tree has uncommitted changes, so a few thousand "
            "commits would bury them:\n  " + listed +
            "\nCommit or stash them first.")

    branch, default = current_branch(), default_branch()
    if default is None:
        print(f"Warning: cannot work out this repository's default branch. "
              f"GitHub only counts commits on it, so make sure {branch!r} is "
              f"the default on GitHub before you push.", file=sys.stderr)
    elif branch != default:
        raise PreflightError(
            f"you are on branch {branch!r}, but GitHub only counts commits on "
            f"the default branch ({default!r}) towards the contribution graph. "
            f"Drawing here would be invisible.\nSwitch yourself and run again:"
            f"\n  git checkout {default}")
    return branch


def commit_message(art: Art, year: int) -> str:
    return (f"hire me\n\nGenerated by {REPO_URL}\n"
            f"Art: {art.name}, year {year}.\n")


def make_commits(art: Art, year: int, commits_per_level: int) -> int:
    anchor = year_anchor(year)
    cells = sorted(painted_cells(art),
                   key=lambda cell: cell_date(anchor, cell[0], cell[1]))
    message = commit_message(art, year)
    marker = REPO_ROOT / MARKER_FILE
    total = sum(level * commits_per_level for _, _, level in cells)
    done = 0
    for col, row, level in cells:
        day = cell_date(anchor, col, row)
        noon = datetime.datetime(day.year, day.month, day.day, 12, 0, 0,
                                 tzinfo=datetime.timezone.utc)
        for index in range(level * commits_per_level):
            stamp = (noon + datetime.timedelta(seconds=index)).isoformat()
            env = dict(os.environ,
                       GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
            marker.write_text(f"{random.randint(0, 2 ** 31)} {done}\n",
                              encoding="utf-8")
            try:
                git("add", MARKER_FILE)
                # Auto gc would repack in the background while thousands of
                # commits are still being written, and can lose objects.
                git("-c", "gc.auto=0", "-c", "maintenance.auto=false",
                    "commit", "-q", "-m", message, env=env)
            except PreflightError as error:
                raise PreflightError(
                    f"{error}\nStopped after {done} commits of {total}. "
                    "They are already in your history.") from None
            done += 1
            if done % 25 == 0 or done == total:
                print(f"\r  {done}/{total} commits", end="", file=sys.stderr,
                      flush=True)
    if total:
        print(file=sys.stderr)
    return done


def ask(question: str, parse, default=None):
    """Keep asking until the answer parses. On end of input, take the default."""
    while True:
        try:
            raw = input(question).strip()
        except EOFError:
            if default is None:
                raise
            print(file=sys.stderr)
            return default
        if not raw and default is not None:
            return default
        try:
            return parse(raw)
        except ValueError as error:
            print(f"  {error}")


def _year(raw: str) -> int:
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"{raw!r} is not a year") from None
    if not 1970 <= value <= 2100:
        raise ValueError(f"{value} is outside 1970-2100")
    return value


def _choice(arts: list[Art]):
    def parse(raw: str) -> Art:
        try:
            index = int(raw)
        except ValueError:
            raise ValueError(f"{raw!r} is not a number") from None
        if not 1 <= index <= len(arts):
            raise ValueError(f"pick a number between 1 and {len(arts)}")
        return arts[index - 1]
    return parse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Draw a picture on your GitHub contribution graph.")
    parser.add_argument("--year", type=int,
                        help="year to draw in (default: this year)")
    parser.add_argument("--art", metavar="ID",
                        help="picture id, as shown by --list")
    parser.add_argument("--list", action="store_true",
                        help="list the available pictures and exit")
    parser.add_argument("--dry-run", action="store_true",
                        help="show the preview and exit, touching nothing")
    parser.add_argument("--commits-per-level", type=int, default=None, metavar="N",
                        help="commits per level, so level 4 is 4*N commits "
                             "(default: worked out from your busiest day of "
                             "that year, at least 1)")
    parser.add_argument("--yes", action="store_true",
                        help="skip the confirmation question")
    parser.add_argument("--no-color", action="store_true",
                        help="draw the preview with characters instead of colors")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.commits_per_level is not None and not (
            1 <= args.commits_per_level <= MAX_COMMITS_PER_LEVEL):
        print(f"--commits-per-level is {args.commits_per_level}; pass 1 to "
              f"{MAX_COMMITS_PER_LEVEL}. Below 1 nothing would be drawn, above "
              f"{MAX_COMMITS_PER_LEVEL} a day's commits would spill into the "
              "next day and paint a cell you did not ask for.", file=sys.stderr)
        return 2

    if args.year is not None:
        try:
            _year(str(args.year))
        except ValueError as error:
            print(f"--year {args.year}: {error}", file=sys.stderr)
            return 2

    try:
        arts = load_arts(ART_DIR)
    except ArtError as error:
        print(error, file=sys.stderr)
        return 2

    if args.list:
        for art in arts:
            print(f"{art.art_id:<10} {art.name}")
        return 0

    by_id = {art.art_id: art for art in arts}
    if args.art is not None and args.art not in by_id:
        print(f"unknown art {args.art!r}. Known: {', '.join(by_id)}",
              file=sys.stderr)
        return 2

    try:
        year = args.year if args.year is not None else ask(
            "Year to draw in [%d]: " % TODAY.year, _year, default=TODAY.year)
        if args.art is not None:
            art = by_id[args.art]
        else:
            print("Pictures:")
            for index, candidate in enumerate(arts, start=1):
                print(f"  {index}. {candidate.name} ({candidate.art_id})")
            art = ask(f"Pick one [1-{len(arts)}]: ", _choice(arts))
    except EOFError:
        print("no picture chosen; pass --art, or see --list", file=sys.stderr)
        return 2

    per_level = args.commits_per_level
    if per_level is None:
        per_level, busiest = pick_commits_per_level(year)
        if 4 * per_level > MAX_DAILY_COMMITS:
            print(f"{year} does not suit a picture: your busiest day there has "
                  f"{busiest} commits, so the darkest cell would need "
                  f"{4 * per_level} commits a day, more than the "
                  f"{MAX_DAILY_COMMITS} this script allows. Pick another "
                  f"year, or pass --commits-per-level yourself.",
                  file=sys.stderr)
            return 2
        print(f"Using {per_level} commits per level: your busiest day in "
              f"{year} has {busiest} commits here.", file=sys.stderr)

    preview = render(art, year, per_level, use_color(args.no_color))
    if args.dry_run:
        print(preview)
        return 0

    try:
        branch = preflight()
    except PreflightError as error:
        print(error, file=sys.stderr)
        return 2

    print(preview)
    print(f"Repository {REPO_ROOT}, branch {branch}")
    existing = commits_in_year(year)
    if existing:
        print(f"Careful: {year} already has {existing} commits here, and the "
              "new ones land on top of them.")

    if not args.yes:
        try:
            answer = input("Create these commits? [y/N]: ").strip().lower()
        except EOFError:
            answer = ""
        if answer not in ("y", "yes"):
            print("Nothing was committed.")
            return 0

    try:
        start = git("rev-parse", "--verify", "-q", "HEAD")
    except PreflightError:
        start = None
    try:
        created = make_commits(art, year, per_level)
    except PreflightError as error:
        print(error, file=sys.stderr)
        return 1

    commands = push_commands(start, branch)
    if len(commands) > 1:
        print(f"Created {created} commits. Nothing was pushed. That is too many "
              f"for one push, so publish them in order, one command at a time:")
    else:
        print(f"Created {created} commits. Nothing was pushed. To publish them:")
    for command in commands:
        print(f"  {command}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
