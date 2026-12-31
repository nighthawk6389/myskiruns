"""Purgatory's 2026-27 trail maps, two PDFs with their lines and names as vectors over a painting each: the main map and
the Colorado Couloir lift's. names.py is their reading, lines.py their drawn lines, prepare.py joins them. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the
rest from here)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('purgatory_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Purgatory'), ('couloir', 'Colorado Couloir')]
# each map's PDF, the box of its page that is shown (pt: the main map without the lodge's and the legend's columns, the
# Couloir's without its title) and the image's px per pt
PAGE = {
    'main': ('purgatory_2026-27.pdf', (293.4, 10, 1431, 664), 3.5),
    'couloir': ('couloir_2026-27.pdf', (0, 246, 2390, 1792), 1.5),
}
OVER = {'main': [(376, 636, 486, 664)]}  # the tab of the legend below, on the main map's lower edge

# By the map's sides (the pink dashed line parts them: a run is on the one where its symbol stands), its beginner area,
# and the runs of the Colorado Couloir lift. Tops in feet: the map prints 10,822 for Lift 8's and 8,793 for the village;
# Lift 1's is 1,505 above that (its lift table), the Couloir lift's is Lift 6's, 1,482 above the village (the ground at
# their two tops is 2 m apart: lift_tops.py), and the beginner area's its base, 8,750, and Lift 7's 157
AREAS = [('backside', 'Backside', 10822), ('frontside', 'Frontside', 10298), ('couloir', 'Colorado Couloir', 10275),
         ('columbine', 'Columbine Beginner Area', 8907)]
AREA_OF = {nm: a for areas in _names.READING.values() for a, runs in areas.items() for nm in runs}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
MARK_ON_EACH = True  # a run with no line on either map has a marker on each that prints it
MARK_DRAWN = True  # the Couloir map prints the Monkey Launch Chutes without their lines
GLADES = {"Ambassadors' Glade", 'Poets Glade'}
PARKS = {'Headwaters', 'Horns', 'Halo', 'Pitchfork'}  # the map's terrain park table
_LINES = {}
for _areas in _names.READING.values():
    for _runs in _areas.values():
        for _nm, (_r, _ls) in _runs.items():
            _LINES.setdefault(_nm, []).extend(_ls)
NO_LINE = {nm: 'Its symbol and name on the slope, with no line drawn: marker at the symbol' for nm in NAMES
           if all(map(_names.is_marker, _LINES[nm]))}
