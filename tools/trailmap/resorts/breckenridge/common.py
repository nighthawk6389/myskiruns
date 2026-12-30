"""Shared by Breckenridge's pipeline scripts: where the repo and the working files are.

Working files (the downloaded PDF and painting, intermediate JSON, crops) go to $BRECKENRIDGE_WORK, default
work/breckenridge in the repo (git-ignored); regen.sh sets it. The scripts were scratch scripts (br_*.py) run from
their own folder; here every work file is work(name) and every repo file repo(path), with the logic unchanged.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.append(os.path.join(REPO, 'tools/trailmap'))
import piece_points  # noqa: E402
WORK = os.path.abspath(os.environ.get('BRECKENRIDGE_WORK', os.path.join(REPO, 'work/breckenridge')))
DATA = os.path.join(REPO, 'src/data/resorts/breckenridge')
PDF = os.path.join(WORK, 'breckenridge_2026-27.pdf')  # the 2026-27 trail-map PDF
PIECES = os.path.join(DATA, 'linePolylines.json')  # the line pieces, after the cut (split_pieces.py)


def work(name):
    return os.path.join(WORK, name)


def repo(path):
    return os.path.join(REPO, path)


IMAGE = (4374, 2535)  # the map image and the pieces' grid: the clip 0,80-1458,925 pt at 3 px/pt


def piece_at(polylines, q):
    """The id of the piece nearest a point (map px): how decisions.py's points find their pieces in any edition."""
    return piece_points.piece_at(polylines, q, IMAGE)
