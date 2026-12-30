import type { Trail, PeakData } from '../../../types';

// Revelstoke's 2026-27 trail map (revelstokemountainresort.com's trail-maps
// page, one PDF page): the whole mountain and, framed at its lower left, the
// North Bowl from its other side, a panel each. Runs are drawn as thick
// strokes in their colours, the return route to the gondola dashed; each
// line runs on whole under its own name, its symbol before the name. Names
// as printed: The Last Spike, Snow Rodeo, Devil's Club and Pitch Black are
// in parts (Upper, Mid, Lower), each its own trail here. Pole Drop is the
// blue line beside the Stellar chair, the one run of the resort's report
// that the map draws and doesn't name. Ratings are the printed symbols.
// None is printed for the glades and bowls, SWF, Kill the Banker, Greely
// Bowl, Monkey Bars and Big Woody (black, as their lines and names are; Big
// Woody's own diamond is on the main map), Gracias Ridge (expert, as
// OpenStreetMap rates it), the Gnome Zone (its line is green) and the
// terrain park (a park's default, blue). Left out: Little Bit (the
// learners' carpet), the Lemming Line and the Sub Peak Climb (ways up on
// foot). Areas are the lifts and stretches the resort's Lifts & Grooming
// page lists its runs under, and the North Bowl for the runs it doesn't
// groom, each with its top's height.
// x/y/baseY/width are unused layout fields.
export const peaks: PeakData[] = [
  { id: 'north-bowl', name: 'North Bowl', elevation: 7677, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'stoke', name: 'Stoke Chair', elevation: 7300, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'ripper', name: 'Ripper Chair', elevation: 6430, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'stellar', name: 'Stellar Chair', elevation: 5820, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'revelation-lodge', name: 'Stoke Base to Revelation Lodge', elevation: 5544, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'village', name: 'Revelation Lodge to Village', elevation: 2592, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: '3-bears', name: '3 Bears', difficulty: 'double-black', peak: 'north-bowl' },
  { id: 'back-40-glades', name: 'Back 40 Glades', difficulty: 'black', peak: 'north-bowl', isGlade: true },
  { id: 'beauty-glades', name: 'Beauty Glades', difficulty: 'black', peak: 'north-bowl', isGlade: true },
  { id: 'big-woody', name: 'Big Woody', difficulty: 'black', peak: 'north-bowl' },
  { id: 'brake-check', name: 'Brake Check', difficulty: 'black', peak: 'north-bowl' },
  { id: 'discipline', name: 'Discipline', difficulty: 'double-black', peak: 'north-bowl' },
  { id: 'drop-in', name: 'Drop In', difficulty: 'double-black', peak: 'north-bowl' },
  { id: 'gracias-ridge', name: 'Gracias Ridge', difficulty: 'double-black', peak: 'north-bowl', isGlade: true },
  { id: 'greely-bowl', name: 'Greely Bowl', difficulty: 'black', peak: 'north-bowl' },
  { id: 'mania', name: 'Mania', difficulty: 'double-black', peak: 'north-bowl' },
  { id: 'meet-the-neighbours', name: 'Meet the Neighbours', difficulty: 'black', peak: 'north-bowl' },
  { id: 'monkey-bars', name: 'Monkey Bars', difficulty: 'black', peak: 'north-bowl' },
  { id: 'parachute', name: 'Parachute', difficulty: 'double-black', peak: 'north-bowl' },
  { id: 'powder-assault', name: 'Powder Assault', difficulty: 'double-black', peak: 'north-bowl' },
  { id: 'sweet-spot', name: 'Sweet Spot', difficulty: 'black', peak: 'north-bowl' },
  { id: 'top-40-glades', name: 'Top 40 Glades', difficulty: 'black', peak: 'north-bowl', isGlade: true },
  { id: 'unlimited-assets', name: 'Unlimited Assets', difficulty: 'double-black', peak: 'north-bowl' },
  { id: 'bread-butter', name: 'Bread & Butter', difficulty: 'black', peak: 'stoke' },
  { id: 'clydes-secret-glades', name: "Clyde's Secret Glades", difficulty: 'black', peak: 'stoke', isGlade: true },
  { id: 'critical-path', name: 'Critical Path', difficulty: 'blue', peak: 'stoke' },
  { id: 'devils-club-upper', name: "Devil's Club - Upper", difficulty: 'black', peak: 'stoke' },
  { id: 'gnome-zone', name: 'Gnome Zone', difficulty: 'green', peak: 'stoke', isTerrainPark: true },
  { id: 'greenhorn', name: 'Greenhorn', difficulty: 'green', peak: 'stoke' },
  { id: 'hollywood', name: 'Hollywood', difficulty: 'blue', peak: 'stoke' },
  { id: 'hot-sauce', name: 'Hot Sauce', difficulty: 'black', peak: 'stoke' },
  { id: 'hysteria', name: 'Hysteria', difficulty: 'black', peak: 'stoke' },
  { id: 'iron-glaiden', name: 'Iron Glaiden', difficulty: 'black', peak: 'stoke', isGlade: true },
  { id: 'jalapeno', name: 'Jalapeño', difficulty: 'black', peak: 'stoke' },
  { id: 'metal-health', name: 'Metal Health', difficulty: 'black', peak: 'stoke' },
  { id: 'ninja-traverse', name: 'Ninja Traverse', difficulty: 'blue', peak: 'stoke' },
  { id: 'pitch-black-upper', name: 'Pitch Black - Upper', difficulty: 'black', peak: 'stoke' },
  { id: 'pyromania', name: 'Pyromania', difficulty: 'black', peak: 'stoke' },
  { id: 'ripper-connector', name: 'Ripper Connector', difficulty: 'green', peak: 'stoke' },
  { id: 'swf', name: 'SWF', difficulty: 'black', peak: 'stoke' },
  { id: 'separate-reality-bowl', name: 'Separate Reality Bowl', difficulty: 'black', peak: 'stoke', isGlade: true },
  { id: 'snow-rodeo-upper', name: 'Snow Rodeo - Upper', difficulty: 'black', peak: 'stoke' },
  { id: 'south-bowl', name: 'South Bowl', difficulty: 'black', peak: 'stoke', isGlade: true },
  { id: 'stay-hungry', name: 'Stay Hungry', difficulty: 'black', peak: 'stoke' },
  { id: 'stihl-life-glades', name: 'Stihl Life Glades', difficulty: 'black', peak: 'stoke', isGlade: true },
  { id: 'tally-ho-glades', name: 'Tally-Ho Glades', difficulty: 'black', peak: 'stoke', isGlade: true },
  { id: 'tasty-glades', name: 'Tasty Glades', difficulty: 'black', peak: 'stoke', isGlade: true },
  { id: 'terrain-park', name: 'Terrain Park', difficulty: 'blue', peak: 'stoke', isTerrainPark: true },
  { id: 'the-last-spike-upper', name: 'The Last Spike - Upper', difficulty: 'green', peak: 'stoke' },
  { id: 'vertigo-ridge', name: 'Vertigo Ridge', difficulty: 'black', peak: 'stoke' },
  { id: 'burn-down', name: 'Burn Down', difficulty: 'blue', peak: 'ripper' },
  { id: 'chopper', name: 'Chopper', difficulty: 'blue', peak: 'ripper' },
  { id: 'coursier-way', name: 'Coursier Way', difficulty: 'blue', peak: 'ripper' },
  { id: 'denver-dollars', name: 'Denver Dollars', difficulty: 'black', peak: 'ripper' },
  { id: 'downtowner', name: 'Downtowner', difficulty: 'green', peak: 'ripper' },
  { id: 'glades-of-glory', name: 'Glades of Glory', difficulty: 'black', peak: 'ripper', isGlade: true },
  { id: 'gunnarsen-trail', name: 'Gunnarsen Trail', difficulty: 'blue', peak: 'ripper' },
  { id: 'lower-back-glades', name: 'Lower Back Glades', difficulty: 'black', peak: 'ripper', isGlade: true },
  { id: 'powder-monkey-glades', name: 'Powder Monkey Glades', difficulty: 'black', peak: 'ripper', isGlade: true },
  { id: 'sally-alley', name: 'Sally Alley', difficulty: 'green', peak: 'ripper' },
  { id: 'snorkel-glades', name: 'Snorkel Glades', difficulty: 'black', peak: 'ripper', isGlade: true },
  { id: 'stop-at-the-road-glades', name: 'Stop at the Road Glades', difficulty: 'black', peak: 'ripper', isGlade: true },
  { id: 'bacon-eggs', name: 'Bacon & Eggs', difficulty: 'green', peak: 'stellar' },
  { id: 'big-bend', name: 'Big Bend', difficulty: 'green', peak: 'stellar' },
  { id: 'fowlies-lap', name: "Fowlie's Lap", difficulty: 'blue', peak: 'stellar' },
  { id: 'over-easy', name: 'Over Easy', difficulty: 'green', peak: 'stellar' },
  { id: 'pole-drop', name: 'Pole Drop', difficulty: 'blue', peak: 'stellar' },
  { id: 'practically-pro', name: 'Practically Pro', difficulty: 'blue', peak: 'stellar' },
  { id: '007', name: '007', difficulty: 'blue', peak: 'revelation-lodge' },
  { id: 'aspen-glades', name: 'Aspen Glades', difficulty: 'black', peak: 'revelation-lodge', isGlade: true },
  { id: 'cannonball', name: 'Cannonball', difficulty: 'black', peak: 'revelation-lodge' },
  { id: 'conifers-of-gnarnia-glades', name: 'Conifers of Gnarnia Glades', difficulty: 'black', peak: 'revelation-lodge', isGlade: true },
  { id: 'critical-path-glades', name: 'Critical Path Glades', difficulty: 'black', peak: 'revelation-lodge', isGlade: true },
  { id: 'devils-club-mid', name: "Devil's Club - Mid", difficulty: 'blue', peak: 'revelation-lodge' },
  { id: 'fast-freds', name: "Fast Fred's", difficulty: 'blue', peak: 'revelation-lodge' },
  { id: 'feller-buncher', name: 'Feller Buncher', difficulty: 'blue', peak: 'revelation-lodge' },
  { id: 'hickory-run', name: 'Hickory Run', difficulty: 'blue', peak: 'revelation-lodge' },
  { id: 'kill-the-banker', name: 'Kill the Banker', difficulty: 'black', peak: 'revelation-lodge' },
  { id: 'lightning-rod', name: 'Lightning Rod', difficulty: 'blue', peak: 'revelation-lodge' },
  { id: 'pitch-black-mid', name: 'Pitch Black - Mid', difficulty: 'black', peak: 'revelation-lodge' },
  { id: 'short-final', name: 'Short Final', difficulty: 'blue', peak: 'revelation-lodge' },
  { id: 'short-shot', name: 'Short Shot', difficulty: 'black', peak: 'revelation-lodge' },
  { id: 'snow-rodeo-mid', name: 'Snow Rodeo - Mid', difficulty: 'blue', peak: 'revelation-lodge' },
  { id: 'sunshine', name: 'Sunshine', difficulty: 'green', peak: 'revelation-lodge' },
  { id: 'the-last-spike-mid', name: 'The Last Spike - Mid', difficulty: 'green', peak: 'revelation-lodge' },
  { id: 'wooley-bully', name: 'Wooley Bully', difficulty: 'blue', peak: 'revelation-lodge' },
  { id: 'devils-club-lower', name: "Devil's Club - Lower", difficulty: 'blue', peak: 'village' },
  { id: 'follow-me', name: 'Follow Me', difficulty: 'blue', peak: 'village' },
  { id: 'home-run', name: 'Home Run', difficulty: 'blue', peak: 'village' },
  { id: 'locomotion', name: 'Locomotion', difficulty: 'blue', peak: 'village' },
  { id: 'snow-rodeo-lower', name: 'Snow Rodeo - Lower', difficulty: 'blue', peak: 'village' },
  { id: 'the-last-spike-lower', name: 'The Last Spike - Lower', difficulty: 'green', peak: 'village' },
  { id: 'tickle-trunk', name: 'Tickle Trunk', difficulty: 'blue', peak: 'village' },
  { id: 'tumbelina', name: 'Tumbelina', difficulty: 'blue', peak: 'village' },
];
