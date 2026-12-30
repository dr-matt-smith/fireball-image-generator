# Fireball Generator

Creates fireball images (PNG files with transparent backgrounds) for use in Unity explosions. You describe each fireball in a spreadsheet, and Python scripts draw the images.

This is a [Celbridge](https://www.celbridge.org) project. Celbridge is a free, open source app for Windows and macOS that combines a spreadsheet editor with Python scripting.

**Download Celbridge:** https://www.celbridge.org/download/

![An orange and yellow fireball with dark smoke at its edges](screenshots/fireball_small.png)

## Quick start

1. Install Celbridge, and open `project.celbridge` in it. The spreadsheet opens in the main panel, the Python console below it, and this README on the right.
2. Change some values in the spreadsheet, `config/fireballs.xlsx`. The console reports that it has updated `fireballs.csv`.
3. Click the play triangle icon beside the console to make all the fireballs. This runs the `make_fireballs.py` script, and the images appear in the `output` folder. ![Play triangle icon](screenshots/icon_make.png)

## Console buttons

`python.console` adds these buttons to the rail at the side of the console. Hover over a button to see its name. You can also type the command.

| Icon | Button | Command | What it does |
|---|---|---|---|
| ![Table icon](screenshots/icon_export.png) | Export the spreadsheet to CSV | `%run src/export_csv.py` | Updates `fireballs.csv` by hand |
| ![Play triangle icon](screenshots/icon_make.png) | Make all fireballs | `%run src/make_fireballs.py` | Draws every fireball, taking a few seconds for each |
| ![Question mark icon](screenshots/icon_help.png) | Show the make_fireball.py settings | `%run src/make_fireball.py --help` | Lists every setting |

To make only some fireballs, add their names: `%run src/make_fireballs.py fireball_smoky fireball_magic`

To add your own buttons, open the console's settings and choose **Shortcuts**.

## The spreadsheet

Each row of the **Fireballs** sheet in `config/fireballs.xlsx` is one fireball. To add a fireball, add a row with a new name. A blank setting uses its default value.

| Column | Allowed values | What it does |
|---|---|---|
| `name` | Letters, digits, `-` and `_` | File name of the image, without `.png` |
| `seed` | Any whole number | Gives a different random fireball |
| `size` | 16 to 4096 | Width and height in pixels |
| `spread` | 0.2 to 1 | Size of the fireball |
| `opacity` | 0 to 1 | Strongest opacity |
| `roughness` | 0 to 1 | How uneven the edge is |
| `puffs` | 0.5 to 3 | Higher values give more, smaller puffs |
| `heat` | 0 to 1 | Amount of bright, hot fire |
| `smoke` | 0 to 1 | Amount of dark smoke |
| `core_color` | Hex color | Color of the hottest parts, such as `#ffe98a` |
| `fire_color` | Hex color | Color of the flames, such as `#ff7a18` |
| `smoke_color` | Hex color | Color of the smoke, such as `#1c100b` |

Keep the `#` in colors, so that the spreadsheet doesn't treat them as numbers. The **Guide** sheet repeats this list.

### How changes reach the CSV file

`python.console` contains a trigger that runs the export script whenever the spreadsheet changes:

```toml
[[session.trigger]]
pattern = "config/fireballs.xlsx"
command = "%run src/export_csv.py"
```

The console must be open for this to work. If a value is wrong, the console names the row to fix and leaves the CSV file unchanged. The trigger updates only the CSV file, so click **Make all fireballs** when you want new images.

## Example fireballs

| Image | Fireball | Main settings |
|---|---|---|
| ![fireball](screenshots/thumb_fireball.png) | `fireball` | The original design, using the default settings |
| ![fireball_smoky](screenshots/thumb_fireball_smoky.png) | `fireball_smoky` | More smoke and less heat |
| ![fireball_hot](screenshots/thumb_fireball_hot.png) | `fireball_hot` | More heat and little smoke |
| ![fireball_ragged](screenshots/thumb_fireball_ragged.png) | `fireball_ragged` | Very uneven edge, and slightly smaller |
| ![fireball_fine](screenshots/thumb_fireball_fine.png) | `fireball_fine` | Twice as many puffs, each half the size |
| ![fireball_magic](screenshots/thumb_fireball_magic.png) | `fireball_magic` | Blue colors |
| ![smoke](screenshots/thumb_smoke.png) | `smoke` | A gray cloud of smoke, using white and gray colors |

## Files

```
project.celbridge          the Celbridge project
python.console             the Python console, with its buttons and trigger
licence.txt                the MIT License for the code
config/
    fireballs.xlsx         the fireball settings, edited here
    fireballs.csv          the same settings, read by the scripts
src/
    export_csv.py          exports the spreadsheet to the CSV file
    make_fireballs.py      draws the fireballs listed in the CSV file
    make_fireball.py       draws one fireball
    fireballs.py           checks settings, shared by the other scripts
output/                    the finished images
screenshots/               the icons and small images in this README
```

## Python packages

The scripts need no extra packages. If you add a script that does, open the settings of `python.console`, choose **Python**, and list the packages under **Dependencies**, one per line. Then click **Reopen Console**.

## Without Celbridge

Only `src/export_csv.py` needs Celbridge. With Python 3.8 or later, you can edit `config/fireballs.csv` yourself and make the images in a terminal, from this folder:

```bash
python3 src/make_fireballs.py
```

You can also draw a single fireball without the CSV file:

```bash
python3 src/make_fireball.py --seed 7 --smoke 0.9 -o my_fireball.png
```

## Using a fireball in Unity

Import the PNG file and check **Alpha Is Transparency** in the **Inspector** window. Create a Material with the **Universal Render Pipeline/Particles/Unlit** shader, set **Surface Type** to **Transparent** and **Blending Mode** to **Additive**, and assign the image to **Base Map**. Use the Material in the **Renderer** module of a Particle System. A random **Start Rotation** stops the particles from all looking the same.

For `smoke.png`, set **Blending Mode** to **Alpha** instead. The image is pale, so you can make the smoke darker with the **Start Color** of the Particle System.

## Who wrote this

The Python scripts were written by Claude, an AI model made by Anthropic, at the request of the book's author. The images were created by running those scripts.

## Licence

- **Code:** the scripts and project files use the MIT License. You can use, change, and share them for any purpose, but keep the copyright and licence notice with copies of the code. See `licence.txt` in this folder.
- **Images:** the fireballs and smoke, including those in `output` and any you create with the scripts, are [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). You can use them for any purpose, with no credit needed.
