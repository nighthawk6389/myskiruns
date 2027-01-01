import type { Trail, PeakData } from '../../../types';

// Magic Mountain (Londonderry, Vermont), from its trail map of December 2025, the one on its site in January
// 2027. Names and ratings are the map's own, each on a tag laid on its run: a green circle, a blue square, a
// black diamond, two black diamonds. A blue square with a black diamond in it (Trick, Upper Wizard) is blue, as
// the resort's snow report (report.json) has it. Glades are the eleven the resort counts on its map. Areas are
// the lifts the runs are reached from.
// x/y/baseY/width are unused layout fields.
export const peaks: PeakData[] = [
  { id: 'summit', name: 'Red Chair & Black Line Quad', elevation: 2850, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'green', name: 'Green Chair', elevation: 2185, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'learning', name: 'Abracadabra & the learning area', elevation: 1504, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: 'bailout', name: 'Bailout', difficulty: 'blue', peak: 'summit' },
  { id: 'betwixt', name: 'Betwixt', difficulty: 'green', peak: 'summit' },
  { id: 'black-line', name: 'Black Line', difficulty: 'double-black', peak: 'summit' },
  { id: 'black-magic', name: 'Black Magic', difficulty: 'double-black', peak: 'summit' },
  { id: 'broomstick', name: 'Broomstick', difficulty: 'black', peak: 'summit' },
  { id: 'enchanted-forest', name: 'Enchanted Forest', difficulty: 'green', peak: 'summit' },
  { id: 'goniff-glade', name: 'Goniff Glade', difficulty: 'double-black', peak: 'summit', isGlade: true },
  { id: 'heart-of-magician', name: 'Heart of Magician', difficulty: 'black', peak: 'summit' },
  { id: 'link', name: 'Link', difficulty: 'blue', peak: 'summit' },
  { id: 'lower-magician', name: 'Lower Magician', difficulty: 'green', peak: 'summit' },
  { id: 'lower-wizard', name: 'Lower Wizard', difficulty: 'blue', peak: 'summit' },
  { id: 'magician', name: 'Magician', difficulty: 'double-black', peak: 'summit' },
  { id: 'medium', name: 'Medium', difficulty: 'blue', peak: 'summit' },
  { id: 'pitch-black', name: 'Pitch Black', difficulty: 'double-black', peak: 'summit' },
  { id: 'pixie-dust', name: 'Pixie Dust', difficulty: 'blue', peak: 'summit', isGlade: true },
  { id: 'potter', name: 'Potter', difficulty: 'black', peak: 'summit' },
  { id: 'red-line', name: 'Red Line', difficulty: 'double-black', peak: 'summit' },
  { id: 'slide-of-hans', name: 'Slide of Hans', difficulty: 'double-black', peak: 'summit' },
  { id: 'sorcerer', name: 'Sorcerer', difficulty: 'black', peak: 'summit' },
  { id: 'seance', name: 'Séance', difficulty: 'black', peak: 'summit', isGlade: true },
  { id: 'talisman', name: 'Talisman', difficulty: 'black', peak: 'summit' },
  { id: 'the-hallows', name: 'The Hallows', difficulty: 'black', peak: 'summit', isGlade: true },
  { id: 'the-wardrobe', name: 'The Wardrobe', difficulty: 'double-black', peak: 'summit', isGlade: true },
  { id: 'trick', name: 'Trick', difficulty: 'blue', peak: 'summit' },
  { id: 'twilight-zone', name: 'Twilight Zone', difficulty: 'double-black', peak: 'summit', isGlade: true },
  { id: 'up-your-sleeve', name: 'Up Your Sleeve', difficulty: 'blue', peak: 'summit' },
  { id: 'upper-magic-carpet', name: 'Upper Magic Carpet', difficulty: 'green', peak: 'summit' },
  { id: 'upper-wizard', name: 'Upper Wizard', difficulty: 'blue', peak: 'summit' },
  { id: 'voodoo', name: 'Voodoo', difficulty: 'double-black', peak: 'summit', isGlade: true },
  { id: 'white-out', name: 'White Out', difficulty: 'blue', peak: 'summit' },
  { id: 'witch', name: 'Witch', difficulty: 'double-black', peak: 'summit' },
  { id: '33rd-3rd', name: '33rd & 3rd', difficulty: 'green', peak: 'green' },
  { id: 'carumba', name: 'Carumba', difficulty: 'blue', peak: 'green' },
  { id: 'disappearing-act', name: 'Disappearing Act', difficulty: 'black', peak: 'green', isGlade: true },
  { id: 'green-line', name: 'Green Line', difficulty: 'double-black', peak: 'green' },
  { id: 'hocus-pocus', name: 'Hocus Pocus', difficulty: 'green', peak: 'green' },
  { id: 'kinderspiel', name: 'Kinderspiel', difficulty: 'green', peak: 'green' },
  { id: 'lower-magic-carpet', name: 'Lower Magic Carpet', difficulty: 'green', peak: 'green' },
  { id: 'lower-redline', name: 'Lower Redline', difficulty: 'green', peak: 'green' },
  { id: 'mystery', name: 'Mystery', difficulty: 'blue', peak: 'green' },
  { id: 'phoenix', name: 'Phoenix', difficulty: 'blue', peak: 'green' },
  { id: 'show-off', name: 'Show-Off', difficulty: 'blue', peak: 'green' },
  { id: 'thorners-corner', name: "Thorner's Corner", difficulty: 'blue', peak: 'green' },
  { id: 'trudys-run', name: "Trudy's Run", difficulty: 'green', peak: 'green' },
  { id: 'vertigo', name: 'Vertigo', difficulty: 'blue', peak: 'green' },
  { id: 'wand', name: 'Wand', difficulty: 'green', peak: 'green' },
  { id: 'warlock', name: 'Warlock', difficulty: 'double-black', peak: 'green', isGlade: true },
  { id: 'white-kitten', name: 'White Kitten', difficulty: 'blue', peak: 'green', isGlade: true },
  { id: 'white-tiger', name: 'White Tiger', difficulty: 'double-black', peak: 'green', isGlade: true },
  { id: 'abracadabra', name: 'Abracadabra', difficulty: 'green', peak: 'learning' },
  { id: 'little-dipper', name: 'Little Dipper', difficulty: 'green', peak: 'learning' },
  { id: 'rabbit-run', name: 'Rabbit Run', difficulty: 'green', peak: 'learning' },
];
