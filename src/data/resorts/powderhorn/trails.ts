import type { Trail, PeakData } from '../../../types';

// Powderhorn (Mesa, Colorado), from its 2022-23 trail map PDF, the newest in skimap.org's
// archive (the resort's own site turns automated visitors away). The lines are the PDF's
// own strokes, read run by run on zoomed crops (names.py) and joined through the printed
// names. Names are spelled as printed. Ratings are the lines' colours, green, blue and
// black, and the two diamonds printed before Cannonball and Mudslide. Areas are the three
// chairs, each with the runs that come down from its top. The two terrain parks are signs
// without a name, so not in the list. x/y/baseY/width are unused layout fields.
export const peaks: PeakData[] = [
  { id: 'flat-top', name: 'Flat Top Flyer', elevation: 9825, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'west-end', name: 'West End', elevation: 9831, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'easy-rider', name: 'Easy Rider', elevation: 8428, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: 'bills-run', name: "Bill's Run", difficulty: 'blue', peak: 'flat-top' },
  { id: 'boardwalk', name: 'Boardwalk', difficulty: 'green', peak: 'flat-top' },
  { id: 'cannonball', name: 'Cannonball', difficulty: 'double-black', peak: 'flat-top' },
  { id: 'greenhorn', name: 'Greenhorn', difficulty: 'green', peak: 'flat-top' },
  { id: 'harolds-way', name: "Harold's Way", difficulty: 'black', peak: 'flat-top' },
  { id: 'kiddie-keg', name: 'Kiddie Keg', difficulty: 'blue', peak: 'flat-top' },
  { id: 'looky-looky', name: 'Looky Looky', difficulty: 'blue', peak: 'flat-top' },
  { id: 'lower-equalizer', name: 'Lower Equalizer', difficulty: 'blue', peak: 'flat-top' },
  { id: 'lower-maverick', name: 'Lower Maverick', difficulty: 'blue', peak: 'flat-top' },
  { id: 'lower-peacemaker', name: 'Lower Peacemaker', difficulty: 'green', peak: 'flat-top' },
  { id: 'lower-wonderbump', name: 'Lower Wonderbump', difficulty: 'black', peak: 'flat-top' },
  { id: 'middle-dude', name: 'Middle Dude', difficulty: 'blue', peak: 'flat-top' },
  { id: 'midway-traverse', name: 'Midway Traverse', difficulty: 'blue', peak: 'flat-top' },
  { id: 'powderkeg', name: 'Powderkeg', difficulty: 'black', peak: 'flat-top' },
  { id: 'quickdraw', name: 'Quickdraw', difficulty: 'black', peak: 'flat-top' },
  { id: 'racers-edge', name: "Racer's Edge", difficulty: 'black', peak: 'flat-top' },
  { id: 'racers-glade', name: "Racer's Glade", difficulty: 'black', peak: 'flat-top', isGlade: true },
  { id: 'showdown', name: 'Showdown', difficulty: 'black', peak: 'flat-top' },
  { id: 'stagecoach', name: 'Stagecoach', difficulty: 'green', peak: 'flat-top' },
  { id: 'svens-bend', name: "Sven's Bend", difficulty: 'black', peak: 'flat-top' },
  { id: 'upper-dude', name: 'Upper Dude', difficulty: 'blue', peak: 'flat-top' },
  { id: 'upper-equalizer', name: 'Upper Equalizer', difficulty: 'black', peak: 'flat-top' },
  { id: 'upper-maverick', name: 'Upper Maverick', difficulty: 'blue', peak: 'flat-top' },
  { id: 'upper-peacemaker', name: 'Upper Peacemaker', difficulty: 'green', peak: 'flat-top' },
  { id: 'upper-wonderbump', name: 'Upper Wonderbump', difficulty: 'black', peak: 'flat-top' },
  { id: 'whistle-pig', name: 'Whistle Pig', difficulty: 'blue', peak: 'flat-top' },
  { id: 'yoo-hoo', name: 'Yoo Hoo', difficulty: 'black', peak: 'flat-top' },
  { id: 'bear-claw', name: 'Bear Claw', difficulty: 'black', peak: 'west-end' },
  { id: 'bronco', name: 'Bronco', difficulty: 'blue', peak: 'west-end' },
  { id: 'cow-camp', name: 'Cow Camp', difficulty: 'black', peak: 'west-end' },
  { id: 'diversion', name: 'Diversion', difficulty: 'black', peak: 'west-end' },
  { id: 'hooker', name: 'Hooker', difficulty: 'black', peak: 'west-end' },
  { id: 'lower-hooligan', name: 'Lower Hooligan', difficulty: 'black', peak: 'west-end' },
  { id: 'lower-snowcloud', name: 'Lower Snowcloud', difficulty: 'blue', peak: 'west-end' },
  { id: 'lower-sweet-misery', name: 'Lower Sweet Misery', difficulty: 'black', peak: 'west-end' },
  { id: 'lower-thunderbird-glade', name: 'Lower Thunderbird Glade', difficulty: 'black', peak: 'west-end', isGlade: true },
  { id: 'mad-dog-glade', name: 'Mad Dog Glade', difficulty: 'black', peak: 'west-end', isGlade: true },
  { id: 'middle-snowcloud', name: 'Middle Snowcloud', difficulty: 'blue', peak: 'west-end' },
  { id: 'mudslide', name: 'Mudslide', difficulty: 'double-black', peak: 'west-end' },
  { id: 'red-eye', name: 'Red Eye', difficulty: 'blue', peak: 'west-end' },
  { id: 'second-thoughts', name: 'Second Thoughts', difficulty: 'black', peak: 'west-end' },
  { id: 'tenderfoot', name: 'Tenderfoot', difficulty: 'blue', peak: 'west-end' },
  { id: 'thunder-mountain-glade', name: 'Thunder Mountain Glade', difficulty: 'black', peak: 'west-end', isGlade: true },
  { id: 'upper-hooligan', name: 'Upper Hooligan', difficulty: 'black', peak: 'west-end' },
  { id: 'upper-snowcloud', name: 'Upper Snowcloud', difficulty: 'black', peak: 'west-end' },
  { id: 'upper-sweet-misery', name: 'Upper Sweet Misery', difficulty: 'black', peak: 'west-end' },
  { id: 'upper-thunderbird-glade', name: 'Upper Thunderbird Glade', difficulty: 'black', peak: 'west-end', isGlade: true },
  { id: 'way-out', name: 'Way Out', difficulty: 'black', peak: 'west-end' },
  { id: 'bottoms-up', name: "Bottom's Up", difficulty: 'green', peak: 'easy-rider' },
  { id: 'e-z', name: 'E-Z', difficulty: 'green', peak: 'easy-rider' },
  { id: 'lower-dude', name: 'Lower Dude', difficulty: 'green', peak: 'easy-rider' },
  { id: 'magic-forest', name: 'Magic Forest', difficulty: 'green', peak: 'easy-rider' },
  { id: 'whistle-pup', name: 'Whistle Pup', difficulty: 'green', peak: 'easy-rider' },
];
