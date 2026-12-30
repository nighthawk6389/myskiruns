"""Shared by Keystone's pipeline scripts: where the working files and the app's data are.

Working files (the downloaded PDF and painting, the map image, intermediate JSON, crops) go to $KEYSTONE_WORK
(default work/keystone in the repo, git-ignored); the app's data is src/data/resorts/keystone/. The scripts work in
PDF points; the map image is the page's clip 24,114,1554,1104 pt rendered at 2.8 px/pt (4284x2772), and the pieces
in linePolylines.json are in percent of it."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.append(os.path.join(REPO, 'tools/trailmap'))
import piece_points  # noqa: E402
WORK = os.path.abspath(os.environ.get('KEYSTONE_WORK', os.path.join(REPO, 'work/keystone')))
DATA = os.path.join(REPO, 'src/data/resorts/keystone')
PDF = os.path.join(WORK, 'keystone_2026-27.pdf')

X0, Y0, CW, CH = 24, 114, 1530, 990  # the map image's clip, PDF pt (the 2026-27 page is 24 pt wider on every side)
IMAGE = (4284, 2772)


def work(name):
    return os.path.join(WORK, name)


def data(name):
    return os.path.join(DATA, name)


def piece_at(polylines, q):
    """The id of the piece nearest a point (map px): how decisions.py's points find their pieces in any edition."""
    return piece_points.piece_at(polylines, q, IMAGE)
