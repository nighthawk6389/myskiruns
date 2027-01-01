import type { Trail, PeakData } from '../../../types';

// Donner Ski Ranch (Norden, California, on Donner Summit), from its trail map's PDF: the outlined
// strokes are the lines, and every run is a number in the map's key. Names are the key's ("Santuary"
// put right) and ratings the printed symbols on the map: a green circle, a blue square, a black
// diamond; the key's text colours Snow Catch, Hut Run and Trail Blazer otherwise. Castle Peak turns
// blue below Primrose Lane: one run, rated by its upper symbol, as in the key. Areas are the key's two
// lists, the front side and the back side.
// x/y/baseY/width are unused layout fields.
export const peaks: PeakData[] = [
  { id: 'front-side', name: 'Front Side', elevation: 7745, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'back-side', name: 'Back Side', elevation: 7725, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: 'barons-run', name: "Baron's Run", difficulty: 'green', peak: 'front-side' },
  { id: 'bucks-cutoff', name: "Buck's Cutoff", difficulty: 'black', peak: 'front-side' },
  { id: 'carters-corner', name: "Carter's Corner", difficulty: 'green', peak: 'front-side' },
  { id: 'corral', name: 'Corral', difficulty: 'green', peak: 'front-side' },
  { id: 'cowboy', name: 'Cowboy', difficulty: 'green', peak: 'front-side' },
  { id: 'cross-over', name: 'Cross Over', difficulty: 'blue', peak: 'front-side' },
  { id: 'ducks-quack', name: "Duck's Quack", difficulty: 'blue', peak: 'front-side' },
  { id: 'easy-street', name: 'Easy Street', difficulty: 'green', peak: 'front-side' },
  { id: 'easyrider', name: 'Easyrider', difficulty: 'green', peak: 'front-side' },
  { id: 'levi-run', name: 'Levi Run', difficulty: 'blue', peak: 'front-side' },
  { id: 'lower-sand-pit-road', name: 'Lower Sand Pit Road', difficulty: 'green', peak: 'front-side' },
  { id: 'molly-hogan', name: 'Molly Hogan', difficulty: 'black', peak: 'front-side' },
  { id: 'north-trail', name: 'North Trail', difficulty: 'blue', peak: 'front-side' },
  { id: 'not-so-private-road', name: 'Not So Private Road', difficulty: 'green', peak: 'front-side' },
  { id: 'palisades', name: 'Palisades', difficulty: 'black', peak: 'front-side' },
  { id: 'phils-run', name: "Phil's Run", difficulty: 'black', peak: 'front-side' },
  { id: 'powder-puff', name: 'Powder Puff', difficulty: 'green', peak: 'front-side' },
  { id: 'sand-pit-road', name: 'Sand Pit Road', difficulty: 'green', peak: 'front-side' },
  { id: 'side-saddle', name: 'Side Saddle', difficulty: 'blue', peak: 'front-side' },
  { id: 'snow-catch', name: 'Snow Catch', difficulty: 'green', peak: 'front-side' },
  { id: 'south-bowl', name: 'South Bowl', difficulty: 'blue', peak: 'front-side' },
  { id: 'south-bowl-road', name: 'South Bowl Road', difficulty: 'green', peak: 'front-side' },
  { id: 'st-pauli', name: 'St. Pauli', difficulty: 'blue', peak: 'front-side' },
  { id: 'the-face', name: 'The Face', difficulty: 'black', peak: 'front-side' },
  { id: 'turn-roger', name: 'Turn Roger', difficulty: 'blue', peak: 'front-side' },
  { id: 'wooly-noses', name: 'Wooly Noses', difficulty: 'black', peak: 'front-side' },
  { id: 'boomerang', name: 'Boomerang', difficulty: 'blue', peak: 'back-side' },
  { id: 'castle-peak', name: 'Castle Peak', difficulty: 'black', peak: 'back-side' },
  { id: 'cat-tracks', name: 'Cat Tracks', difficulty: 'blue', peak: 'back-side' },
  { id: 'crossunder', name: 'Crossunder', difficulty: 'green', peak: 'back-side' },
  { id: 'german-ridge', name: 'German Ridge', difficulty: 'blue', peak: 'back-side' },
  { id: 'half-pipe', name: 'Half Pipe', difficulty: 'black', peak: 'back-side' },
  { id: 'hut-run', name: 'Hut Run', difficulty: 'blue', peak: 'back-side' },
  { id: 'lakeview', name: 'Lakeview', difficulty: 'green', peak: 'back-side' },
  { id: 'lift-off', name: 'Lift Off', difficulty: 'black', peak: 'back-side' },
  { id: 'lylas-run', name: "Lyla's Run", difficulty: 'blue', peak: 'back-side' },
  { id: 'lytton', name: 'Lytton', difficulty: 'blue', peak: 'back-side' },
  { id: 'mertyls-cutoff', name: "Mertyl's Cutoff", difficulty: 'black', peak: 'back-side' },
  { id: 'powder-bumps', name: 'Powder & Bumps', difficulty: 'black', peak: 'back-side' },
  { id: 'primrose-lane', name: 'Primrose Lane', difficulty: 'green', peak: 'back-side' },
  { id: 'race-course', name: 'Race Course', difficulty: 'blue', peak: 'back-side' },
  { id: 'sanctuary', name: 'Sanctuary', difficulty: 'green', peak: 'back-side' },
  { id: 'side-winder', name: 'Side Winder', difficulty: 'black', peak: 'back-side' },
  { id: 'skyline', name: 'Skyline', difficulty: 'green', peak: 'back-side' },
  { id: 'split-rock', name: 'Split Rock', difficulty: 'blue', peak: 'back-side' },
  { id: 'spring-board', name: 'Spring Board', difficulty: 'blue', peak: 'back-side' },
  { id: 'starliner', name: 'Starliner', difficulty: 'black', peak: 'back-side' },
  { id: 'starrs-route', name: "Starr's Route", difficulty: 'black', peak: 'back-side' },
  { id: 'sun-slide', name: 'Sun Slide', difficulty: 'blue', peak: 'back-side' },
  { id: 'the-gully', name: 'The Gully', difficulty: 'black', peak: 'back-side' },
  { id: 'trail-blazer', name: 'Trail Blazer', difficulty: 'blue', peak: 'back-side' },
  { id: 'vanishing-point', name: 'Vanishing Point', difficulty: 'black', peak: 'back-side' },
];
