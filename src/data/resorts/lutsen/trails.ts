import type { Trail, PeakData } from '../../../types';

// Lutsen Mountains' trail maps (the season's two PDFs, September 2025): Ullr
// and Eagle Mountains from one side, Moose and Mystery Mountains from the
// other, a panel each; the runs around the base are on both. Runs are strokes
// in their colours, broken for their names; the gladed areas are brown names
// with a tree sign, most with no line. Eagle Mountain's back is drawn on the
// Moose map without names: Mogen and Upper Bridge Run there are named from
// the other map. Names are spelled as on the resort's report; "Bridge Run" on
// the map is its Upper Bridge Run, "George's" its George's Run. Ratings are
// the printed symbols (Timberjack's, an orange park sign, the report's). The
// report rates five runs otherwise: Fall Line black, double black here, and
// Moose Crossing, Valley Run, White Wolf and The Stash blue, black here. On
// the report and not on the maps: Crosscut, Huff and Puff and the Catwalk
// back to Eagle Ridge. Areas are the report's four mountains, each with its
// height as printed.
// x/y/baseY/width are unused layout fields.
export const peaks: PeakData[] = [
  { id: 'ullr', name: 'Ullr Mountain', elevation: 1541, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'eagle', name: 'Eagle Mountain', elevation: 1656, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'moose', name: 'Moose Mountain', elevation: 1689, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'mystery', name: 'Mystery Mountain', elevation: 1695, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: 'big-bunny', name: 'Big Bunny', difficulty: 'green', peak: 'ullr' },
  { id: 'chick-a-dee', name: 'Chick-A-Dee', difficulty: 'blue', peak: 'ullr' },
  { id: 'flapjack', name: 'Flapjack', difficulty: 'green', peak: 'ullr' },
  { id: 'karens-corner', name: "Karen's Corner", difficulty: 'green', peak: 'ullr' },
  { id: 'mollys-folly', name: "Molly's Folly", difficulty: 'blue', peak: 'ullr', isGlade: true },
  { id: 'tonys-tango', name: "Tony's Tango", difficulty: 'blue', peak: 'ullr' },
  { id: 'ullr', name: 'Ullr', difficulty: 'green', peak: 'ullr' },
  { id: 'ullr-headwall', name: 'Ullr Headwall', difficulty: 'blue', peak: 'ullr' },
  { id: 'brule', name: 'Brule', difficulty: 'blue', peak: 'eagle' },
  { id: 'carolines-challenge', name: "Caroline's Challenge", difficulty: 'black', peak: 'eagle' },
  { id: 'charlottes-web', name: "Charlotte's Web", difficulty: 'blue', peak: 'eagle', isGlade: true },
  { id: 'chris-couloir', name: "Chris' Couloir", difficulty: 'black', peak: 'eagle' },
  { id: 'cliff-run', name: 'Cliff Run', difficulty: 'black', peak: 'eagle' },
  { id: 'dipsy-doodle', name: 'Dipsy Doodle', difficulty: 'blue', peak: 'eagle', isGlade: true },
  { id: 'experts-cutoff', name: "Expert's Cutoff", difficulty: 'black', peak: 'eagle' },
  { id: 'fall-line', name: 'Fall Line', difficulty: 'double-black', peak: 'eagle' },
  { id: 'georges-run', name: "George's Run", difficulty: 'black', peak: 'eagle' },
  { id: 'koo-koo', name: 'Koo Koo', difficulty: 'black', peak: 'eagle' },
  { id: 'lift-line', name: 'Lift Line', difficulty: 'double-black', peak: 'eagle' },
  { id: 'lodge-run', name: 'Lodge Run', difficulty: 'blue', peak: 'eagle' },
  { id: 'lower-bridge-run', name: 'Lower Bridge Run', difficulty: 'blue', peak: 'eagle' },
  { id: 'lower-hari-kari', name: 'Lower Hari Kari', difficulty: 'black', peak: 'eagle' },
  { id: 'manitou-bowl', name: 'Manitou Bowl', difficulty: 'black', peak: 'eagle' },
  { id: 'mogen', name: 'Mogen', difficulty: 'blue', peak: 'eagle' },
  { id: 'moose-access', name: 'Moose Access', difficulty: 'blue', peak: 'eagle' },
  { id: 'raven', name: 'Raven', difficulty: 'black', peak: 'eagle' },
  { id: 'river-run', name: 'River Run', difficulty: 'blue', peak: 'eagle' },
  { id: 'shortshot', name: 'Shortshot', difficulty: 'blue', peak: 'eagle' },
  { id: 'split-rock', name: 'Split Rock', difficulty: 'double-black', peak: 'eagle' },
  { id: 'timberjack', name: 'Timberjack', difficulty: 'blue', peak: 'eagle', isTerrainPark: true },
  { id: 'upper-bridge-run', name: 'Upper Bridge Run', difficulty: 'blue', peak: 'eagle' },
  { id: 'upper-hari-kari', name: 'Upper Hari Kari', difficulty: 'black', peak: 'eagle' },
  { id: 'adrenaline', name: 'Adrenaline', difficulty: 'double-black', peak: 'moose' },
  { id: 'antler-alley', name: 'Antler Alley', difficulty: 'blue', peak: 'moose' },
  { id: 'bears-den', name: "Bear's Den", difficulty: 'double-black', peak: 'moose', isGlade: true },
  { id: 'bobcat', name: 'Bobcat', difficulty: 'double-black', peak: 'moose', isGlade: true },
  { id: 'buckshot', name: 'Buckshot', difficulty: 'black', peak: 'moose', isGlade: true },
  { id: 'caribou', name: 'Caribou', difficulty: 'blue', peak: 'moose' },
  { id: 'caribou-curve', name: 'Caribou Curve', difficulty: 'blue', peak: 'moose' },
  { id: 'caribou-return', name: 'Caribou Return', difficulty: 'blue', peak: 'moose' },
  { id: 'caribou-sneak', name: 'Caribou Sneak', difficulty: 'blue', peak: 'moose' },
  { id: 'cascade', name: 'Cascade', difficulty: 'blue', peak: 'moose' },
  { id: 'cedar-ridge', name: 'Cedar Ridge', difficulty: 'double-black', peak: 'moose', isGlade: true },
  { id: 'cougar', name: 'Cougar', difficulty: 'black', peak: 'moose' },
  { id: 'coyote', name: 'Coyote', difficulty: 'blue', peak: 'moose' },
  { id: 'first-cut', name: 'First Cut', difficulty: 'blue', peak: 'moose' },
  { id: 'freefall', name: 'Freefall', difficulty: 'double-black', peak: 'moose' },
  { id: 'glade-access', name: 'Glade Access', difficulty: 'blue', peak: 'moose' },
  { id: 'highline', name: 'Highline', difficulty: 'blue', peak: 'moose', isGlade: true },
  { id: 'holy-cow', name: 'Holy Cow', difficulty: 'blue', peak: 'moose' },
  { id: 'lighthouse', name: 'Lighthouse', difficulty: 'blue', peak: 'moose' },
  { id: 'line-of-bull', name: 'Line of Bull', difficulty: 'black', peak: 'moose' },
  { id: 'lower-bull-run', name: 'Lower Bull Run', difficulty: 'black', peak: 'moose' },
  { id: 'lower-grizzly', name: 'Lower Grizzly', difficulty: 'black', peak: 'moose' },
  { id: 'lower-meadows', name: 'Lower Meadows', difficulty: 'blue', peak: 'moose' },
  { id: 'lynx', name: 'Lynx', difficulty: 'black', peak: 'moose', isGlade: true },
  { id: 'marks-run', name: "Mark's Run", difficulty: 'blue', peak: 'moose' },
  { id: 'middle-meadows', name: 'Middle Meadows', difficulty: 'blue', peak: 'moose' },
  { id: 'moose-crossing', name: 'Moose Crossing', difficulty: 'black', peak: 'moose' },
  { id: 'moose-drop', name: 'Moose Drop', difficulty: 'black', peak: 'moose' },
  { id: 'moose-glade', name: 'Moose Glade', difficulty: 'blue', peak: 'moose' },
  { id: 'moose-maze', name: 'Moose Maze', difficulty: 'double-black', peak: 'moose', isGlade: true },
  { id: 'moose-meadows', name: 'Moose Meadows', difficulty: 'blue', peak: 'moose' },
  { id: 'moose-tracks', name: 'Moose Tracks', difficulty: 'black', peak: 'moose', isGlade: true },
  { id: 'pup', name: 'Pup', difficulty: 'blue', peak: 'moose' },
  { id: 'red-fox', name: 'Red Fox', difficulty: 'double-black', peak: 'moose', isGlade: true },
  { id: 'red-rider', name: 'Red Rider', difficulty: 'black', peak: 'moose', isGlade: true },
  { id: 'ridgeline', name: 'Ridgeline', difficulty: 'blue', peak: 'moose' },
  { id: 'second-cut', name: 'Second Cut', difficulty: 'blue', peak: 'moose' },
  { id: 'the-stash', name: 'The Stash', difficulty: 'black', peak: 'moose', isGlade: true },
  { id: 'timberwolf', name: 'Timberwolf', difficulty: 'blue', peak: 'moose' },
  { id: 'upper-bull-run', name: 'Upper Bull Run', difficulty: 'blue', peak: 'moose' },
  { id: 'upper-grizzly', name: 'Upper Grizzly', difficulty: 'black', peak: 'moose' },
  { id: 'valley-run', name: 'Valley Run', difficulty: 'black', peak: 'moose' },
  { id: 'white-wolf', name: 'White Wolf', difficulty: 'black', peak: 'moose', isGlade: true },
  { id: 'wolf-den', name: 'Wolf Den', difficulty: 'blue', peak: 'moose' },
  { id: 'black-spruce', name: 'Black Spruce', difficulty: 'black', peak: 'mystery', isGlade: true },
  { id: 'daves-glade', name: "Dave's Glade", difficulty: 'black', peak: 'mystery', isGlade: true },
  { id: 'grouse-gully', name: 'Grouse Gully', difficulty: 'blue', peak: 'mystery' },
  { id: 'log-chute', name: 'Log Chute', difficulty: 'blue', peak: 'mystery' },
  { id: 'maple-glade', name: 'Maple Glade', difficulty: 'blue', peak: 'mystery', isGlade: true },
  { id: 'sugar-maple', name: 'Sugar Maple', difficulty: 'blue', peak: 'mystery', isGlade: true },
  { id: 'tap', name: 'Tap', difficulty: 'blue', peak: 'mystery' },
  { id: 'white-birch', name: 'White Birch', difficulty: 'blue', peak: 'mystery' },
  { id: 'white-pine', name: 'White Pine', difficulty: 'blue', peak: 'mystery' },
];
