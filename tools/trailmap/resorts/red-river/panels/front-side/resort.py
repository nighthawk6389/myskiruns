"""Red River, the front-side panel. Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('red_river', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)
globals().update({k: v for k, v in vars(TOP).items() if not k.startswith('_')})

_pdf, CLIP, SCALE, _widths = TOP.PAGE['front-side']  # the page (PDF points), map px per point
SOURCE = (f"Red River's 2025 trail map PDF (redriverskiarea.com, {_pdf}): the runs' green, blue and black strokes, "
          'tools/trailmap/resorts/red-river/prepare.py; percent of the map image')
