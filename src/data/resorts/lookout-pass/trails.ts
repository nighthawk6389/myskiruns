import type { Trail, PeakData } from '../../../types';

// Lookout Pass (Mullan, Idaho, on the Montana line), from its trail map brochure's PDF: the front side
// (Eagle Peak and Runt Mountain) and the inset of the Northstar side, a panel each; the strokes are the
// lines. Names are the map's and ratings its printed symbols: a green circle, a blue square, one or two
// black diamonds. Bigfoot Skiway, Desperado, Eagle's Flight, Olympia and Rainbow Ridge turn green at
// their foot, Coyote blue: each is one run, rated by its upper symbol. The three terrain parks have no
// rating on the map: blue. The glades have no line: markers. Areas are the lifts the resort's snow
// report lists the runs under.
// x/y/baseY/width are unused layout fields.
export const peaks: PeakData[] = [
  { id: 'eagle-peak', name: 'Eagle Peak Quad', elevation: 6150, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'timberwolf', name: 'Timberwolf Triple', elevation: 5650, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'peak-1', name: 'Peak 1 Quad', elevation: 5650, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'northstar', name: 'Northstar Double', elevation: 5650, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'success', name: 'Success Triple', elevation: 4813, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: 'badger', name: 'Badger', difficulty: 'black', peak: 'eagle-peak' },
  { id: 'bigfoot-glades', name: 'Bigfoot Glades', difficulty: 'black', peak: 'eagle-peak', isGlade: true },
  { id: 'bigfoot-skiway', name: 'Bigfoot Skiway', difficulty: 'blue', peak: 'eagle-peak' },
  { id: 'coyote', name: 'Coyote', difficulty: 'black', peak: 'eagle-peak' },
  { id: 'desperado', name: 'Desperado', difficulty: 'blue', peak: 'eagle-peak' },
  { id: 'eagles-flight', name: "Eagle's Flight", difficulty: 'blue', peak: 'eagle-peak' },
  { id: 'eldorado', name: 'Eldorado', difficulty: 'blue', peak: 'eagle-peak' },
  { id: 'elkhorn', name: 'Elkhorn', difficulty: 'black', peak: 'eagle-peak' },
  { id: 'ironheart', name: 'Ironheart', difficulty: 'black', peak: 'eagle-peak' },
  { id: 'olympia', name: 'Olympia', difficulty: 'blue', peak: 'eagle-peak' },
  { id: 'parachute', name: 'Parachute', difficulty: 'black', peak: 'eagle-peak' },
  { id: 'paradise-glades', name: 'Paradise Glades', difficulty: 'black', peak: 'eagle-peak', isGlade: true },
  { id: 'rubicon', name: 'Rubicon', difficulty: 'black', peak: 'eagle-peak' },
  { id: 'skadi', name: 'Skadi', difficulty: 'blue', peak: 'eagle-peak' },
  { id: 'thunder-glades', name: 'Thunder Glades', difficulty: 'black', peak: 'eagle-peak', isGlade: true },
  { id: 'thunderbird', name: 'Thunderbird', difficulty: 'black', peak: 'eagle-peak' },
  { id: 'buffalo-gulch-glades', name: 'Buffalo Gulch Glades', difficulty: 'double-black', peak: 'timberwolf', isGlade: true },
  { id: 'cloud-9', name: 'Cloud 9', difficulty: 'blue', peak: 'timberwolf' },
  { id: 'dilly-dally-alley', name: 'Dilly Dally Alley', difficulty: 'blue', peak: 'timberwolf' },
  { id: 'get-back', name: 'Get Back', difficulty: 'green', peak: 'timberwolf' },
  { id: 'keystone', name: 'Keystone', difficulty: 'blue', peak: 'timberwolf' },
  { id: 'meadows-glades', name: 'Meadows Glades', difficulty: 'black', peak: 'timberwolf', isGlade: true },
  { id: 'r2c2', name: 'R2C2', difficulty: 'green', peak: 'timberwolf' },
  { id: 'rainbow-ridge', name: 'Rainbow Ridge', difficulty: 'blue', peak: 'timberwolf' },
  { id: 'sundance', name: 'Sundance', difficulty: 'black', peak: 'timberwolf' },
  { id: 'tamarack', name: 'Tamarack', difficulty: 'green', peak: 'timberwolf' },
  { id: 'that-way', name: 'That Way', difficulty: 'green', peak: 'timberwolf' },
  { id: 'this-way', name: 'This Way', difficulty: 'green', peak: 'timberwolf' },
  { id: 'whitetail', name: 'Whitetail', difficulty: 'black', peak: 'timberwolf' },
  { id: 'black-bear', name: 'Black Bear', difficulty: 'blue', peak: 'peak-1' },
  { id: 'bonanza', name: 'Bonanza', difficulty: 'blue', peak: 'peak-1' },
  { id: 'copper', name: 'Copper', difficulty: 'black', peak: 'peak-1' },
  { id: 'copper-spur', name: 'Copper Spur', difficulty: 'blue', peak: 'peak-1' },
  { id: 'exit-0', name: 'Exit 0', difficulty: 'blue', peak: 'peak-1' },
  { id: 'gold', name: 'Gold', difficulty: 'blue', peak: 'peak-1' },
  { id: 'golden-eagle', name: 'Golden Eagle', difficulty: 'blue', peak: 'peak-1' },
  { id: 'grub-stake', name: 'Grub Stake', difficulty: 'green', peak: 'peak-1' },
  { id: 'hoot-owl', name: 'Hoot Owl', difficulty: 'blue', peak: 'peak-1' },
  { id: 'huckleberry-jam-terrain-park', name: 'Huckleberry Jam Terrain Park', difficulty: 'blue', peak: 'peak-1', isTerrainPark: true },
  { id: 'huckleberry-ridge', name: 'Huckleberry Ridge', difficulty: 'green', peak: 'peak-1' },
  { id: 'idaho-face', name: 'Idaho Face', difficulty: 'black', peak: 'peak-1' },
  { id: 'interstate', name: 'Interstate', difficulty: 'blue', peak: 'peak-1' },
  { id: 'last-chance-glades', name: 'Last Chance Glades', difficulty: 'black', peak: 'peak-1', isGlade: true },
  { id: 'lucky-friday-glades', name: 'Lucky Friday Glades', difficulty: 'black', peak: 'peak-1', isGlade: true },
  { id: 'montana-face', name: 'Montana Face', difficulty: 'black', peak: 'peak-1' },
  { id: 'moose-lips', name: 'Moose Lips', difficulty: 'blue', peak: 'peak-1' },
  { id: 'niagara', name: 'Niagara', difficulty: 'black', peak: 'peak-1' },
  { id: 'progression-park', name: 'Progression Park', difficulty: 'blue', peak: 'peak-1', isTerrainPark: true },
  { id: 'quicksilver', name: 'Quicksilver', difficulty: 'blue', peak: 'peak-1' },
  { id: 'rolling-thunder', name: 'Rolling Thunder', difficulty: 'blue', peak: 'peak-1', isTerrainPark: true },
  { id: 'silver', name: 'Silver', difficulty: 'blue', peak: 'peak-1' },
  { id: 'silver-gold-glades', name: 'Silver & Gold Glades', difficulty: 'black', peak: 'peak-1', isGlade: true },
  { id: 'silver-spur', name: 'Silver Spur', difficulty: 'blue', peak: 'peak-1' },
  { id: 'big-dipper', name: 'Big Dipper', difficulty: 'black', peak: 'northstar' },
  { id: 'hercules', name: 'Hercules', difficulty: 'black', peak: 'northstar' },
  { id: 'marmot', name: 'Marmot', difficulty: 'blue', peak: 'northstar' },
  { id: 'purgatory', name: 'Purgatory', difficulty: 'black', peak: 'northstar' },
  { id: 'red-dog', name: 'Red Dog', difficulty: 'blue', peak: 'northstar' },
  { id: 'success', name: 'Success', difficulty: 'green', peak: 'success' },
];
