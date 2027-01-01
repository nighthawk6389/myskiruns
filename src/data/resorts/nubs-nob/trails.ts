import type { Trail, PeakData } from '../../../types';

// Nub's Nob (Michigan), from its two trail maps of December 2026 (nubsnob.com): the front
// side, and the south side with Pintail Peak. The runs are painted slopes with no line
// drawn: each one's line is the middle of its slope, read on zoomed crops (names.py).
// Names are as the maps print them ("S.C. Glade", "Foo-Foo Land"). Ratings are the printed
// symbols: a circle easiest, a square more difficult, a diamond most difficult, two
// diamonds experts only. Areas are the parts of the mountain on the resort's conditions
// page. Four glades, a name in a stand of open trees, are markers. x/y/baseY/width are
// unused layout fields.
export const peaks: PeakData[] = [
  { id: 'north', name: "Nub's North (The Front)", elevation: 1326, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'south', name: "Nub's Nob South", elevation: 1320, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'pintail', name: 'Pintail Peak', elevation: 1208, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: 'arena-glades', name: 'Arena Glades', difficulty: 'double-black', peak: 'north', isGlade: true },
  { id: 'big-time', name: 'Big Time', difficulty: 'green', peak: 'north' },
  { id: 'birch-run', name: 'Birch Run', difficulty: 'blue', peak: 'north' },
  { id: 'cat-track', name: 'Cat Track', difficulty: 'green', peak: 'north' },
  { id: 'chute', name: 'Chute', difficulty: 'black', peak: 'north' },
  { id: 'dories-bowl', name: 'Dories Bowl', difficulty: 'blue', peak: 'north' },
  { id: 'easy-mile', name: 'Easy Mile', difficulty: 'green', peak: 'north' },
  { id: 'fun-bowl', name: 'Fun Bowl', difficulty: 'green', peak: 'north' },
  { id: 'jb-arena', name: 'JB Arena', difficulty: 'blue', peak: 'north' },
  { id: 'powerline-glade', name: 'Powerline Glade', difficulty: 'double-black', peak: 'north', isGlade: true },
  { id: 'revelry', name: 'Revelry', difficulty: 'blue', peak: 'north' },
  { id: 'scarface', name: 'Scarface', difficulty: 'black', peak: 'north' },
  { id: 'smokey', name: 'Smokey', difficulty: 'black', peak: 'north' },
  { id: 'smooth-sailing', name: 'Smooth Sailing', difficulty: 'blue', peak: 'north' },
  { id: 'sno-pro', name: 'Sno Pro', difficulty: 'blue', peak: 'north' },
  { id: 'terrain-garden', name: 'Terrain Garden', difficulty: 'green', peak: 'north' },
  { id: 'terrain-park', name: 'Terrain Park', difficulty: 'black', peak: 'north', isTerrainPark: true },
  { id: 'the-ridge', name: 'The Ridge', difficulty: 'green', peak: 'north' },
  { id: 'twilight-zone', name: 'Twilight Zone', difficulty: 'black', peak: 'north' },
  { id: 'valley', name: 'Valley', difficulty: 'blue', peak: 'north' },
  { id: 'bark-biter', name: 'Bark Biter', difficulty: 'green', peak: 'south' },
  { id: 'bayview', name: 'Bayview', difficulty: 'blue', peak: 'south' },
  { id: 'bayview-glade', name: 'Bayview Glade', difficulty: 'black', peak: 'south', isGlade: true },
  { id: 'brownie', name: 'Brownie', difficulty: 'blue', peak: 'south' },
  { id: 'dogleg', name: 'Dogleg', difficulty: 'green', peak: 'south' },
  { id: 'ez4u', name: 'EZ4U', difficulty: 'green', peak: 'south' },
  { id: 'foo-land', name: 'Foo Land', difficulty: 'green', peak: 'south' },
  { id: 'foo-foo-land', name: 'Foo-Foo Land', difficulty: 'green', peak: 'south' },
  { id: 'gators-alley', name: "Gator's Alley", difficulty: 'blue', peak: 'south' },
  { id: 'panda-land', name: 'Panda Land', difficulty: 'green', peak: 'south' },
  { id: 'pleasant-view', name: 'Pleasant View', difficulty: 'green', peak: 'south' },
  { id: 'ramblewood', name: 'Ramblewood', difficulty: 'green', peak: 'south' },
  { id: 's-c-glade', name: 'S.C. Glade', difficulty: 'black', peak: 'south', isGlade: true },
  { id: 'southern-comfort', name: 'Southern Comfort', difficulty: 'blue', peak: 'south' },
  { id: 'southwest-passage', name: 'Southwest Passage', difficulty: 'blue', peak: 'south' },
  { id: 'the-big-4-0', name: 'The Big 4-0', difficulty: 'blue', peak: 'south' },
  { id: 'tower-glades', name: 'Tower Glades', difficulty: 'double-black', peak: 'south', isGlade: true },
  { id: 'blue-line', name: 'Blue Line', difficulty: 'blue', peak: 'pintail' },
  { id: 'borderline', name: 'Borderline', difficulty: 'blue', peak: 'pintail' },
  { id: 'chips', name: 'Chips', difficulty: 'blue', peak: 'pintail' },
  { id: 'duck-soup', name: 'Duck Soup', difficulty: 'green', peak: 'pintail' },
  { id: 'goose-bumps', name: 'Goose Bumps', difficulty: 'black', peak: 'pintail' },
  { id: 'home-run', name: 'Home Run', difficulty: 'green', peak: 'pintail' },
  { id: 'hot-flash', name: 'Hot Flash', difficulty: 'blue', peak: 'pintail' },
  { id: 'one-moore', name: 'One Moore', difficulty: 'blue', peak: 'pintail' },
  { id: 'outback-jack', name: 'Outback Jack', difficulty: 'blue', peak: 'pintail' },
  { id: 'outback-jack-glade', name: 'Outback Jack Glade', difficulty: 'black', peak: 'pintail', isGlade: true },
  { id: 'pintail-glade', name: 'Pintail Glade', difficulty: 'double-black', peak: 'pintail', isGlade: true },
  { id: 'whitefish', name: 'Whitefish', difficulty: 'blue', peak: 'pintail' },
];
