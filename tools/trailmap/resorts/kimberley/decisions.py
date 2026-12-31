"""Naming decisions settled on crops, keyed by points in map px (work/kimberley/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    # runs in two pieces, the second with no number: OpenStreetMap has each going on, across Ridgeway or another run
    ((1567, 575), 'Rung'),  # its top, from Main to Hoot's Way
    ((1545, 645), 'Twilight'),  # its top, from Buckhorn to Hoot's Way
    ((1460, 732), 'Stemwinder'),  # its top, under the kids' trails' yellow arrow
    ((2157, 1400), 'Tamarack'),  # below its number
    ((1985, 1232), 'Tusk'),  # above Ridgeway
    ((1990, 1450), 'Good Luck'),  # below Ridgeway
    ((2690, 950), 'Jackpot'),  # below Ridgeway, to Dean Left
    ((2838, 980), 'Twist'),  # below Ridgeway, to Dean Left
    ((2890, 912), 'Maverick'),  # below Ridgeway, to Twist
    ((3160, 775), 'Geneva'),  # above Ridgeway
    ((2390, 830), 'Dean Right'),  # between its two numbers
    ((850, 1807), 'Ridgeway'),  # its end, from under Blueberry to the lift
    # each cut in two (CUTS)
    ((2320, 440), "Upper Anton's"), ((2305, 610), 'Dean Right'),
    ((2030, 1010), 'Pyx'),  # (its glades' number stands off the line)
]
UNNAMED = [
    ((2200, 1572), 'the way from the foot of Rush and Good Luck to the Tamarack chair, with arrows and no number; no name on '
                   'OpenStreetMap either'),
]
CUTS = [
    ((2320, 440), (2281, 586)),  # Dean Right leaves Anton's where Anton's black half begins, beside the chair
]
TRACED = [
    # the wide green band printed "Easy Way Down", by its middle (pdf_outline_lines.py --max-width 8 --seq 5554,5555), and
    # the other way round its island of trees
    ('Easy Way Down', [(862, 1547), (857, 1553), (866, 1595), (858, 1621), (837, 1632), (795, 1634), (787, 1645), (790, 1677),
                       (791, 1718), (781, 1736), (761, 1741), (736, 1734)]),
    ('Easy Way Down', [(858, 1621), (862, 1640), (850, 1668), (825, 1688), (791, 1697)]),
]
