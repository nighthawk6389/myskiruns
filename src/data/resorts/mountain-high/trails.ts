import type { Trail, PeakData } from '../../../types';

// Mountain High (Wrightwood, California), from the resort's two trail maps of 2019, painted by
// James Niehues: the East and West Resorts on one, the North Resort on the other. They name 59
// runs, the number ski sites give for it. Every line was read on zoomed crops (names.py) and routed
// along the drawn one. Names are as the map prints them; the dashes seen inside some are the
// run's own line between two words. Ratings are the printed symbols, two diamonds expert;
// Howard's Run has a blue square by its name and a green dot on its lower half: the harder.
// Areas are the three resorts of one ticket, with each one's height as its map of 2017-18 prints
// it. x/y/baseY/width are unused layout fields.
export const peaks: PeakData[] = [
  { id: 'east', name: 'East Resort', elevation: 8200, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'west', name: 'West Resort', elevation: 8000, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'north', name: 'North Resort', elevation: 7800, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: 'boardwalk', name: 'Boardwalk', difficulty: 'green', peak: 'east' },
  { id: 'canyon', name: 'Canyon', difficulty: 'blue', peak: 'east' },
  { id: 'catalina', name: 'Catalina', difficulty: 'green', peak: 'east' },
  { id: 'colt-45', name: 'Colt .45', difficulty: 'black', peak: 'east' },
  { id: 'cut-off', name: 'Cut Off', difficulty: 'blue', peak: 'east' },
  { id: 'first-tracks', name: 'First Tracks', difficulty: 'green', peak: 'east' },
  { id: 'goldrush', name: 'Goldrush', difficulty: 'blue', peak: 'east' },
  { id: 'magnum', name: 'Magnum', difficulty: 'black', peak: 'east' },
  { id: 'olympic-bowl', name: 'Olympic Bowl', difficulty: 'double-black', peak: 'east' },
  { id: 'rangers', name: 'Rangers', difficulty: 'blue', peak: 'east' },
  { id: 'route-66', name: 'Route 66', difficulty: 'blue', peak: 'east' },
  { id: 'sepps', name: "Sepps'", difficulty: 'blue', peak: 'east' },
  { id: 'stampede', name: 'Stampede', difficulty: 'blue', peak: 'east' },
  { id: 'sundance', name: 'Sundance', difficulty: 'black', peak: 'east' },
  { id: 'sunset', name: 'Sunset', difficulty: 'green', peak: 'east' },
  { id: 'wildcard', name: 'Wildcard', difficulty: 'black', peak: 'east' },
  { id: 'back-fire', name: 'Back Fire', difficulty: 'black', peak: 'west' },
  { id: 'backdraft', name: 'Backdraft', difficulty: 'black', peak: 'west' },
  { id: 'borderline', name: 'Borderline', difficulty: 'blue', peak: 'west' },
  { id: 'burn-out', name: 'Burn Out', difficulty: 'blue', peak: 'west' },
  { id: 'calamity', name: 'Calamity', difficulty: 'black', peak: 'west' },
  { id: 'catch-ya-later', name: 'Catch Ya Later', difficulty: 'blue', peak: 'west' },
  { id: 'conquest', name: 'Conquest', difficulty: 'blue', peak: 'west' },
  { id: 'creek-side', name: 'Creek Side', difficulty: 'green', peak: 'west' },
  { id: 'crest-trail', name: 'Crest Trail', difficulty: 'blue', peak: 'west' },
  { id: 'cruiser', name: 'Cruiser', difficulty: 'green', peak: 'west' },
  { id: 'dragon', name: 'Dragon', difficulty: 'black', peak: 'west' },
  { id: 'drop-in', name: 'Drop In', difficulty: 'black', peak: 'west' },
  { id: 'easy-street', name: 'Easy Street', difficulty: 'green', peak: 'west' },
  { id: 'freefall', name: 'Freefall', difficulty: 'black', peak: 'west' },
  { id: 'gunslinger', name: 'Gunslinger', difficulty: 'black', peak: 'west' },
  { id: 'headwall', name: 'Headwall', difficulty: 'black', peak: 'west' },
  { id: 'hot-shot', name: 'Hot Shot', difficulty: 'black', peak: 'west' },
  { id: 'hunts', name: 'Hunts', difficulty: 'black', peak: 'west' },
  { id: 'inferno-ridge', name: 'Inferno Ridge', difficulty: 'black', peak: 'west' },
  { id: 'lower-chisolm', name: 'Lower Chisolm', difficulty: 'blue', peak: 'west' },
  { id: 'o2', name: 'O2', difficulty: 'black', peak: 'west' },
  { id: 'pipeline', name: 'Pipeline', difficulty: 'blue', peak: 'west' },
  { id: 'silverspur', name: 'Silverspur', difficulty: 'black', peak: 'west' },
  { id: 'smokeout', name: 'Smokeout', difficulty: 'blue', peak: 'west' },
  { id: 'sunnyside', name: 'Sunnyside', difficulty: 'green', peak: 'west' },
  { id: 'the-pocket', name: 'The Pocket', difficulty: 'blue', peak: 'west' },
  { id: 'the-wedge', name: 'The Wedge', difficulty: 'blue', peak: 'west' },
  { id: 'trestles', name: 'Trestles', difficulty: 'black', peak: 'west' },
  { id: 'upper-chisolm', name: 'Upper Chisolm', difficulty: 'blue', peak: 'west' },
  { id: 'vertigo', name: 'Vertigo', difficulty: 'double-black', peak: 'west' },
  { id: 'wild-fire', name: 'Wild Fire', difficulty: 'black', peak: 'west' },
  { id: 'woodworth-gulch', name: 'Woodworth Gulch', difficulty: 'green', peak: 'west' },
  { id: 'wyatt', name: 'Wyatt', difficulty: 'blue', peak: 'west' },
  { id: 'cascade', name: 'Cascade', difficulty: 'blue', peak: 'north' },
  { id: 'diamondback', name: 'Diamondback', difficulty: 'blue', peak: 'north' },
  { id: 'howards-run', name: "Howard's Run", difficulty: 'blue', peak: 'north' },
  { id: 'lower-round-a-bout', name: 'Lower Round-A-Bout', difficulty: 'green', peak: 'north' },
  { id: 'purgatory', name: 'Purgatory', difficulty: 'green', peak: 'north' },
  { id: 'round-a-bout', name: 'Round-A-Bout', difficulty: 'green', peak: 'north' },
  { id: 'show-off', name: 'Show Off', difficulty: 'blue', peak: 'north' },
  { id: 'ski-more-highway', name: 'Ski More Highway', difficulty: 'green', peak: 'north' },
  { id: 'solitude', name: 'Solitude', difficulty: 'blue', peak: 'north' },
  { id: 'waags-woe', name: "Waag's Woe", difficulty: 'blue', peak: 'north' },
];
