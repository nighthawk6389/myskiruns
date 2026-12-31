import type { Trail, PeakData } from '../../../types';

// Mont-Sainte-Anne's two current trail maps (mont-sainte-anne.com's trail
// maps page), on three panels: the south side (December 2026), the north
// and west sides (January 2024, the one the page still links), and the plan
// of the summit printed in that one's corner. Names as printed, the south
// side's as in the list under its map. Ratings are the printed symbols: a
// circle easy, a square difficult, a black square very difficult, two of
// them extreme. A run whose line changes colour keeps one rating: La Crête
// and La Montmorency are black with a blue foot, La Grande Ouest blue with
// a black top, each as the resort's lists rate it. L'Archipel is blue on
// the map and black in the resort's trail report. La Passe à Pierrot, a
// thin green line, is on the map and in neither list. Glades are the runs
// with a tree on their line. Areas are the maps' three sides; all start at
// the summit, whose 2,625 ft is the top of each.
// x/y/baseY/width are unused layout fields.
export const peaks: PeakData[] = [
  { id: 'south', name: 'South Side', elevation: 2625, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'north', name: 'North Side', elevation: 2625, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'west', name: 'West Side', elevation: 2625, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: 'lalouette', name: "L'Alouette", difficulty: 'blue', peak: 'south' },
  { id: 'lantre-du-dragon', name: "L'Antre du Dragon", difficulty: 'blue', peak: 'south' },
  { id: 'lenvolee', name: "L'Envolée", difficulty: 'green', peak: 'south' },
  { id: 'lespoir', name: "L'Espoir", difficulty: 'black', peak: 'south' },
  { id: 'lexpress', name: "L'Express", difficulty: 'blue', peak: 'south' },
  { id: 'loie-blanche', name: "L'Oie Blanche", difficulty: 'green', peak: 'south' },
  { id: 'lorleans', name: "L'Orléans", difficulty: 'blue', peak: 'south' },
  { id: 'lecoliere', name: "L'Écolière", difficulty: 'green', peak: 'south' },
  { id: 'lerabliere', name: "L'Érablière", difficulty: 'blue', peak: 'south' },
  { id: 'la-beaupre', name: 'La Beaupré', difficulty: 'blue', peak: 'south' },
  { id: 'la-beauregard', name: 'La Beauregard', difficulty: 'black', peak: 'south' },
  { id: 'la-belle', name: 'La Belle', difficulty: 'black', peak: 'south', isGlade: true },
  { id: 'la-brunelle', name: 'La Brunelle', difficulty: 'double-black', peak: 'south', isGlade: true },
  { id: 'la-buissoniere', name: 'La Buissonière', difficulty: 'black', peak: 'south' },
  { id: 'la-bete', name: 'La Bête', difficulty: 'double-black', peak: 'south' },
  { id: 'la-cachette', name: 'La Cachette', difficulty: 'blue', peak: 'south', isGlade: true },
  { id: 'la-connexion', name: 'La Connexion', difficulty: 'black', peak: 'south' },
  { id: 'la-crete', name: 'La Crête', difficulty: 'black', peak: 'south' },
  { id: 'la-dolce-vita', name: 'La Dolce Vita', difficulty: 'green', peak: 'south' },
  { id: 'la-domino', name: 'La Domino', difficulty: 'green', peak: 'south' },
  { id: 'la-familiale', name: 'La Familiale', difficulty: 'green', peak: 'south' },
  { id: 'la-gondoleuse-bas', name: 'La Gondoleuse-Bas', difficulty: 'blue', peak: 'south' },
  { id: 'la-gondoleuse-haut', name: 'La Gondoleuse-Haut', difficulty: 'double-black', peak: 'south' },
  { id: 'la-grande-allee', name: 'La Grande Allée', difficulty: 'green', peak: 'south' },
  { id: 'la-juvenile', name: 'La Juvénile', difficulty: 'green', peak: 'south' },
  { id: 'la-miche', name: 'La Miche', difficulty: 'blue', peak: 'south' },
  { id: 'la-montmorency', name: 'La Montmorency', difficulty: 'black', peak: 'south' },
  { id: 'la-p-a-rousseau', name: 'La P-A Rousseau', difficulty: 'double-black', peak: 'south' },
  { id: 'la-palette', name: 'La Palette', difficulty: 'blue', peak: 'south', isGlade: true },
  { id: 'la-passe-a-alex', name: 'La Passe à Alex', difficulty: 'green', peak: 'south' },
  { id: 'la-passe-a-pierrot', name: 'La Passe à Pierrot', difficulty: 'green', peak: 'south' },
  { id: 'la-pichard', name: 'La Pichard', difficulty: 'blue', peak: 'south' },
  { id: 'la-pionniere', name: 'La Pionnière', difficulty: 'black', peak: 'south' },
  { id: 'la-rigolo', name: 'La Rigolo', difficulty: 'blue', peak: 'south', isGlade: true },
  { id: 'la-saint-laurent', name: 'La Saint-Laurent', difficulty: 'double-black', peak: 'south' },
  { id: 'la-super-s', name: 'La Super « S »', difficulty: 'double-black', peak: 'south' },
  { id: 'la-tourmente', name: 'La Tourmente', difficulty: 'blue', peak: 'south' },
  { id: 'la-traverse', name: 'La Traverse', difficulty: 'blue', peak: 'south' },
  { id: 'la-yahoo', name: 'La Yahoo', difficulty: 'black', peak: 'south', isGlade: true },
  { id: 'la-s', name: 'La « S »', difficulty: 'double-black', peak: 'south' },
  { id: 'le-canyon', name: 'Le Canyon', difficulty: 'double-black', peak: 'south' },
  { id: 'le-corridor', name: 'Le Corridor', difficulty: 'blue', peak: 'south' },
  { id: 'le-court-vallon', name: 'Le Court Vallon', difficulty: 'blue', peak: 'south' },
  { id: 'le-gros-vallon', name: 'Le Gros Vallon', difficulty: 'blue', peak: 'south' },
  { id: 'les-sept-chutes', name: 'Les Sept-Chutes', difficulty: 'double-black', peak: 'south' },
  { id: 'les-ilots', name: 'Les Îlots', difficulty: 'blue', peak: 'south', isGlade: true },
  { id: 'munster', name: 'Munster', difficulty: 'black', peak: 'south', isGlade: true },
  { id: 'premiere-glisse', name: 'Première Glisse', difficulty: 'green', peak: 'south' },
  { id: 'schnell', name: 'Schnell', difficulty: 'black', peak: 'south', isGlade: true },
  { id: 'triumph', name: 'Triumph', difficulty: 'double-black', peak: 'south', isGlade: true },
  { id: 'lanore', name: "L'Anore", difficulty: 'blue', peak: 'north' },
  { id: 'larchipel', name: "L'Archipel", difficulty: 'blue', peak: 'north' },
  { id: 'lescapade', name: "L'Escapade", difficulty: 'green', peak: 'north' },
  { id: 'lespresso', name: "L'Espresso", difficulty: 'blue', peak: 'north' },
  { id: 'la-belanger', name: 'La Bélanger', difficulty: 'blue', peak: 'north' },
  { id: 'la-ferreolaise', name: 'La Ferréolaise', difficulty: 'green', peak: 'north' },
  { id: 'la-foret-enchantee', name: 'La Forêt Enchantée', difficulty: 'green', peak: 'north', isGlade: true },
  { id: 'la-melanie-turgeon', name: 'La Mélanie Turgeon', difficulty: 'black', peak: 'north' },
  { id: 'la-paradeuse', name: 'La Paradeuse', difficulty: 'blue', peak: 'north' },
  { id: 'la-pente-douce', name: 'La Pente Douce', difficulty: 'green', peak: 'north' },
  { id: 'la-premiere-neige', name: 'La Première Neige', difficulty: 'blue', peak: 'north' },
  { id: 'la-printaniere', name: 'La Printanière', difficulty: 'blue', peak: 'north' },
  { id: 'la-quanik', name: 'La Quanik', difficulty: 'blue', peak: 'north' },
  { id: 'la-sidney-dawes', name: 'La Sidney-Dawes', difficulty: 'blue', peak: 'north', isGlade: true },
  { id: 'la-soumande', name: 'La Soumande', difficulty: 'blue', peak: 'north' },
  { id: 'la-vital-roy', name: 'La Vital-Roy', difficulty: 'blue', peak: 'north', isGlade: true },
  { id: 'le-chemin-du-roy', name: 'Le Chemin du Roy', difficulty: 'green', peak: 'north' },
  { id: 'lamaroq', name: "L'Amaroq", difficulty: 'black', peak: 'west' },
  { id: 'la-grande-ouest', name: 'La Grande Ouest', difficulty: 'blue', peak: 'west' },
  { id: 'la-nipivik', name: 'La Nipivik', difficulty: 'blue', peak: 'west' },
  { id: 'la-passe-a-gio', name: 'La Passe à Gio', difficulty: 'blue', peak: 'west' },
  { id: 'le-sentier-des-bouleaux', name: 'Le Sentier des Bouleaux', difficulty: 'blue', peak: 'west' },
];
