"""Snowriver, the jackson-creek panel: Jackson Creek Summit, the page's left part: Main Face, Bear Creek and The East. Everything but the page's
box is the resort's (../../resort.py); read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('snowriver', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)
globals().update({k: v for k, v in vars(TOP).items() if k.isupper() or k in ('is_name', 'area')})

CLIP = TOP.CLIPS['jackson-creek']
