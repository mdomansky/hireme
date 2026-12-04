# Contribution graph art

Draw a picture on your GitHub contribution graph. Run one command, pick a year
and a picture, check the preview, confirm. The script makes the commits.

<img src="images/hireme.jpeg" alt="hire me on a contribution graph"/>

<table>
  <tr>
    <td><img src="images/pacman.png" alt="Pac-Man on a contribution graph"/></td>
    <td><img src="images/mario.png" alt="Mario on a contribution graph"/></td>
    <td><img src="images/dino.png" alt="Chrome Dino on a contribution graph"/></td>
  </tr>
  <tr>
    <td><img src="images/snake.png" alt="Snake on a contribution graph"/></td>
    <td><img src="images/piano.png" alt="Piano on a contribution graph"/></td>
    <td><img src="images/pingpong.png" alt="Pong on a contribution graph"/></td>
  </tr>
</table>

Requirements: Git and Python 3. Nothing to install.

## How to get this on your own graph

Commits only count on your graph if they are in a repository **you own** and
that is **not a fork**. So:

- Cloning this repository and committing into the clone does not work: it is
  not yours, and you cannot push to it.
- Forking it does not work either: GitHub ignores commits made in forks.
- What works is a fresh repository of your own with a copy of the files.

Steps:

1. On GitHub create a new empty repository (no README, no Fork button).

2. Clone it and copy the project files in:

   ```bash
   git clone git@github.com:YOUR-NAME/YOUR-REPO.git mygraph
   git clone https://github.com/mdomansky/hireme.git /tmp/hireme
   cp -r /tmp/hireme/draw.py /tmp/hireme/art mygraph/
   cd mygraph
   git branch -M main
   git add -A
   git commit -m "start"
   git push -u origin main
   ```

3. Run it and answer the questions:

   ```bash
   python3 draw.py
   ```

4. Push the result with the command(s) the script prints. A big picture is
   more commits than GitHub credits from a single push, so the script then
   prints several pushes: run them one after another.

Give GitHub a few minutes and the picture appears on your profile, in the year
you picked.

Done. You can delete the repository afterwards if you like. The picture stays on
your graph only as long as the repository exists.

## Options

Every question can also be answered on the command line.

| Option | What it does |
|---|---|
| `--commits-per-level N` | Commits per shade level. Default: worked out from your busiest day of that year in this repository, at least 1 |
| `--year YEAR` | Year to draw in. Default: this year |
| `--art ID` | Picture id, as shown by `--list` |
| `--list` | List the pictures and exit |
| `--dry-run` | Show the preview and exit. Touches nothing |
| `--yes` | Skip the confirmation question |

```bash
python3 draw.py --year 2024 --art piano --yes
```

## Your own picture

A picture is a plain text file in `art/` with the `.art` extension. The file
name without the extension is its id. Example, `art/piano.art`:

```
# Piano, three octaves. Only keys: 1 is a white key, 4 a black one.
name: Piano
align: center
---
141411414141141411414141141411414141
141411414141141411414141141411414141
141411414141141411414141141411414141
141411414141141411414141141411414141
111111111111111111111111111111111111
111111111111111111111111111111111111
111111111111111111111111111111111111
```

- Above the `---` line is the header. `name:` is required, `align:` is `left`,
  `center` (default) or `right`. Lines starting with `#` are comments.
- Below it is the grid: at most 7 lines, at most 50 characters wide. One
  character is one day.
- `.` or space is empty, `1` to `4` is the shade of green (more commits for a
  darker one), `#` is the same as `4`.

Check it without writing anything:

```bash
python3 draw.py --art mypicture --dry-run
```

Then draw it for real with `python3 draw.py --art mypicture`.
