"""Create the fireballs listed in config/fireballs.csv, in the output folder.

    %run src/make_fireballs.py                             make every fireball
    %run src/make_fireballs.py fireball_smoky fireball_magic    make only these fireballs

Outside Celbridge, use "python3" in place of "%run". Existing images in the
output folder are replaced.
"""
import sys

import make_fireball
import fireballs


def main(wanted):
    checked = fireballs.read_csv()
    unknown = set(wanted) - {row["name"] for row, _ in checked}
    if unknown:
        raise ValueError(f"Not in {fireballs.CSV_FILE.name}: {', '.join(sorted(unknown))}.")
    fireballs.OUTPUT_FOLDER.mkdir(exist_ok=True)
    for row, settings in checked:
        if not wanted or row["name"] in wanted:
            make_fireball.save_png(settings.output, settings.size, make_fireball.draw(settings))
            print(f"Created output/{row['name']}.png")


try:
    main(sys.argv[1:])
except (OSError, ValueError) as error:
    print(f"Stopped. {error}")
