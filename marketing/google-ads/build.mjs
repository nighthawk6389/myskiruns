// Build the site's Google Ads campaign as Google Ads Editor import files.
//
//   npm run ads:build
//
// Inputs: the resorts in src/resorts.ts with their trail counts
// (src/data/resorts/<id>/trails.ts), and the campaign below: settings, ad
// text, keywords, negatives and assets. Output: editor/1-campaigns.csv ...
// editor/9-structured-snippets.csv, numbered in import order (README.md,
// "Importing"), and preview.md, every ad and keyword for reading.
//
// Every text is checked against Google's limits before anything is written
// (headlines 30 characters, descriptions 90, display paths 15, sitelink text
// 25 and its descriptions 35, callouts and snippet values 25); where a line
// lists alternatives, the first that fits is used. A negative keyword that
// would block one of its own campaign's keywords stops the build, and so does
// a resort in src/resorts.ts without an entry in RESORT_ADS, so a new resort
// can't be left out of the campaign.
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { RESORTS } from '../../src/resorts.ts';

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = join(HERE, 'editor');
const SITE = 'https://www.myskiruns.app/';

// ---------------------------------------------------------------- settings
// What the CSVs can't set (location option, AI Max, automatically created
// assets, EU political ads) is set by hand: README.md, "Settings".

// the eastern resorts' ads get links to one another (EAST_SITELINKS), not to the Rockies
const EAST = new Set(['Vermont', 'New York', 'New Hampshire', 'Maine', 'West Virginia', 'Michigan', 'Minnesota',
  'Quebec']);
// states and provinces east to west, for lists in ads (others go last)
const REGION_ORDER = ['Vermont', 'New York', 'New Hampshire', 'Maine', 'Quebec', 'West Virginia', 'Michigan', 'Minnesota', 'Colorado',
  'New Mexico', 'Wyoming', 'Montana', 'Utah', 'Idaho', 'California', 'Oregon', 'Washington', 'Alberta', 'British Columbia', 'Alaska'];

// budget: dollars a day. utm: the campaign's name in its ad links (utm_campaign)
const CAMPAIGNS = [
  // resort trail-map searches, one ad group per resort. The links keep the name
  // the campaign started with, so its visits stay under one name in the reports
  { key: 'maps', name: 'Trail Maps', budget: 5, cpcLimit: 1, languages: 'en', utm: 'trail-maps-west' },
  // people looking for a way to track their runs, at any resort
  { key: 'tracker', name: 'Ski Run Tracker', budget: 2, cpcLimit: 1.5, languages: 'en', utm: 'ski-run-tracker' },
];

const LOCATIONS = [
  { id: 2840, name: 'United States' },
  { id: 2124, name: 'Canada' },
];

// ------------------------------------------------------------ resort ads
// short: the resort's name in tight headlines ("Ski Every Run at Smuggs").
// path: display path 1 (myskiruns.app/<path>/Trail-Map).
// area: a headline about the resort's own terrain, from its trail list.
// names: what people call the resort when it can't mean anything else; the
//   first gets the full keyword set (keywordsFor), the rest "<name> trail map"
//   and "<name> ski map".
// keywords: more, as [text, 'exact' | 'phrase']; ambiguous bare names
//   ("keystone", "park city") only as exact "trail map" searches, which a
//   winter campaign mostly gets from skiers.
// negatives: other things the names mean (towns, parks, roads, hikes).
const RESORT_ADS = {
  killington: {
    short: 'Killington',
    path: 'Killington',
    area: 'Skye Peak to Bear Mountain',
    names: ['killington'],
    negatives: ['pico', 'long trail', 'appalachian trail', 'bucklin'],
  },
  stowe: {
    short: 'Stowe',
    path: 'Stowe',
    area: 'Mt. Mansfield & Spruce Peak',
    names: ['stowe', 'stowe mountain'],
    negatives: ['recreation path', 'rec path', 'cady hill', 'adams camp'],
  },
  okemo: {
    short: 'Okemo',
    path: 'Okemo',
    area: 'Okemo and Jackson Gore',
    names: ['okemo'],
  },
  sugarbush: {
    short: 'Sugarbush',
    path: 'Sugarbush',
    area: 'Lincoln Peak & Mt. Ellen',
    names: ['sugarbush'],
    negatives: ['farm', 'maple', 'sugarhouse', 'sugaring'],
  },
  'jay-peak': {
    short: 'Jay Peak',
    path: 'Jay-Peak',
    area: 'Jay Peak Trails and Glades',
    names: ['jay peak'],
    negatives: ['pump house', 'long trail'],
  },
  'bolton-valley': {
    short: 'Bolton Valley',
    path: 'Bolton-Valley',
    area: 'Vista Peak to Timberline',
    names: ['bolton valley', 'bolton valley resort'],
    keywords: [
      ['bolton valley ski runs', 'phrase'],
      ['bolton valley glades', 'phrase'],
      ['bolton valley night skiing map', 'phrase'],
    ],
    negatives: ['nordic', 'cross country', 'backcountry', 'bike park', 'mountain biking', 'bike', 'summer', 'hiking', 'falls', 'potholes', 'uphill', 'wedding',
      'lift tickets', 'lodging', 'hotel', 'condo', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'road conditions', 'season pass'],
  },
  pico: {
    short: 'Pico Mountain',
    path: 'Pico-Mountain',
    area: 'Little Pico to Outpost',
    names: ['pico mountain', 'pico mountain vermont', 'pico'],
    keywords: [
      ['pico mountain ski runs', 'phrase'],
      ['pico vermont ski map', 'phrase'],
      ['pico mountain glades', 'phrase'],
    ],
    // the volcano in the Azores and the trails to the shelter and the peak, and the other things of that name
    negatives: ['azores', 'portugal', 'volcano', 'island', 'hiking', 'hike', 'climb', 'long trail', 'appalachian trail', 'shelter', 'boulevard', 'de gallo',
      'projector', 'vr', 'fitness center', 'uphill', 'summer', 'bike', 'lodging', 'hotel', 'condo', 'wedding', 'real estate', 'jobs', 'webcam',
      'weather', 'snow report', 'lift tickets', 'season pass'],
  },
  'mad-river-glen': {
    short: 'Mad River',
    path: 'Mad-River-Glen',
    area: 'Single Chair & Sunnyside',
    // bare "mad river" is a river, a canoe maker and Ohio's Mad River Mountain
    names: ['mad river glen', 'mad river glen vermont'],
    keywords: [
      ['mad river glen ski runs', 'phrase'],
      ['mad river glen paradise trail', 'phrase'],
      ['mad river valley ski map', 'phrase'],
    ],
    // the ski area in Ohio, the canoes, the swimming holes and the walks; the co-op's shares and stickers
    negatives: ['ohio', 'mad river mountain', 'canoe', 'kayak', 'swimming', 'hiking', 'hike', 'tubing', 'bike', 'biking', 'summer', 'sticker', 'shirt', 'poster',
      'shares', 'coop', 'jobs', 'webcam', 'weather', 'snow report', 'lift tickets', 'season pass', 'lodging', 'hotel', 'wedding', 'real estate'],
  },
  'magic-mountain': {
    short: 'Magic Mtn',
    path: 'Magic-Mountain',
    area: 'Red Chair to Black Line',
    // bare "magic mountain" is the Six Flags park in California
    names: ['magic mountain vermont', 'magic mountain ski area', 'magic mountain vt'],
    keywords: [
      ['magic mountain ski runs', 'phrase'],
      ['magic mountain black line', 'phrase'],
      ['londonderry vt skiing', 'phrase'],
    ],
    // the theme park and its rides, Disney's mountains, the card games and the songs; the tubing, the summer and the mountain's shares
    negatives: ['six flags', 'california', 'valencia', 'roller coaster', 'coaster', 'rides', 'theme park', 'amusement', 'water park', 'hurricane harbor', 'fright fest',
      'disney', 'pokemon', 'song', 'lyrics', 'tubing', 'hiking', 'bike', 'biking', 'summer', 'wedding', 'lodging', 'hotel', 'inn', 'real estate', 'shares', 'jobs',
      'webcam', 'weather', 'snow report', 'lift tickets', 'season pass', 'discount'],
  },
  'smugglers-notch': {
    short: 'Smuggs',
    path: 'Smugglers-Notch',
    area: 'Morse, Madonna & Sterling',
    names: ['smugglers notch', 'smuggs'],
    negatives: ['state park', 'road', 'pass', 'boulders', 'cave', 'campground'],
  },
  whiteface: {
    short: 'Whiteface',
    path: 'Whiteface',
    area: "Lake Placid's Whiteface",
    names: ['whiteface', 'whiteface mountain'],
    negatives: ['highway', 'toll', 'castle', 'new hampshire', 'nh'],
  },
  hunter: {
    short: 'Hunter',
    path: 'Hunter-Mountain',
    area: 'Hunter in the Catskills',
    names: ['hunter mountain'],
    negatives: ['fire tower', 'spruceton', 'devils path'],
  },
  attitash: {
    short: 'Attitash',
    path: 'Attitash',
    area: 'Attitash and Bear Peak',
    names: ['attitash', 'attitash mountain', 'attitash bear peak'],
    keywords: [
      ['attitash ski runs', 'phrase'],
      ['north conway ski map', 'phrase'],
    ],
    negatives: ['alpine slide', 'mountain coaster', 'water park', 'hiking', 'hike', 'biking', 'bike', 'summer', 'wedding', 'mountain village', 'condo', 'timeshare',
      'lift tickets', 'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'season pass'],
  },
  cranmore: {
    short: 'Cranmore',
    path: 'Cranmore',
    area: 'Skimobile & Schneider Lifts',
    names: ['cranmore', 'cranmore mountain', 'cranmore mountain resort', 'mount cranmore'],
    keywords: [
      ['cranmore ski runs', 'phrase'],
      ['cranmore nh skiing', 'phrase'],
      ['north conway ski trails', 'phrase'],
    ],
    // the tubing, the adventure park and its coaster, the slopeside homes; the villages, schools and the steam railway of the same name in Britain
    negatives: ['tubing', 'mountain coaster', 'adventure park', 'giant swing', 'zipline', 'fitness', 'tennis', 'condo', 'condos', 'real estate', 'lodging',
      'hotel', 'hiking', 'hike', 'bike', 'biking', 'summer', 'wedding', 'hill climb', 'somerset', 'railway', 'solihull', 'surrey', 'school', 'belfast',
      'jobs', 'webcam', 'weather', 'snow report', 'lift tickets', 'season pass'],
  },
  'waterville-valley': {
    short: 'Waterville',
    path: 'Waterville-NH',
    area: 'Mt Tecumseh to Green Peak',
    names: ['waterville valley', 'waterville valley resort', 'waterville valley nh'],
    keywords: [
      ['waterville ski map', 'phrase'],
      ['waterville valley ski runs', 'phrase'],
      ['mount tecumseh ski trails', 'phrase'],
    ],
    // the towns of Waterville in Maine and Washington, the climb up Mount Tecumseh, the town square, the ice arena, the golf and the summer
    negatives: ['maine', 'washington', 'colby', 'hike', 'hiking', '4000 footer', 'town square', 'ice arena', 'hockey', 'golf', 'tennis', 'bike', 'biking',
      'summer', 'campground', 'camping', 'wedding', 'lodging', 'hotel', 'condo', 'real estate', 'nordic', 'cross country', 'tubing', 'jobs', 'webcam',
      'weather', 'snow report', 'lift tickets', 'season pass', 'discount'],
  },
  'mount-sunapee': {
    short: 'Mount Sunapee',
    path: 'Mt-Sunapee',
    area: 'Summit, Sun Bowl & North Peak',
    names: ['mount sunapee', 'mt sunapee', 'sunapee mountain'],
    keywords: [
      ['sunapee ski map', 'phrase'],
      ['sunapee ski trails', 'phrase'],
      ['newbury nh ski map', 'phrase'],
    ],
    // the lake, its harbor and the state park beach share the name
    negatives: ['lake', 'harbor', 'beach', 'state park', 'boat', 'cruise', 'zipline', 'aerial park', 'craft fair', 'hiking', 'hike', 'biking', 'bike', 'summer',
      'lift tickets', 'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'season pass'],
  },
  gunstock: {
    short: 'Gunstock',
    path: 'Gunstock',
    area: 'Panorama to Penny Pitou',
    names: ['gunstock', 'gunstock mountain', 'gunstock mountain resort', 'gunstock nh'],
    keywords: [
      ['gunstock ski runs', 'phrase'],
      ['gunstock glades', 'phrase'],
      ['gilford nh skiing', 'phrase'],
    ],
    // the part of a rifle, the war club and the elbow; the coaster, the campground, the concerts and the summer
    negatives: ['rifle', 'gun', 'guns', 'walnut', 'wood', 'blank', 'blanks', 'refinishing', 'war club', 'deformity', 'elbow', 'coaster', 'zipline',
      'adventure park', 'camping', 'campground', 'concert', 'soulfest', 'summer', 'hiking', 'hike', 'bike', 'biking', 'tubing', 'wedding', 'lodging',
      'hotel', 'jobs', 'commission', 'webcam', 'weather', 'snow report', 'lift tickets', 'season pass'],
  },
  ragged: {
    short: 'Ragged Mtn',
    path: 'Ragged-Mountain',
    area: 'Ragged and Spear Mountain',
    names: ['ragged mountain', 'ragged mountain nh', 'ragged mountain resort'],
    keywords: [
      ['ragged mountain ski runs', 'phrase'],
      ['ragged mountain glades', 'phrase'],
      ['danbury nh ski', 'phrase'],
    ],
    // the cliffs in Connecticut, the reservoir and the running shop in Virginia, the gear shop in Intervale, Poe's tale
    negatives: ['connecticut', 'southington', 'climbing', 'preserve', 'reservoir', 'virginia', 'charlottesville', 'running', 'equipment', 'intervale', 'poe', 'tale',
      'golf', 'hiking', 'hike', 'biking', 'bike', 'summer', 'wedding', 'lift tickets', 'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather',
      'snow report', 'season pass'],
  },
  wildcat: {
    short: 'Wildcat',
    path: 'Wildcat',
    area: 'Wildcat at Pinkham Notch',
    names: ['wildcat mountain'],
    keywords: [
      ['wildcat ski map', 'phrase'],
      ['wildcat ski trails', 'phrase'],
    ],
    negatives: ['wisconsin', 'state park', 'canyon', 'oregon', 'california'],
  },
  'sunday-river': {
    short: 'Sunday River',
    path: 'Sunday-River',
    area: "Maine's Sunday River",
    names: ['sunday river'],
  },
  saddleback: {
    short: 'Saddleback',
    path: 'Saddleback',
    area: 'Kennebago Steeps to Hudson Hwy',
    names: ['saddleback maine', 'saddleback mountain maine', 'saddleback ski'],
    keywords: [
      ['saddleback ski runs', 'phrase'],
      ['saddleback mountain ski map', 'phrase'],
      ['rangeley maine ski map', 'phrase'],
    ],
    negatives: ['hiking', 'hike', 'appalachian trail', 'biking', 'bike', 'snowmobile', 'nordic', 'cross country', 'summer', 'wedding', 'leather', 'caterpillar', 'pig', 'church',
      'lift tickets', 'lodging', 'hotel', 'cabins', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'road conditions', 'season pass'],
  },
  sugarloaf: {
    short: 'Sugarloaf',
    path: 'Sugarloaf',
    area: 'Including the Snowfields',
    names: ['sugarloaf maine', 'sugarloaf mountain maine', 'sugarloaf resort'],
    keywords: [
      ['sugarloaf trail map', 'exact'],
      ['sugarloaf ski map', 'exact'],
      ['sugarloaf ski map', 'phrase'],
      ['sugarloaf ski trails', 'phrase'],
    ],
    negatives: [
      'maryland', 'md', 'rio', 'brazil', 'key', 'keys', 'florida', 'state park', 'ridge',
      'wisconsin', 'michigan', 'pennsylvania', 'california', 'australia',
    ],
  },
  vail: {
    short: 'Vail',
    path: 'Vail',
    area: 'Back Bowls & Blue Sky Basin',
    names: ['vail'],
    keywords: [
      ['vail back bowls map', 'phrase'],
      ['vail front side map', 'phrase'],
      ['blue sky basin map', 'phrase'],
    ],
    negatives: ['arizona', 'az', 'vail pass', 'vail lake', 'temecula', 'stock', 'investor'],
  },
  breckenridge: {
    short: 'Breckenridge',
    path: 'Breckenridge',
    area: 'Peaks 6 Through 10',
    names: ['breckenridge', 'breck'],
    negatives: ['texas', 'tx', 'minnesota', 'mn', 'michigan', 'distillery', 'town map'],
  },
  keystone: {
    short: 'Keystone',
    path: 'Keystone',
    area: 'Dercum, North Peak, Outback',
    names: ['keystone resort', 'keystone colorado'],
    keywords: [
      ['keystone trail map', 'exact'],
      ['keystone ski map', 'exact'],
      ['keystone ski map', 'phrase'],
      ['keystone ski trails', 'phrase'],
    ],
    negatives: [
      'south dakota', 'sd', 'rushmore', 'state park', 'pennsylvania', 'pa', 'heights',
      'florida', 'oklahoma', 'lake', 'rv', 'pipeline', 'xl', 'light',
    ],
  },
  'copper-mountain': {
    short: 'Copper',
    path: 'Copper-Mountain',
    area: 'Copper Mountain, Colorado',
    names: ['copper mountain'],
    keywords: [['copper ski map', 'phrase']],
    negatives: ['college', 'copper harbor', 'copper canyon', 'arizona', 'az', 'mine'],
  },
  'winter-park': {
    short: 'Winter Park',
    path: 'Winter-Park',
    area: 'Mary Jane and Winter Park',
    names: ['winter park resort', 'winter park colorado'],
    keywords: [
      ['winter park trail map', 'exact'],
      ['winter park ski map', 'exact'],
      ['winter park ski map', 'phrase'],
      ['winter park ski trails', 'phrase'],
      ['mary jane trail map', 'exact'],
    ],
    negatives: ['florida', 'fl', 'orlando', 'rollins', 'cady way', 'trestle', 'chamber'],
  },
  'park-city': {
    short: 'Park City',
    path: 'Park-City',
    area: 'Park City and Canyons',
    names: ['park city mountain', 'canyons village'],
    keywords: [
      ['park city trail map', 'exact'],
      ['park city ski map', 'exact'],
      ['park city ski map', 'phrase'],
      ['park city ski trails', 'phrase'],
      ['park city canyons trail map', 'phrase'],
    ],
    negatives: [
      'deer valley', 'kansas', 'kentucky', 'montana', 'illinois', 'round valley',
      'mountain trails', 'woodward', 'olympic park', 'main street',
    ],
  },
  'whistler-blackcomb': {
    short: 'Whistler',
    path: 'Whistler',
    area: 'Whistler and Blackcomb',
    names: ['whistler blackcomb', 'whistler', 'blackcomb'],
    keywords: [
      ['whistler piste map', 'phrase'],
      ['whistler blackcomb piste map', 'phrase'],
      ['whistler mountain map', 'phrase'],
    ],
    negatives: [
      'jasper', 'whistlers', 'olympic park', 'callaghan', 'lost lake', 'sliding',
      'garibaldi', 'sea to sky', 'village map', 'train',
    ],
  },
  'palisades-tahoe': {
    short: 'Palisades',
    path: 'Palisades-Tahoe',
    area: 'Palisades and Alpine Meadows',
    // Alpine is the old Alpine Meadows, which people still search for
    names: ['palisades tahoe', 'alpine meadows'],
    keywords: [
      ['palisades ski map', 'exact'],
      ['palisades ski map', 'phrase'],
      ['palisades ski trails', 'phrase'],
    ],
    negatives: ['interstate', 'pacific palisades', 'palisades park', 'new jersey', 'nj', 'campground', 'rainier', 'apartments'],
  },
  'big-sky': {
    short: 'Big Sky',
    path: 'Big-Sky',
    area: 'Lone Peak to Spanish Peaks',
    // Moonlight Basin, merged into Big Sky, is still what people call its north side
    names: ['big sky resort', 'big sky montana', 'moonlight basin'],
    keywords: [
      ['big sky trail map', 'exact'],
      ['big sky ski map', 'exact'],
      ['big sky ski map', 'phrase'],
      ['big sky ski trails', 'phrase'],
    ],
    // the conference's sports, the TV series, the brewery, the other Big Skies
    negatives: [
      'football', 'basketball', 'softball', 'volleyball', 'tournament', 'tv', 'series', 'episode', 'cast',
      'brewing', 'beer', 'australia', 'country',
    ],
  },
  heavenly: {
    short: 'Heavenly',
    path: 'Heavenly',
    area: 'California and Nevada Sides',
    // bare "heavenly" means too much else: only with "ski", "tahoe" or a map
    names: ['heavenly ski resort', 'heavenly lake tahoe', 'heavenly tahoe'],
    keywords: [
      ['heavenly trail map', 'exact'],
      ['heavenly ski map', 'exact'],
      ['heavenly ski map', 'phrase'],
      ['heavenly ski trails', 'phrase'],
    ],
    // the other heavenlies: food, beds, spas, faith, games and shows
    negatives: [
      'hash', 'ham', 'bed', 'bedding', 'mattress', 'spa', 'father', 'bodies', 'kingdom', 'creatures', 'delusion',
      'sword', 'hawaiian', 'cookie', 'recipe', 'dessert',
    ],
  },
  'deer-valley': {
    short: 'Deer Valley',
    path: 'Deer-Valley',
    area: 'Bald Mountain to East Village',
    names: ['deer valley resort', 'deer valley utah'],
    keywords: [
      ['deer valley trail map', 'exact'],
      ['deer valley ski map', 'exact'],
      ['deer valley ski map', 'phrase'],
      ['deer valley ski trails', 'phrase'],
      ['deer valley east village map', 'phrase'],
    ],
    // the other Deer Valleys (Arizona, California, Pennsylvania), and summer
    negatives: [
      'arizona', 'az', 'phoenix', 'california', 'antioch', 'pennsylvania', 'pa', 'hershey', 'unified', 'high school',
      'mountain bike', 'bike', 'hiking', 'concert', 'amphitheater', 'grocery',
    ],
  },
  steamboat: {
    short: 'Steamboat',
    path: 'Steamboat',
    area: 'Mt. Werner to Mahogany Ridge',
    // bare "steamboat" means boats: only with the resort's names or a map
    names: ['steamboat ski resort', 'steamboat springs', 'steamboat resort'],
    keywords: [
      ['steamboat trail map', 'exact'],
      ['steamboat ski map', 'exact'],
      ['steamboat ski map', 'phrase'],
      ['steamboat ski trails', 'phrase'],
    ],
    // the boats, the river and the town's other trails and springs
    negatives: ['boat', 'boats', 'paddle', 'river', 'cruise', 'willie', 'hot springs', 'strawberry', 'fish creek', 'rabbit ears pass'],
  },
  'mt-bachelor': {
    short: 'Mt. Bachelor',
    path: 'Mt-Bachelor',
    area: 'Summit, Westside & Eastside',
    names: ['mt bachelor', 'mount bachelor'],
    keywords: [],
    // the volcano (climbs, geology) and the TV show; summer and Nordic are the campaign's negatives
    negatives: ['climb', 'climbing', 'volcano', 'eruption', 'geology', 'the bachelor', 'bachelorette'],
  },
  mammoth: {
    short: 'Mammoth',
    path: 'Mammoth',
    area: 'Summit to the Back Side',
    // bare "mammoth" means the animal (and much else): only with the resort's names or a map
    names: ['mammoth mountain', 'mammoth lakes', 'mammoth ski resort'],
    keywords: [
      ['mammoth trail map', 'exact'],
      ['mammoth ski map', 'exact'],
      ['mammoth ski map', 'phrase'],
      ['mammoth ski trails', 'phrase'],
    ],
    // the animals, the caves and the other Mammoths (the storage brand, the cards, the town's summer)
    negatives: [
      'woolly', 'extinct', 'fossil', 'tusk', 'elephant', 'cave', 'kentucky', 'national park', 'storage', 'hunting',
      'mountain bike', 'bike park', 'fishing', 'hiking', 'campground', 'zip code',
    ],
  },
  snowmass: {
    short: 'Snowmass',
    path: 'Snowmass',
    area: 'Elk Camp to the Cirque',
    names: ['snowmass', 'aspen snowmass', 'snowmass village'],
    keywords: [],
    // the other mountain (the 14er), the village's summer, the conference center and the rodeo
    negatives: ['snowmass mountain 14er', 'snowmass lake', 'maroon bells', 'rodeo', 'balloon festival',
      'mountain bike', 'bike park', 'hiking', 'conference center', 'golf'],
  },
  'aspen-mountain': {
    short: 'Aspen Mountain',
    path: 'Aspen-Mountain',
    area: 'Ajax, from Bell to the Ridge',
    names: ['aspen mountain', 'ajax', 'aspen ajax'],
    keywords: [],
    // the town, the other Aspen mountains' own groups, the summer gondola and the trees
    negatives: ['aspen tree', 'aspen trees', 'aspen colorado hotels', 'summer', 'hiking', 'mountain bike', 'concert',
      'food and wine', 'ajax cleaner', 'ajax amsterdam', 'ajax football'],
  },
  'aspen-highlands': {
    short: 'Highlands',
    path: 'Highlands',
    area: 'Highland Bowl to Thunderbowl',
    // bare "highlands" is Scotland and a dozen other places: only with Aspen or the bowl
    names: ['aspen highlands', 'highlands aspen', 'highland bowl aspen'],
    keywords: [],
    // the village's lodging, the summer, the hike's guides and Scotland
    negatives: ['scottish', 'scotland', 'hotel', 'ritz carlton', 'condo', 'real estate', 'homes for sale',
      'mountain bike', 'hiking', 'summer', 'maroon bells', 'webcam', 'jobs'],
  },
  buttermilk: {
    short: 'Buttermilk',
    path: 'Buttermilk',
    area: 'Tiehack to West Buttermilk',
    names: ['buttermilk', 'buttermilk aspen', 'buttermilk mountain'],
    keywords: [],
    // the drink and the recipes, the X Games broadcast
    negatives: ['recipe', 'pancakes', 'biscuits', 'substitute', 'ranch', 'falls', 'x games tickets', 'mountain bike',
      'hiking'],
  },
  snowbasin: {
    short: 'Snowbasin',
    path: 'Snowbasin',
    area: 'Strawberry to John Paul',
    names: ['snowbasin', 'snowbasin resort', 'snow basin utah'],
    keywords: [],
    // the summer and the concerts, the bike park
    negatives: ['summer', 'concert', 'blues and brews', 'mountain bike', 'bike park', 'hiking', 'wedding', 'jobs'],
  },
  'red-lodge': {
    short: 'Red Lodge',
    path: 'Red-Lodge',
    area: 'Grizzly Peak to Cole Creek',
    names: ['red lodge', 'red lodge mountain', 'red lodge montana'],
    keywords: [
      ['red lodge ski runs', 'phrase'],
      ['red lodge mountain ski area map', 'phrase'],
      ['billings ski trail map', 'phrase'],
    ],
    negatives: ['beartooth highway', 'yellowstone', 'hiking', 'hike', 'biking', 'bike', 'snowmobile', 'nordic', 'cross country', 'golf', 'summer', 'wedding', 'zoo',
      'lift tickets', 'lodging', 'hotel', 'cabins', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'road conditions', 'season pass'],
  },
  discovery: {
    short: 'Discovery',
    path: 'Discovery-Ski',
    area: 'Limelight & Silver Chief',
    // bare "discovery" is a TV channel, a car and a shuttle: only with skiing or Montana
    names: ['discovery ski area', 'discovery ski resort', 'discovery ski montana'],
    keywords: [
      ['discovery ski map', 'phrase'],
      ['philipsburg ski trail map', 'phrase'],
      ['anaconda montana ski map', 'phrase'],
    ],
    negatives: ['channel', 'discovery plus', 'land rover', 'shuttle', 'museum', 'copper mine', 'hiking', 'hike', 'biking', 'bike', 'summer', 'nordic',
      'cross country', 'lift tickets', 'lodging', 'hotel', 'cabins', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'road conditions', 'season pass'],
  },
  'bridger-bowl': {
    short: 'Bridger Bowl',
    path: 'Bridger-Bowl',
    area: 'the Ridge to Alpine',
    names: ['bridger bowl', 'bridger bowl ski area', 'bridger bowl montana'],
    keywords: [
      ['bridger bowl ski runs', 'phrase'],
      ['bridger bowl ridge map', 'phrase'],
      ['bozeman ski trail map', 'phrase'],
    ],
    negatives: ['jim bridger', 'bridger teton', 'hiking', 'hike', 'biking', 'bike', 'summer', 'wedding', 'bus schedule', 'lift tickets',
      'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'road conditions', 'season pass'],
  },
  'great-divide': {
    short: 'Great Divide',
    path: 'Great-Divide',
    area: 'Rawhide Gulch to Wild West',
    // bare "great divide" is the Continental Divide, its bike route and trail, a brewery: only with skiing or the map
    names: ['great divide ski area', 'great divide montana ski', 'great divide ski resort'],
    keywords: [
      ['great divide trail map', 'exact'],
      ['great divide ski map', 'exact'],
      ['great divide helena ski', 'exact'],
    ],
    // the bike route and the hiking trail, the brewery, the band and the book, the Wisconsin highway, lodging
    negatives: ['mountain bike route', 'gdmbr', 'bike', 'bikepacking', 'hiking', 'continental divide trail', 'cdt',
      'brewing', 'brewery', 'beer', 'yeti', 'song', 'lyrics', 'book', 'campground', 'baldur', 'highway', 'lodging',
      'jobs', 'webcam', 'weather'],
  },
  whitefish: {
    short: 'Whitefish',
    path: 'Whitefish',
    area: 'Front Side to Hellroaring',
    names: ['whitefish mountain resort', 'whitefish mountain', 'big mountain whitefish'],
    keywords: [],
    // the town's lake and the fishing, the summer and the bike park
    negatives: ['lake', 'fishing', 'fish', 'summer', 'mountain bike', 'bike park', 'hiking', 'zip line', 'jobs',
      'real estate'],
  },
  schweitzer: {
    short: 'Schweitzer',
    path: 'Schweitzer',
    area: 'Schweitzer & Outback Bowls',
    names: ['schweitzer mountain', 'schweitzer ski resort', 'schweitzer idaho'],
    keywords: [
      ['schweitzer trail map', 'exact'],
      ['schweitzer ski map', 'exact'],
      ['schweitzer ski map', 'phrase'],
      ['schweitzer ski trails', 'phrase'],
    ],
    // the summer and the bike park, Sandpoint's lake and lodging
    negatives: ['summer', 'mountain bike', 'bike park', 'hiking', 'lake pend oreille', 'real estate', 'condo', 'jobs',
      'engineering', 'wedding'],
  },
  alta: {
    short: 'Alta',
    path: 'Alta',
    area: 'Collins to Supreme',
    names: ['alta ski area', 'alta utah skiing', 'alta ski resort'],
    keywords: [
      ['alta trail map', 'exact'],
      ['alta ski map', 'exact'],
      ['alta ski map', 'phrase'],
      ['alta ski trails', 'phrase'],
    ],
    // the town, the lodges and the summer, the other Altas (the city, the Norwegian ski area, Alta Badia in Italy)
    negatives: ['badia', 'summer', 'wildflower', 'hiking', 'lodge', 'peruvian', 'jobs', 'real estate', 'norway', 'california',
      'loma', 'snowboard'],
  },
  kirkwood: {
    short: 'Kirkwood',
    path: 'Kirkwood',
    area: 'The Wall to Timber Creek',
    // bare "kirkwood" is mostly the towns in Missouri and Delaware, and the community college in Iowa
    names: ['kirkwood ski resort', 'kirkwood mountain resort', 'kirkwood tahoe'],
    keywords: [
      ['kirkwood trail map', 'exact'],
      ['kirkwood ski map', 'exact'],
      ['kirkwood ski map', 'phrase'],
      ['kirkwood ski trails', 'phrase'],
    ],
    // the towns, the college, the cross-country center, the summer
    negatives: ['missouri', 'mo', 'st louis', 'delaware', 'atlanta', 'georgia', 'iowa', 'cedar rapids', 'college',
      'community college', 'highway', 'mall', 'high school', 'school district', 'cross country', 'nordic', 'summer',
      'hiking', 'mountain bike', 'jobs', 'real estate', 'cabin', 'webcam', 'weather'],
  },
  'bear-valley': {
    short: 'Bear Valley',
    path: 'Bear-Valley',
    area: 'Mokelumne & Grizzly Bowl',
    // bare "bear valley" is also a town in the Tehachapis, a visitor center at Point Reyes and half of Big Bear: only with skiing
    names: ['bear valley ski resort', 'bear valley ski area', 'bear valley mountain resort'],
    keywords: [
      ['bear valley ski map', 'phrase'],
      ['bear valley ski trail map', 'phrase'],
      ['bear valley california ski map', 'phrase'],
    ],
    negatives: ['big bear', 'springs', 'point reyes', 'visitor center', 'electric', 'school', 'hospital', 'hiking', 'hike', 'biking', 'bike', 'snowmobile', 'nordic',
      'cross country', 'golf', 'summer', 'music festival', 'lift tickets', 'lodging', 'hotel', 'cabins', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'road conditions', 'season pass'],
  },
  'dodge-ridge': {
    short: 'Dodge Ridge',
    path: 'Dodge-Ridge',
    area: 'Boulder Creek & Gold Rush',
    names: ['dodge ridge', 'dodge ridge ski resort', 'dodge ridge mountain resort', 'dodge ridge ski area'],
    keywords: [
      ['dodge ridge california ski map', 'phrase'],
      ['dodge ridge boulder creek runs', 'phrase'],
    ],
    // a Dodge Ram is a truck, and Dodge Ridge a street name too
    negatives: ['truck', 'ram', 'dealer', 'cars', 'apartments', 'homes for sale', 'mountain bike', 'tubing', 'hiking', 'summer',
      'fishing', 'camping', 'cabin', 'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  'mt-rose': {
    short: 'Mt. Rose',
    path: 'Mt-Rose',
    area: 'The Chutes to Slide Bowl',
    // bare "mt rose" is also the wilderness, the summit trail and a neighborhood and school in Reno
    names: ['mt rose ski tahoe', 'mt rose ski resort', 'mount rose ski resort', 'mt rose ski area'],
    keywords: [
      ['mt rose ski map', 'phrase'],
      ['mt rose chutes map', 'phrase'],
    ],
    negatives: ['wilderness', 'summit trail', 'trailhead', 'hike', 'hiking', 'waterfall', 'elementary', 'middle school', 'school', 'junction', 'highway',
      'road conditions', 'campground', 'camping', 'weather', 'snow report', 'snotel', 'webcam', 'lift tickets', 'season pass', 'jobs', 'homes for sale',
      'real estate', 'hotel'],
  },
  homewood: {
    short: 'Homewood',
    path: 'Homewood',
    area: 'Ellis Chair to Quail Face',
    // bare "homewood" is a city in Alabama, one in Illinois and a hotel chain: only with skiing or Tahoe
    names: ['homewood mountain resort', 'homewood ski resort', 'homewood lake tahoe', 'ski homewood'],
    keywords: [
      ['homewood ski map', 'phrase'],
      ['homewood ski trail map', 'phrase'],
    ],
    negatives: ['suites', 'hilton', 'alabama', 'birmingham', 'illinois', 'chicago', 'pittsburgh', 'museum', 'brewery', 'greenway', 'hiking', 'hike', 'bike',
      'biking', 'kayak', 'marina', 'beach', 'campground', 'cabins', 'vacation rentals', 'hotel', 'real estate', 'homes for sale', 'jobs', 'webcam', 'weather',
      'snow report', 'lift tickets', 'season pass'],
  },
  'donner-ski-ranch': {
    short: 'Donner Ranch',
    path: 'Donner-Ranch',
    area: 'Front Side & Back Side',
    names: ['donner ski ranch', 'donner ski ranch california', 'donner ski ranch tahoe'],
    keywords: [
      ['donner ski ranch ski runs', 'phrase'],
      ['donner summit ski map', 'phrase'],
      ['norden california ski map', 'phrase'],
    ],
    // the party and its history, the lake, the pass and its cameras; the tubing hill, the disc golf and the grill
    negatives: ['donner party', 'history', 'donner lake', 'state park', 'hiking', 'hike', 'climbing', 'bike', 'biking', 'summer', 'disc golf', 'tubing', 'tunnel', 'tunnels',
      'road conditions', 'webcam', 'camera', 'weather', 'snow report', 'lift tickets', 'season pass', 'menu', 'lodging', 'hotel', 'condo', 'condos', 'real estate', 'jobs'],
  },
  'sugar-bowl': {
    short: 'Sugar Bowl',
    path: 'Sugar-Bowl',
    area: 'Mt. Judah to Mt. Disney',
    // bare "sugar bowl" is mostly the dish, the football game and the Scottsdale ice cream parlor
    names: ['sugar bowl resort', 'sugar bowl ski resort', 'sugar bowl tahoe'],
    keywords: [
      ['sugar bowl trail map', 'exact'],
      ['sugar bowl ski map', 'exact'],
      ['sugar bowl ski map', 'phrase'],
      ['sugar bowl ski trails', 'phrase'],
    ],
    // the game, the dish, the parlor, the ski academy, the cross-country trails next door
    negatives: ['football', 'game', 'tickets', 'score', 'superdome', 'new orleans', 'bracket', 'parking', 'stadium',
      'dish', 'lid', 'ceramic', 'antique', 'ice cream', 'scottsdale', 'academy', 'royal gorge', 'cross country',
      'nordic', 'summer', 'hiking', 'jobs', 'real estate', 'webcam', 'weather'],
  },
  northstar: {
    short: 'Northstar',
    path: 'Northstar',
    area: 'Mt. Pluto to Lookout Mountain',
    names: ['northstar california', 'northstar ski resort', 'northstar tahoe'],
    keywords: [
      ['northstar trail map', 'exact'],
      ['northstar ski map', 'exact'],
      ['northstar ski map', 'phrase'],
      ['northstar ski trails', 'phrase'],
    ],
    // the village's shops and the summer, the bike park, the golf course
    negatives: ['summer', 'mountain bike', 'bike park', 'golf', 'hiking', 'real estate', 'condo', 'jobs', 'ritz carlton',
      'ice skating'],
  },
  'beaver-creek': {
    short: 'Beaver Creek',
    path: 'Beaver-Creek',
    area: 'Birds of Prey to Arrowhead',
    names: ['beaver creek colorado', 'beaver creek ski resort', 'beaver creek resort'],
    keywords: [
      ['beaver creek trail map', 'exact'],
      ['beaver creek ski map', 'exact'],
      ['beaver creek ski map', 'phrase'],
      ['beaver creek ski trails', 'phrase'],
    ],
    // the village's lodging and summer, the other Beaver Creeks (the Arizona and Pennsylvania towns, the state parks)
    negatives: ['summer', 'mountain bike', 'golf', 'hiking', 'real estate', 'condo', 'jobs', 'wedding', 'hotel',
      'arizona', 'state park', 'ohio', 'oregon', 'cookie'],
  },
  'big-bear': {
    short: 'Big Bear',
    path: 'Big-Bear',
    area: 'Snow Summit to Snow Valley',
    // its mountains' bare names mean other places too (New York's Bear Mountain, other Snow Valleys): only with
    // Big Bear's
    names: ['big bear mountain resort', 'big bear', 'snow summit', 'bear mountain big bear', 'snow valley big bear'],
    keywords: [
      ['big bear ski trails', 'phrase'],
      ['snow summit ski trails', 'phrase'],
    ],
    // the lake town's summer and lodging, the zoo, New York's Bear Mountain
    negatives: ['summer', 'mountain bike', 'bike park', 'hiking', 'cabin', 'cabins', 'rental', 'lodging', 'hotel',
      'zoo', 'jobs', 'wedding', 'fishing', 'new york', 'harriman', 'state park', 'bridge'],
  },
  'mountain-high': {
    short: 'Mountain High',
    path: 'Mountain-High',
    area: 'East, West and North',
    // the bare name is a figure of speech, a song and a film's title: only with the resort's or its town's
    names: ['mountain high resort', 'mountain high ski resort', 'mountain high wrightwood', 'mt high'],
    keywords: [
      ['mountain high trail map', 'phrase'],
      ['mountain high ski runs', 'phrase'],
      ['wrightwood ski', 'phrase'],
    ],
    // the songs, the tubing and the bike park, the town's summer and lodging
    negatives: ['song', 'lyrics', 'rocky mountain high', 'river deep', 'chords', 'movie', 'tubing', 'bike park', 'mountain bike', 'summer', 'hiking', 'disc golf',
      'cabin', 'cabins', 'lodging', 'hotel', 'real estate', 'jobs', 'school', 'webcam', 'weather', 'snow report', 'lift tickets', 'season pass'],
  },
  'jackson-hole': {
    short: 'Jackson Hole',
    path: 'Jackson-Hole',
    area: "Corbet's to Apres Vous",
    // bare "jackson hole" is also the valley and the town: only with the resort's names or a map
    names: ['jackson hole mountain resort', 'jackson hole ski resort', 'jackson hole', 'teton village'],
    keywords: [
      ['jackson hole ski trails', 'phrase'],
      ['jackson hole ski map', 'exact'],
    ],
    // the valley's summer, its national parks and town, the other Jacksons
    negatives: ['summer', 'mountain bike', 'bike park', 'hiking', 'yellowstone', 'grand teton national park', 'airport',
      'rodeo', 'hotel', 'lodging', 'rental', 'real estate', 'jobs', 'wedding', 'fishing', 'rafting', 'elk refuge',
      'mississippi', 'tennessee', 'michigan', 'florida'],
  },
  snowbird: {
    short: 'Snowbird',
    path: 'Snowbird',
    area: 'Gad Valley to Mineral Basin',
    // bare "snowbird" also means the winter visitors (and the songbird): only with the resort's names or a map
    names: ['snowbird utah', 'snowbird ski resort', 'snowbird resort', 'snowbird mineral basin'],
    keywords: [
      ['snowbird trail map', 'exact'],
      ['snowbird ski map', 'exact'],
      ['snowbird ski map', 'phrase'],
      ['snowbird ski trails', 'phrase'],
    ],
    // the songbird, the winter residents (Florida, Arizona), the Canadair jet, the aerial tram's summer and lodge
    negatives: ['bird', 'junco', 'snowbirds', 'florida', 'arizona', 'rv', 'canadair', 'airshow', 'summer', 'hiking',
      'mountain coaster', 'oktoberfest', 'cliff lodge', 'hotel', 'lodging', 'jobs', 'wedding'],
  },
  'arapahoe-basin': {
    short: 'Arapahoe Basin',
    path: 'A-Basin',
    area: 'Pallavicini to Zuma Bowl',
    // "a basin" alone is any basin: only with the ski area's names
    names: ['arapahoe basin', 'a basin ski area', 'arapahoe basin ski area'],
    keywords: [
      ['a basin trail map', 'exact'],
      ['a basin ski map', 'phrase'],
    ],
    // the summer (the via ferrata, the aerial park, the concerts), the season passes and the jobs
    negatives: ['summer', 'via ferrata', 'aerial adventure park', 'zip line', 'concert', 'hiking', 'mountain bike',
      'jobs', 'wedding', 'hotel', 'lodging', 'webcam', 'parking'],
  },
  loveland: {
    short: 'Loveland',
    path: 'Loveland',
    area: 'The Basin and the Valley',
    // "loveland trail map" alone is the towns' hiking and bike trails (Colorado's, Ohio's): only with the ski area's names
    names: ['loveland ski area', 'loveland ski resort'],
    keywords: [
      ['loveland ski map', 'exact'],
      ['loveland ski runs', 'phrase'],
    ],
    negatives: ['ohio', 'bike trail', 'hiking', 'snowshoe', 'summer', 'frog', 'castle', 'sculpture', 'restaurant', 'hotel', 'lodging',
      'apartments', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions', 'backcountry'],
  },
  telluride: {
    short: 'Telluride',
    path: 'Telluride',
    area: 'See Forever to Palmyra Peak',
    // bare "telluride" is also the town and its festivals: only with the resort's names or a map
    names: ['telluride ski resort', 'telluride', 'telluride mountain village'],
    keywords: [
      ['telluride ski trails', 'phrase'],
      ['telluride ski map', 'exact'],
    ],
    // the town's festivals and summer, its lodging and the airport, the other Tellurides (the software)
    negatives: ['film festival', 'bluegrass', 'jazz', 'festival', 'summer', 'mountain bike', 'hiking', 'golf', 'hotel',
      'lodging', 'rental', 'real estate', 'airport', 'jobs', 'wedding', 'gondola hours', 'software', 'bitdefender'],
  },
  'crested-butte': {
    short: 'Crested Butte',
    path: 'Crested-Butte',
    area: 'The Extremes to Ten Peaks',
    // bare "crested butte" is also the town (and the butte): only with the resort's names or a map
    names: ['crested butte mountain resort', 'crested butte', 'mt crested butte'],
    keywords: [
      ['crested butte ski trails', 'phrase'],
      ['crested butte ski map', 'exact'],
      ['cbmr trail map', 'exact'],
    ],
    // the town's summer (the wildflowers, the mountain biking), its lodging and the airport
    negatives: ['wildflower', 'summer', 'mountain bike', 'bike park', 'hiking', 'golf', 'hotel', 'lodging', 'rental',
      'real estate', 'airport', 'jobs', 'wedding', 'webcam', 'nordic'],
  },
  purgatory: {
    short: 'Purgatory',
    path: 'Purgatory',
    area: 'Frontside to Legends',
    // bare "purgatory" is Dante's and the Church's, a golf course and a chasm: only with skiing or the resort
    names: ['purgatory resort', 'purgatory ski resort', 'purgatory colorado'],
    keywords: [
      ['purgatory ski map', 'phrase'],
      ['durango ski trail map', 'phrase'],
      ['durango mountain resort trail map', 'phrase'],
    ],
    negatives: ['dante', 'catholic', 'bible', 'golf', 'chasm', 'creek', 'hiking', 'hike', 'hikes', 'biking', 'bike', 'summer', 'alpine slide',
      'coaster', 'hotel', 'lodging', 'condo', 'condos', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  sunlight: {
    short: 'Sunlight',
    path: 'Sunlight',
    area: 'Primo to East Ridge',
    // bare "sunlight" is daylight, a dish soap and a camper maker, "sunlight mountain" a peak too: only with skiing or the resort
    names: ['sunlight mountain resort', 'sunlight ski resort', 'sunlight ski area'],
    keywords: [
      ['ski sunlight trail map', 'phrase'],
      ['sunlight ski map', 'phrase'],
      ['glenwood springs ski map', 'phrase'],
    ],
    negatives: ['soap', 'detergent', 'dish', 'lamp', 'solar', 'camper', 'campervan', 'motorhome', 'peak', 'basin', 'wyoming', 'hot springs', 'caverns',
      'summer', 'hiking', 'hike', 'biking', 'bike', 'snowmobile', 'nordic', 'cross country', 'lodging', 'hotel', 'condo', 'condos', 'real estate',
      'jobs', 'webcam', 'weather', 'snow report', 'season pass'],
  },
  eldora: {
    short: 'Eldora',
    path: 'Eldora',
    area: 'Little Hawk to West Ridge',
    // bare "eldora" is also a town in Iowa, a speedway in Ohio and half of Eldorado: only with the resort's names, skiing or a map
    names: ['eldora mountain resort', 'eldora ski resort', 'eldora ski area'],
    keywords: [
      ['eldora trail map', 'phrase'],
      ['eldora ski runs', 'phrase'],
      ['eldora ski map', 'phrase'],
      ['nederland colorado skiing', 'phrase'],
    ],
    // its Nordic center, the parking and the bus, the hiking trails; the town, the speedway, the casinos and the truck
    negatives: ['iowa', 'speedway', 'racing', 'eldorado', 'el dorado', 'casino', 'cadillac', 'nordic', 'cross country', 'snowshoe', 'summer', 'hiking', 'bike',
      'biking', 'parking', 'shuttle', 'bus', 'rtd', 'lodging', 'hotel', 'cabin', 'real estate', 'jobs', 'employment', 'webcam', 'weather', 'snow report',
      'lift tickets', 'season pass'],
  },
  powderhorn: {
    short: 'Powderhorn',
    path: 'Powderhorn',
    area: 'Flat Top Flyer to West End',
    // bare "powderhorn" is a flask, a ranch, a town and Michigan's Big Powderhorn: only with this one's own name or skiing
    names: ['powderhorn mountain resort', 'powderhorn ski resort', 'ski powderhorn'],
    keywords: [
      ['powderhorn colorado trail map', 'phrase'],
      ['grand mesa ski map', 'phrase'],
    ],
    negatives: ['big powderhorn', 'michigan', 'bessemer', 'indianhead', 'gun', 'musket', 'antique', 'ranch', 'wilderness', 'bike park', 'mountain bike',
      'biking', 'summer', 'hiking', 'nordic', 'cross country', 'snowshoe', 'lodging', 'hotel', 'condo', 'condos', 'tiny homes', 'real estate', 'jobs',
      'webcam', 'weather', 'snow report', 'season pass'],
  },
  monarch: {
    short: 'Monarch',
    path: 'Monarch',
    area: 'No Name to Mirkwood',
    // bare "monarch" is a butterfly, a king, a TV series and a casino in Black Hawk: only with the mountain, its pass or skiing
    names: ['monarch mountain', 'monarch ski area', 'ski monarch', 'monarch ski resort'],
    keywords: [
      ['monarch colorado trail map', 'phrase'],
      ['monarch pass ski map', 'phrase'],
      ['salida ski map', 'phrase'],
    ],
    negatives: ['butterfly', 'butterflies', 'casino', 'black hawk', 'series', 'godzilla', 'king', 'money', 'crest trail', 'bike', 'biking', 'summer',
      'hiking', 'hike', 'tram', 'cat skiing', 'tubing', 'lodge', 'lodging', 'hotel', 'cabins', 'real estate', 'jobs', 'webcam', 'weather', 'snow report',
      'road conditions', 'season pass'],
  },
  'ski-cooper': {
    short: 'Ski Cooper',
    path: 'Ski-Cooper',
    area: 'Piney to Tennessee Creek',
    // bare "cooper" is a car, a tire, an actor and a surname: only with skiing or the town
    names: ['ski cooper', 'ski cooper colorado', 'cooper ski area'],
    keywords: [
      ['leadville ski map', 'phrase'],
      ['cooper mountain ski map', 'phrase'],
      ['ski cooper runs', 'phrase'],
    ],
    // Copper Mountain, 25 miles off, is its own ad group; the race, the railroad, the snowcats on Chicago Ridge, lodging
    negatives: ['copper', 'mini cooper', 'tires', 'leadville 100', 'race', 'railroad', 'train', 'cat skiing', 'nordic', 'snowshoe', 'tubing', 'summer',
      'hiking', 'bike', 'biking', 'lodging', 'hotel', 'cabins', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'lift tickets', 'season pass'],
  },
  'wolf-creek': {
    short: 'Wolf Creek',
    path: 'Wolf-Creek',
    area: 'Alberta to Raven',
    // bare "wolf creek" is a nuclear plant, a dam, a golf course in Utah and a film: only with skiing or the ski area
    names: ['wolf creek ski area', 'wolf creek ski', 'wolf creek colorado'],
    keywords: [
      ['wolf creek ski runs', 'phrase'],
      ['wolf creek pass ski map', 'phrase'],
      ['pagosa springs ski map', 'phrase'],
    ],
    negatives: ['nuclear', 'dam', 'golf', 'movie', 'film', 'series', 'summer', 'hiking', 'hike', 'biking', 'bike', 'waterfall', 'hot springs',
      'lodging', 'cabin', 'cabins', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'road conditions', 'season pass'],
  },
  taos: {
    short: 'Taos',
    path: 'Taos',
    area: "Kachina Peak to Al's Run",
    // bare "taos" is the town, its pueblo and its art: only with skiing or the ski valley
    names: ['taos ski valley', 'taos ski resort', 'taos skiing'],
    keywords: [
      ['taos ski map', 'phrase'],
      ['kachina peak trail map', 'phrase'],
    ],
    // the pueblo, the town and its galleries, the river, the summer and the lodging
    negatives: ['pueblo', 'gallery', 'art', 'museum', 'rafting', 'rio grande', 'hot springs', 'earthship', 'summer', 'hiking',
      'wheeler peak', 'mountain bike', 'hotel', 'lodging', 'real estate', 'airport', 'jobs', 'webcam'],
  },
  'ski-santa-fe': {
    short: 'Ski Santa Fe',
    path: 'Ski-Santa-Fe',
    area: 'Tesuque Peak runs',
    // bare "santa fe" is the city, its art and its opera: only with skiing
    names: ['ski santa fe', 'santa fe ski basin', 'santa fe ski area'],
    keywords: [
      ['santa fe ski trail map', 'phrase'],
      ['santa fe ski runs', 'phrase'],
    ],
    negatives: ['gallery', 'art', 'opera', 'museum', 'plaza', 'spa', 'hiking', 'aspen viewing', 'fall colors', 'summer', 'hotel',
      'lodging', 'condo', 'real estate', 'bus', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  'ski-apache': {
    short: 'Ski Apache',
    path: 'Ski-Apache',
    area: 'Apache Bowl to Elk Ridge',
    names: ['ski apache', 'ski apache resort', 'ski apache ruidoso', 'ski apache nm'],
    keywords: [
      ['ruidoso ski trail map', 'phrase'],
      ['ruidoso ski runs', 'phrase'],
      ['sierra blanca ski area', 'phrase'],
    ],
    // the casino hotel of the same owners, the zip line, the village and the summer; the software and the helicopter
    negatives: ['casino', 'inn of the mountain gods', 'zipline', 'zip line', 'windrider', 'software', 'server', 'helicopter', 'tribe', 'tubing',
      'hiking', 'bike', 'biking', 'summer', 'fishing', 'cabin', 'cabins', 'lodging', 'hotel', 'jobs', 'webcam', 'weather', 'snow report',
      'road conditions', 'lift tickets', 'season pass'],
  },
  'angel-fire': {
    short: 'Angel Fire',
    path: 'Angel-Fire',
    area: 'Southwest Flyer runs',
    // bare "angel fire" is the village, and as much its bike park in summer: only with skiing or the resort
    names: ['angel fire ski', 'ski angel fire', 'angel fire resort'],
    keywords: [
      ['angel fire nm trail map', 'phrase'],
      ['angel fire ski runs', 'phrase'],
    ],
    negatives: ['bike', 'mountain bike', 'biking', 'zipline', 'golf', 'tubing', 'hiking', 'summer', 'fishing', 'memorial', 'balloon',
      'cabin', 'lodging', 'hotel', 'condo', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions', 'lyrics'],
  },
  'red-river': {
    short: 'Red River',
    path: 'Red-River',
    area: 'Front Side and Backside',
    // bare "red river" is the river, the town, a film and a gorge: only with skiing
    names: ['red river ski area', 'red river ski', 'ski red river'],
    keywords: [
      ['red river nm trail map', 'phrase'],
      ['red river new mexico ski map', 'phrase'],
    ],
    negatives: ['gorge', 'college', 'valley', 'texas', 'louisiana', 'fishing', 'atv', 'jeep', 'hiking', 'tubing', 'zip line', 'summer', 'disc golf', 'cabin',
      'cabins', 'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions', 'mardi gras'],
  },
  'sunrise-park': {
    short: 'Sunrise Park',
    path: 'Sunrise-Park',
    area: 'Cyclone Circle runs',
    // bare "sunrise" is the time of day, and "sunrise park" any town's park: only with skiing, the resort or the state
    names: ['sunrise ski resort', 'sunrise park resort', 'sunrise ski park'],
    keywords: [
      ['sunrise arizona ski map', 'phrase'],
      ['sunrise az ski runs', 'phrase'],
    ],
    negatives: ['time', 'sunset', 'florida', 'apartments', 'zipline', 'alpine coaster', 'mountain bike', 'tubing', 'hiking', 'summer',
      'fishing', 'camping', 'casino', 'cabin', 'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  'mount-snow': {
    short: 'Mount Snow',
    path: 'Mount-Snow',
    area: 'North Face to Carinthia',
    names: ['mount snow', 'mt snow'],
    keywords: [
      ['carinthia trail map', 'exact'],
    ],
    // the summer (the bike park, the golf course, Brewers Fest), its lodging (the Grand Summit hotel)
    negatives: ['bike park', 'mountain bike', 'summer', 'golf', 'hotel', 'lodging', 'grand summit', 'rental',
      'real estate', 'jobs', 'wedding', 'webcam', 'brewfest', 'nordic'],
  },
  stratton: {
    short: 'Stratton',
    path: 'Stratton',
    area: 'Sun Bowl to the Summit',
    // bare "stratton" is also a surname, a town in Colorado and the US Open's old home: only with the mountain
    names: ['stratton mountain', 'stratton'],
    keywords: [
      ['stratton ski trails', 'phrase'],
      ['stratton vt trail map', 'exact'],
    ],
    // the summer (the golf course, the bike park), its lodging and the village's shops, the other Strattons
    negatives: ['golf', 'tennis', 'bike park', 'mountain bike', 'summer', 'hiking', 'hotel', 'lodging', 'rental',
      'real estate', 'jobs', 'wedding', 'webcam', 'nordic', 'colorado', 'maine', 'oakmont'],
  },
  'crystal-mountain': {
    short: 'Crystal',
    path: 'Crystal',
    area: 'Northway to Southback',
    // Crystal Mountain is also Michigan's resort and a mine: only with Washington's names or a map
    names: ['crystal mountain wa', 'crystal mountain washington', 'crystal mountain resort'],
    keywords: [
      ['crystal mountain ski map', 'exact'],
      ['crystal mountain ski trails', 'phrase'],
      ['crystal mountain trail map', 'exact'],
    ],
    // the gondola's summit restaurant and summer, lodging, the other Crystal Mountains (Michigan, the mine)
    negatives: ['michigan', 'thompsonville', 'mine', 'summit house', 'summer', 'hiking', 'mountain bike', 'hotel',
      'lodging', 'rental', 'real estate', 'jobs', 'wedding', 'webcam', 'gondola tickets', 'disc golf'],
  },
  brighton: {
    short: 'Brighton',
    path: 'Brighton',
    area: 'Great Western to Milly',
    // Brighton is also a city (England, Michigan, Colorado) and a beach: only with the resort's names or a map
    names: ['brighton resort', 'brighton ski resort', 'brighton utah skiing'],
    keywords: [
      ['brighton trail map', 'exact'],
      ['brighton ski map', 'exact'],
      ['brighton ski map', 'phrase'],
      ['brighton ski trails', 'phrase'],
      ['brighton trail map utah', 'exact'],
    ],
    // the other Brightons (Mt. Brighton is a Michigan ski area), the summer and the lodge, the canyon's other resorts
    negatives: ['mt brighton', 'mount brighton', 'england', 'uk', 'beach', 'pier', 'michigan', 'colorado', 'massachusetts', 'new york', 'summer',
      'mountain bike', 'hiking', 'lodge', 'real estate', 'jobs', 'wedding', 'solitude'],
  },
  solitude: {
    short: 'Solitude',
    path: 'Solitude',
    area: 'Honeycomb Canyon',
    // solitude is also a word (books, songs, quotes): only with the resort's names or a map
    names: ['solitude mountain resort', 'solitude ski resort', 'solitude utah skiing'],
    keywords: [
      ['solitude trail map', 'exact'],
      ['solitude ski map', 'exact'],
      ['solitude ski map', 'phrase'],
      ['solitude ski trails', 'phrase'],
      ['solitude trail map utah', 'exact'],
    ],
    // the word's other senses, the Nordic center and the summer, the village's lodging, the canyon's other resort
    negatives: ['quotes', 'book', 'song', 'lyrics', 'poem', 'meditation', 'nordic', 'snowshoe', 'summer', 'mountain bike',
      'hiking', 'lodging', 'inn', 'condo', 'real estate', 'jobs', 'wedding', 'brighton'],
  },
  'powder-mountain': {
    short: 'Powder Mtn',
    path: 'Powder-Mtn',
    area: 'Lightning Ridge to DMI',
    // bare "powder mountain" is also a cat-skiing outfit by Whistler and a lot of property news: only with Utah, skiing or a map
    names: ['powder mountain utah', 'powder mountain ski resort', 'powder mountain resort utah'],
    keywords: [
      ['powder mountain trail map', 'exact'],
      ['powder mountain ski map', 'exact'],
      ['powmow trail map', 'exact'],
    ],
    // the private homes and the resort's owner, the cat skiing by Whistler, the summer
    negatives: ['powder haven', 'homes', 'real estate', 'membership', 'reed hastings', 'art', 'catskiing', 'cat skiing',
      'whistler', 'bc', 'summer', 'hiking', 'mountain bike', 'lodging', 'jobs', 'wedding',
      'webcam', 'weather'],
  },
  snowshoe: {
    short: 'Snowshoe',
    path: 'Snowshoe',
    area: 'Basin to Silver Creek',
    // snowshoe is also the footwear and snowshoeing: only with the resort's names or a map
    names: ['snowshoe mountain', 'snowshoe mountain resort', 'snowshoe wv skiing'],
    keywords: [
      ['snowshoe trail map', 'exact'],
      ['snowshoe ski map', 'exact'],
      ['snowshoe ski map', 'phrase'],
      ['snowshoe ski trails', 'phrase'],
      ['snowshoe wv trail map', 'exact'],
    ],
    // the footwear and the sport, the summer and the bike park, lodging
    negatives: ['buy', 'msr', 'tubbs', 'summer', 'bike park', 'mountain bike', 'hiking', 'lodging', 'condo',
      'real estate', 'jobs', 'wedding'],
  },
  'mount-bohemia': {
    short: 'Mount Bohemia',
    path: 'Mount-Bohemia',
    area: 'Haunted Valley & Voodoo',
    names: ['mount bohemia', 'mt bohemia'],
    keywords: [
      ['mount bohemia runs', 'phrase'],
      ['michigan ski trail map', 'phrase'],
    ],
    // the Czech Bohemia, the summer, the spa and lodging, the webcams
    negatives: ['czech', 'prague', 'crystal', 'hiking', 'mountain bike', 'summer', 'spa', 'nordic', 'cabin', 'hostel', 'yurt',
      'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  'boyne-mountain': {
    short: 'Boyne Mountain',
    path: 'Boyne-Mountain',
    area: 'Superbowl to Disciples Ridge',
    names: ['boyne mountain', 'boyne mountain resort', 'boyne mountain ski resort'],
    keywords: [
      ['boyne mountain ski runs', 'phrase'],
      ['boyne ski map', 'phrase'],
    ],
    // the waterpark, the bridge, the golf, the summer and its bike park, the towns, lodging
    negatives: ['avalanche bay', 'waterpark', 'water park', 'skybridge', 'sky bridge', 'golf', 'bike', 'biking', 'zipline', 'summer', 'hiking',
      'boyne city', 'lodging', 'hotel', 'condo', 'cabin', 'wedding', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'lift tickets',
      'season pass'],
  },
  'nubs-nob': {
    short: "Nub's Nob",
    path: 'Nubs-Nob',
    area: 'Pintail Peak & the South Side',
    names: ['nubs nob', 'nubs nob ski', 'nubs nob ski area'],
    keywords: [
      ['nubs nob ski runs', 'phrase'],
      ['nubs nob ski slopes', 'phrase'],
      ['nubs nob michigan', 'phrase'],
    ],
    // the disc golf, the sledding hill, the shop and the summer; the hill next door
    negatives: ['disc golf', 'golf', 'sledding', 'tubing', 'snowshoe', 'ski shop', 'ski swap', 'pub nob', 'boyne', 'highlands', 'summer', 'hiking', 'bike',
      'biking', 'lodging', 'hotel', 'condo', 'wedding', 'real estate', 'jobs', 'employment', 'webcam', 'weather', 'snow report', 'lift tickets',
      'season pass'],
  },
  'the-highlands': {
    short: 'Highlands',
    path: 'The-Highlands',
    area: 'Camelot to North Peak',
    // bare "the highlands" is Scotland, a score of suburbs and Aspen's mountain: only with its old name or its town
    names: ['boyne highlands', 'the highlands harbor springs', 'highlands harbor springs'],
    keywords: [
      ['boyne highlands ski runs', 'phrase'],
      ['harbor springs skiing', 'phrase'],
      ['the highlands michigan ski', 'phrase'],
    ],
    // the golf courses, the hotel and its restaurants, the summer, the next hill, the other Highlands
    negatives: ['golf', 'donald ross', 'tee times', 'aonach mor', 'spa', 'restaurant', 'young americans', 'zipline', 'summer', 'hiking', 'bike', 'biking',
      'nubs nob', 'aspen', 'scotland', 'scottish', 'lodging', 'hotel', 'condo', 'wedding', 'real estate', 'homes for sale', 'jobs', 'webcam', 'weather',
      'snow report', 'lift tickets', 'season pass'],
  },
  snowriver: {
    short: 'Snowriver',
    path: 'Snowriver',
    area: 'Jackson Creek, Black River',
    names: ['snowriver', 'snowriver mountain resort', 'snowriver michigan'],
    keywords: [
      ['snowriver ski runs', 'phrase'],
      ['jackson creek summit', 'phrase'],
      ['black river basin ski', 'phrase'],
      // the two mountains' names until 2022
      ['indianhead mountain trail map', 'phrase'],
      ['big snow resort trail map', 'phrase'],
    ],
    // the rivers and waterfalls, the other Jackson Creeks, lodging, the summer
    negatives: ['falls', 'waterfall', 'river map', 'kayak', 'fishing', 'harbor', 'colorado', 'golf', 'snowmobile', 'hiking', 'mountain bike', 'summer',
      'lodging', 'hotel', 'condo', 'cabin', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'lift tickets', 'season pass'],
  },
  'granite-peak': {
    short: 'Granite Peak',
    path: 'Granite-Peak',
    area: 'Comet to Dasher',
    // bare "granite peak" is Montana's highest mountain and a dozen others: only with skiing, the state or the town
    names: ['granite peak ski area', 'granite peak wisconsin', 'granite peak ski'],
    keywords: [
      ['granite peak ski runs', 'phrase'],
      ['rib mountain ski map', 'phrase'],
      ['wausau ski trail map', 'phrase'],
    ],
    negatives: ['montana', 'nevada', 'utah', 'climb', 'climbing', 'hiking', 'hike', 'biking', 'bike', 'summer', 'state park', 'countertops',
      'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'road conditions', 'season pass'],
  },
  lutsen: {
    short: 'Lutsen',
    path: 'Lutsen',
    area: 'Moose to Eagle Mountain',
    names: ['lutsen mountains', 'lutsen', 'lutsen ski resort'],
    keywords: [
      ['lutsen ski runs', 'phrase'],
      ['minnesota ski trail map', 'phrase'],
    ],
    // the town on Lake Superior, its lodges, the summer: hiking, the alpine slide, golf, the snowmobile trails
    negatives: ['hiking', 'superior hiking trail', 'mountain bike', 'alpine slide', 'snowmobile', 'summer', 'golf', 'lodge',
      'cabin', 'condo', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  'welch-village': {
    short: 'Welch Village',
    path: 'Welch-Village',
    area: 'East Slopes to Back Bowl',
    names: ['welch village', 'welch village ski area', 'welch village mn'],
    keywords: [
      ['welch village ski runs', 'phrase'],
      ['welch village back bowl', 'phrase'],
    ],
    // the town of Welch and its river tubing, the grape juice, the summer
    negatives: ['tubing', 'cannon river', 'grape', 'juice', 'canoe', 'camping', 'campground', 'bike', 'biking', 'hiking', 'summer', 'golf', 'wedding',
      'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'lift tickets', 'season pass', 'discount'],
  },
  'mt-hood-meadows': {
    short: 'Hood Meadows',
    path: 'Mt-Hood-Meadows',
    area: 'Cascade to Heather Canyon',
    names: ['mt hood meadows', 'mount hood meadows', 'hood meadows'],
    keywords: [],
    // the mountain's climbs and its other ski areas (Timberline, Skibowl), the summer
    negatives: ['climb', 'climbing', 'summit', 'timberline', 'skibowl', 'cooper spur', 'camping', 'hiking'],
  },
  skibowl: {
    short: 'Skibowl',
    path: 'Skibowl',
    area: 'Multorpor to the Outback',
    // bare "ski bowl" is a run or a lift at many a resort: only with Mt. Hood
    names: ['mt hood skibowl', 'mount hood skibowl', 'skibowl oregon', 'mt hood ski bowl'],
    keywords: [
      ['government camp ski map', 'phrase'],
      ['skibowl night skiing map', 'phrase'],
    ],
    // its tubing, its summer park, and the mountain's other ski areas
    negatives: ['montana', 'missoula', 'snowbowl', 'arizona', 'flagstaff', 'tubing', 'cosmic', 'adventure park', 'alpine slide', 'summer', 'bike', 'biking',
      'timberline', 'meadows', 'cooper spur', 'summit pass', 'climb', 'climbing', 'hiking', 'hike', 'camping', 'lodging', 'hotel', 'cabins', 'jobs', 'webcam',
      'weather', 'snow report', 'road conditions', 'season pass'],
  },
  'stevens-pass': {
    short: 'Stevens Pass',
    path: 'Stevens-Pass',
    area: 'Front Side & Mill Valley',
    names: ['stevens pass', 'stevens pass ski', 'stevens pass resort'],
    keywords: [],
    // the highway pass itself (road conditions, cameras, closures), the Pacific Crest Trail's hikers, the summer
    negatives: ['road conditions', 'pass report', 'cameras', 'webcam', 'closure', 'highway', 'wsdot', 'pct', 'hiking',
      'bike park', 'summer', 'lodging', 'jobs'],
  },
  snoqualmie: {
    short: 'Snoqualmie',
    path: 'Snoqualmie',
    area: 'Summit West to Alpental',
    // bare "snoqualmie" is a town, a falls, a casino and a valley: only with skiing or the resort's name
    names: ['summit at snoqualmie', 'snoqualmie ski', 'snoqualmie ski resort', 'alpental'],
    keywords: [
      ['snoqualmie ski map', 'phrase'],
      ['snoqualmie pass ski map', 'phrase'],
      ['summit central trail map', 'phrase'],
    ],
    negatives: ['falls', 'casino', 'lodge spa', 'railway', 'train museum', 'pass report', 'road conditions', 'cameras', 'webcam', 'closure', 'wsdot', 'pct', 'tunnel',
      'hiking', 'hike', 'biking', 'bike', 'tubing', 'nordic', 'cross country', 'summer', 'lift tickets', 'lodging', 'hotel', 'real estate', 'jobs', 'weather', 'snow report',
      'season pass'],
  },
  'mt-spokane': {
    short: 'Mt. Spokane',
    path: 'Mt-Spokane',
    area: 'Frontside & Northwood',
    // bare "spokane" is the city: only with the mountain or skiing
    names: ['mt spokane', 'mount spokane', 'mt spokane ski park'],
    keywords: [
      ['mt spokane ski runs', 'phrase'],
      ['spokane ski map', 'phrase'],
      ['northwood mt spokane', 'phrase'],
    ],
    // the state park's hikes, huckleberries, Nordic and snowmobile trails (other maps), the tubing hill and the high school; the city
    negatives: ['state park', 'hiking', 'hike', 'huckleberry', 'nordic', 'cross country', 'snowshoe', 'snowmobile', 'sno park', 'tubing', 'high school', 'bike',
      'biking', 'summer', 'camping', 'cabin', 'webcam', 'weather', 'snow report', 'road conditions', 'lift tickets', 'season pass', 'jobs', 'hotel', 'airport'],
  },
  '49-degrees-north': {
    short: '49 North',
    path: '49-North',
    area: 'Chewelah and Angel Peak',
    // bare "49 degrees north" is also a latitude: only with skiing
    names: ['49 degrees north ski', '49 north ski', '49 degrees north ski resort'],
    keywords: [
      ['49 degrees north trail map', 'phrase'],
      ['49 north trail map', 'phrase'],
    ],
    negatives: ['latitude', 'parallel', 'border', 'countries', 'cities', 'restaurant', 'summer', 'hiking', 'bike', 'real estate',
      'cabins', 'lodging', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  loon: {
    short: 'Loon',
    path: 'Loon',
    area: 'North Peak to South Peak',
    // "loon" alone is the bird (and the Canadian dollar): only with the resort's names or a map
    names: ['loon mountain', 'loon mountain resort', 'loon ski'],
    keywords: [
      ['loon trail map', 'exact'],
      ['loon nh trail map', 'exact'],
    ],
    // the bird, the coin, the summer (the gondola rides, the zip lines, the bikes), lodging
    negatives: ['bird', 'birds', 'call', 'dollar', 'coin', 'lake', 'summer', 'zip line', 'zipline', 'bike park',
      'mountain bike', 'hiking', 'lodging', 'condo', 'hotel', 'jobs', 'wedding'],
  },
  'bretton-woods': {
    short: 'Bretton Woods',
    path: 'Bretton-Woods',
    area: 'Rosebrook to West Mountain',
    // bare "bretton woods" is mostly the 1944 conference and the monetary system: only with skiing or a map
    names: ['bretton woods ski resort', 'bretton woods ski', 'bretton woods nh'],
    keywords: [
      ['bretton woods trail map', 'exact'],
      ['bretton woods ski map', 'exact'],
    ],
    // the conference and the money, the grand hotel, the cog railway, the Nordic center, the summer
    negatives: ['conference', 'agreement', 'system', 'institutions', 'imf', 'world bank', 'gold standard', 'dollar',
      '1944', 'economics', 'hotel', 'spa', 'wedding', 'golf', 'cog railway', 'nordic', 'cross country', 'canopy tour',
      'zipline', 'summer', 'hiking', 'jobs', 'webcam', 'weather'],
  },
  cannon: {
    short: 'Cannon',
    path: 'Cannon',
    area: 'the summit to Mittersill',
    // never bare "cannon": the guns, the cameras, Cannon Beach
    names: ['cannon mountain', 'cannon mountain nh', 'cannon mountain ski area'],
    keywords: [
      ['mittersill trail map', 'phrase'],
      ['cannon mountain ski runs', 'phrase'],
      ['franconia notch ski map', 'phrase'],
    ],
    negatives: ['tramway', 'tram tickets', 'aerial tram', 'hiking', 'hike', 'cliff', 'climbing', 'camping', 'campground', 'biking', 'bike', 'summer',
      'cannon beach', 'camera', 'lift tickets', 'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'season pass'],
  },
  alyeska: {
    short: 'Alyeska',
    path: 'Alyeska',
    area: 'the North Face to Max\'s',
    // never bare "alyeska": the pipeline company
    names: ['alyeska resort', 'alyeska ski resort', 'mount alyeska', 'girdwood'],
    keywords: [
      ['alyeska trail map', 'phrase'],
      ['alyeska ski map', 'phrase'],
      ['alyeska ski runs', 'phrase'],
      ['alyeska north face map', 'phrase'],
    ],
    negatives: ['pipeline', 'pipeline service', 'tram tickets', 'aerial tram', 'nordic', 'winner creek', 'hiking', 'hike', 'biking', 'bike', 'summer', 'spa',
      'lift tickets', 'lodging', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'road conditions', 'season pass'],
  },
  'sun-valley': {
    short: 'Sun Valley',
    path: 'Sun-Valley',
    area: 'Baldy & Dollar Mountain',
    // bare "sun valley" is also a Los Angeles neighbourhood and towns in Nevada and elsewhere: only with Idaho's
    // names or a map
    names: ['sun valley idaho', 'sun valley resort'],
    keywords: [
      ['sun valley trail map', 'exact'],
      ['sun valley ski map', 'exact'],
      ['baldy sun valley trail map', 'exact'],
      ['dollar mountain trail map', 'exact'],
    ],
    // the other Sun Valleys, the summer (golf, the ice show, the bikes), the lodge and the conferences
    negatives: ['los angeles', 'california', 'nevada', 'reno', 'arizona', 'golf', 'ice show', 'summer',
      'mountain bike', 'hiking', 'lodge', 'inn', 'real estate', 'jobs', 'wedding', 'film festival', 'writers'],
  },
  'grand-targhee': {
    short: 'Targhee',
    path: 'Grand-Targhee',
    area: "Fred's & Peaked Mountains",
    names: ['grand targhee', 'grand targhee resort', 'targhee'],
    keywords: [],
    // the national forest, the summer (the music festivals, the bike park), lodging
    negatives: ['national forest', 'caribou', 'bluegrass', 'music festival', 'summer', 'bike park', 'hiking',
      'camping', 'lodging', 'jobs', 'wedding'],
  },
  'sun-peaks': {
    short: 'Sun Peaks',
    path: 'Sun-Peaks',
    area: 'Tod, Sundance & Morrisey',
    names: ['sun peaks', 'sun peaks resort'],
    keywords: [
      ['sun peaks piste map', 'phrase'],
    ],
    // the summer (the bike park, golf, the wine festival), the housing, lodging
    negatives: ['bike park', 'mountain bike', 'golf', 'hiking', 'alpine blooms', 'wine festival', 'concert', 'summer',
      'lodge', 'hotel', 'real estate', 'homes for sale', 'jobs', 'wedding'],
  },
  revelstoke: {
    short: 'Revelstoke',
    path: 'Revelstoke',
    area: 'Stoke, Ripper & North Bowl',
    // bare "revelstoke" is mostly the town (and a dam and a national park): the map keywords only
    names: ['revelstoke', 'revelstoke mountain resort'],
    keywords: [
      ['revelstoke piste map', 'phrase'],
      ['revelstoke north bowl map', 'phrase'],
    ],
    // the town, the national park and the dam, the summer (the coaster, the bikes), the heli-skiing, lodging
    negatives: ['national park', 'dam', 'hiking', 'mountain bike', 'bike park', 'coaster', 'golf', 'summer',
      'snowmobile', 'sledding', 'heli', 'hotel', 'real estate', 'road conditions', 'jobs', 'weather'],
  },
  'big-white': {
    short: 'Big White',
    path: 'Big-White',
    area: 'Gem Lake, Cliff & Powder',
    // bare "big white" is also a colour and a shark: the resort's full names and the map keywords only
    names: ['big white ski resort', 'big white kelowna', 'big white bc'],
    keywords: [
      ['big white piste map', 'phrase'],
      ['big white ski map', 'phrase'],
      ['big white gem lake map', 'phrase'],
    ],
    // the shark and the paint, the tubing and the skating, the summer (bikes, hikes), lodging, the webcams
    negatives: ['shark', 'paint', 'dress', 'shirt', 'tubing', 'skating', 'mountain bike', 'bike park', 'hiking',
      'summer', 'webcam', 'hotel', 'condo', 'real estate', 'homes for sale', 'jobs', 'road conditions', 'weather'],
  },
  silverstar: {
    short: 'SilverStar',
    path: 'SilverStar',
    area: 'Comet & Putnam Creek',
    // bare "silver star" is a medal, a casino and a car dealer: only with skiing or the mountain
    names: ['silver star ski resort', 'silverstar mountain resort', 'silver star vernon'],
    keywords: [
      ['silverstar trail map', 'exact'],
      ['silver star ski map', 'phrase'],
      ['silver star piste map', 'phrase'],
      ['putnam creek trail map', 'phrase'],
    ],
    // the medal, the casino, the car dealers and the jewellery, the bike park and the summer, tubing, lodging, the webcams
    negatives: ['medal', 'casino', 'mercedes', 'jewelry', 'jewellery', 'earrings', 'necklace', 'bike park',
      'mountain bike', 'hiking', 'summer', 'tubing', 'skating', 'nordic', 'cross country', 'webcam', 'hotel', 'condo',
      'real estate', 'homes for sale', 'jobs', 'road conditions', 'weather'],
  },
  cypress: {
    short: 'Cypress',
    path: 'Cypress',
    area: 'Black Mtn & Strachan',
    // bare "cypress" is a tree, a testing tool, a city in Texas and one in California, and a gardens in Florida: only with the mountain, skiing or Vancouver
    names: ['cypress mountain', 'cypress ski resort', 'cypress mountain bc'],
    keywords: [
      ['cypress mountain ski runs', 'phrase'],
      ['cypress mountain vancouver map', 'phrase'],
      ['west vancouver ski map', 'phrase'],
    ],
    // the cross country and snowshoe trails (another map), the tubing, the light show, the summer's hikes and the bus; the tree and its namesakes
    negatives: ['nordic', 'cross country', 'snowshoe', 'tubing', 'snow tube', 'lights to the lodge', 'mountain coaster', 'hiking', 'bike', 'biking', 'summer',
      'shuttle', 'bus', 'parking', 'webcam', 'weather', 'snow report', 'lift tickets', 'season pass', 'jobs', 'hotel', 'texas', 'california', 'florida',
      'gardens', 'tree', 'trees', 'testing', 'hills'],
  },
  whitewater: {
    short: 'Whitewater',
    path: 'Whitewater',
    area: 'Raven, Summit & Glory',
    // bare "whitewater" is rafting everywhere, a city in Wisconsin, a park and a canal: only with skiing or Nelson
    names: ['whitewater ski resort', 'whitewater mountain resort', 'whitewater bc'],
    keywords: [
      ['whitewater ski map', 'phrase'],
      ['nelson bc ski map', 'phrase'],
    ],
    negatives: ['rafting', 'raft', 'kayak', 'kayaking', 'canoe', 'river', 'rapids', 'wisconsin', 'uw', 'university', 'water park', 'preserve', 'canyon',
      'hiking', 'biking', 'summer', 'nordic', 'cross country', 'webcam', 'hotel', 'lodging', 'real estate', 'jobs', 'weather', 'cookbook'],
  },
  'red-mountain': {
    short: 'Red Mountain',
    path: 'Red-Mountain',
    area: 'Granite, Grey & Paradise',
    // bare "red mountain" is also a park in Alabama and in Arizona, a pass in Colorado and a spa resort in Utah: only with
    // skiing or Rossland
    names: ['red mountain ski resort', 'red mountain rossland', 'red mountain bc'],
    keywords: [
      ['red mountain ski map', 'phrase'],
      ['rossland ski map', 'phrase'],
    ],
    // the other Red Mountains, the summer (Rossland's bike trails), the cross-country club, lodging, the webcams
    negatives: ['alabama', 'birmingham', 'arizona', 'mesa', 'utah', 'st george', 'ivins', 'spa', 'colorado', 'pass',
      'mountain bike', 'hiking', 'summer', 'seven summits', 'nordic', 'cross country', 'webcam', 'hotel', 'condo',
      'real estate', 'homes for sale', 'jobs', 'road conditions', 'weather'],
  },
  panorama: {
    short: 'Panorama',
    path: 'Panorama',
    area: 'Taynton Bowl & Sun Bowl',
    // bare "panorama" is a photo, a TV programme and a software firm: only with skiing or the place
    names: ['panorama ski resort', 'panorama mountain resort', 'panorama bc skiing'],
    keywords: [
      ['panorama ski trail map', 'exact'],
      ['panorama ski map', 'phrase'],
      ['panorama mountain trail map', 'phrase'],
      ['taynton bowl map', 'phrase'],
    ],
    // photos, the TV programme, the software and the other Panoramas, the bike park and the summer, lodging, the webcams
    negatives: ['photo', 'photography', 'camera', 'iphone', 'bbc', 'software', 'city', 'hills', 'bike park',
      'mountain bike', 'golf', 'hot springs', 'hiking', 'summer', 'webcam', 'hotel', 'condo', 'real estate',
      'homes for sale', 'jobs', 'road conditions', 'weather'],
  },
  'kicking-horse': {
    short: 'Kicking Horse',
    path: 'Kicking-Horse',
    area: 'CPR Ridge, T1 & Feuz Bowl',
    // bare "kicking horse" is mostly the coffee (and a pass, a river and a casino): the resort's names only
    names: ['kicking horse mountain resort', 'kicking horse ski resort', 'kicking horse golden bc'],
    keywords: [
      ['kicking horse piste map', 'phrase'],
      ['kicking horse ski map', 'phrase'],
      ['kicking horse cpr ridge map', 'phrase'],
    ],
    // the coffee, the casino, the river and the pass, the bears, the summer (bikes, via ferrata), lodging, webcams
    negatives: ['coffee', 'beans', 'espresso', 'casino', 'river', 'rafting', 'pass', 'campground', 'bear', 'boo',
      'mountain bike', 'bike park', 'via ferrata', 'hiking', 'summer', 'webcam', 'hotel', 'lodge', 'condo',
      'real estate', 'jobs', 'road conditions', 'weather'],
  },
  fernie: {
    short: 'Fernie',
    path: 'Fernie',
    area: 'Currie, Cedar & Polar Peak',
    // bare "fernie" is mostly the town (and its brewery): the map keywords only
    names: ['fernie', 'fernie alpine resort'],
    keywords: [
      ['fernie piste map', 'phrase'],
      ['fernie polar peak map', 'phrase'],
    ],
    // the town, the summer (bikes, hiking, the river), the cat-skiing, the cross-country trails, lodging
    negatives: ['brewery', 'brewing', 'mountain bike', 'bike park', 'hiking', 'fishing', 'golf', 'summer', 'nordic',
      'cross country', 'cat skiing', 'snowmobile', 'hotel', 'lodge', 'condo', 'real estate', 'jobs', 'road conditions',
      'weather', 'webcam'],
  },
  kimberley: {
    short: 'Kimberley',
    path: 'Kimberley',
    area: 'Northstar and Black Forest',
    // bare "kimberley" is the town, a region of Australia and a city in South Africa: only with skiing
    names: ['ski kimberley', 'kimberley ski', 'kimberley alpine resort'],
    keywords: [
      ['kimberley bc trail map', 'phrase'],
      ['kimberley ski hill map', 'phrase'],
    ],
    negatives: ['australia', 'western australia', 'south africa', 'big hole', 'cruise', 'golf', 'mountain bike', 'hiking', 'nordic',
      'cross country', 'summer', 'hotel', 'condo', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  apex: {
    short: 'Apex Mountain',
    path: 'Apex-Mountain',
    area: 'Gunbarrel to the Wildside',
    // bare "apex" is a game, a town and a hundred companies: only with the mountain or skiing
    names: ['apex mountain', 'apex mountain resort', 'apex ski resort'],
    keywords: [
      ['apex ski hill map', 'phrase'],
      ['penticton ski map', 'phrase'],
    ],
    negatives: ['legends', 'apex legends', 'nc', 'north carolina', 'summer', 'hiking', 'mountain bike', 'nordic', 'cross country', 'skating',
      'tube park', 'hotel', 'cabin', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  'silver-mountain': {
    short: 'Silver Mtn',
    path: 'Silver-Mtn',
    area: 'Kellogg & Wardner Peaks',
    // bare "silver mountain" is any mountain of that name, a winery and a mine too: only with the resort, skiing or Idaho
    names: ['silver mountain resort', 'silver mountain ski resort', 'silver mountain idaho'],
    keywords: [
      ['silver mountain ski map', 'phrase'],
      ['silver mountain ski runs', 'phrase'],
      ['kellogg idaho ski map', 'phrase'],
    ],
    negatives: ['waterpark', 'water park', 'silver rapids', 'summer', 'hiking', 'hike', 'biking', 'bike', 'golf', 'gondola', 'tubing', 'winery', 'wine',
      'mine', 'mining', 'lodging', 'hotel', 'condo', 'condos', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'season pass', 'silverstar', 'silverton'],
  },
  'lookout-pass': {
    short: 'Lookout Pass',
    path: 'Lookout-Pass',
    area: 'Eagle Peak & Runt Mountain',
    names: ['lookout pass', 'lookout pass ski area', 'lookout pass idaho', 'lookout pass montana'],
    keywords: [
      ['lookout pass ski runs', 'phrase'],
      ['lookout pass eagle peak', 'phrase'],
      ['mullan idaho ski map', 'phrase'],
    ],
    // the highway pass and its cameras, the Hiawatha bike trail the same company runs, fire lookouts
    negatives: ['hiawatha', 'bike', 'biking', 'summer', 'hiking', 'hike', 'snowmobile', 'snowmobiling', 'i-90', 'road conditions', 'road report', 'webcam', 'camera', 'cameras',
      'weather', 'snow report', 'lodging', 'hotel', 'motel', 'rv', 'jobs', 'lift tickets', 'season pass', 'lookout mountain', 'fire lookout'],
  },
  'pebble-creek': {
    short: 'Pebble Creek',
    path: 'Pebble-Creek',
    area: 'Skyline & Sunshine Lifts',
    names: ['pebble creek ski area', 'pebble creek idaho', 'pebble creek skiing', 'pebble creek ski resort'],
    keywords: [
      ['pocatello ski trail map', 'phrase'],
      ['inkom ski area', 'phrase'],
      ['pocatello ski runs', 'phrase'],
    ],
    // golf courses, homes and schools of the same name all over the country; the summer
    negatives: ['golf', 'golf course', 'apartments', 'homes', 'homes for sale', 'hoa', 'elementary', 'school', 'church', 'nursing', 'dental', 'tampa',
      'arizona', 'goodyear', 'hiking', 'bike', 'biking', 'summer', 'wedding', 'concert', 'lodging', 'hotel', 'jobs', 'webcam', 'weather',
      'snow report', 'road conditions', 'lift tickets', 'season pass'],
  },
  'bogus-basin': {
    short: 'Bogus Basin',
    path: 'Bogus-Basin',
    area: 'Shafer Butte & Deer Point',
    names: ['bogus basin', 'bogus basin ski resort', 'bogus basin idaho'],
    keywords: [
      ['bogus basin ski runs', 'phrase'],
      ['boise ski map', 'phrase'],
    ],
    // the road up, the summer coaster and the hiking and bike trails are searched as "bogus basin" too
    negatives: ['summer', 'hiking', 'mountain bike', 'bike', 'nordic', 'cross country', 'snowshoe', 'coaster', 'tubing', 'road', 'jobs',
      'webcam', 'weather', 'season pass', 'real estate', 'concert'],
  },
  'banff-sunshine': {
    short: 'Banff Sunshine',
    path: 'Banff-Sunshine',
    area: "Goat's Eye & Lookout",
    names: ['banff sunshine', 'sunshine village', 'banff sunshine village'],
    keywords: [
      ['sunshine village piste map', 'phrase'],
      ['delirium dive map', 'phrase'],
    ],
    // the summer (the meadows, hiking, the gondola), the town and the parking, lodging
    negatives: ['meadows', 'hiking', 'hike', 'gondola', 'summer', 'parking', 'shuttle', 'lodge', 'hotel', 'webcam',
      'jobs', 'wedding', 'camping'],
  },
  'lake-louise': {
    short: 'Lake Louise',
    path: 'Lake-Louise',
    area: 'Front Side, Back & Larch',
    // bare "lake louise" is the lake and its hotel: only with skiing
    names: ['lake louise ski', 'lake louise ski resort', 'lake louise ski area'],
    keywords: [
      ['lake louise trail map', 'exact'],
      ['lake louise ski map', 'phrase'],
      ['lake louise piste map', 'phrase'],
    ],
    // the lake in summer (hiking, canoes, the gondola, the bears, parking), the hotels, skating and sleighs, the town
    negatives: ['hiking', 'hike', 'hikes', 'canoe', 'kayak', 'gondola', 'summer', 'parking', 'shuttle', 'moraine lake',
      'fairmont', 'chateau', 'hotel', 'hostel', 'camping', 'campground', 'skating', 'sleigh', 'tennessee', 'webcam',
      'weather', 'jobs'],
  },
  'castle-mountain': {
    short: 'Castle Mtn',
    path: 'Castle-Mountain',
    area: 'The Chutes & Mount Haig',
    // bare "castle mountain" is the peak by Banff, its hikes and chalets: only with skiing or the resort
    names: ['castle mountain resort', 'castle mountain ski resort', 'ski castle mountain'],
    keywords: [
      ['castle mountain ski map', 'phrase'],
      ['castle mountain alberta trail map', 'phrase'],
    ],
    negatives: ['hiking', 'hike', 'hikes', 'climbing', 'lookout', 'junction', 'banff', 'chalet', 'chalets', 'hostel', 'camping',
      'campground', 'summer', 'huckleberry festival', 'hotel', 'real estate', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  'marmot-basin': {
    short: 'Marmot Basin',
    path: 'Marmot-Basin',
    area: 'The Knob to Eagle Ridge',
    // bare "marmot" is the animal and the clothing brand; "jasper" the town and its park
    names: ['marmot basin', 'marmot basin ski resort', 'ski marmot basin'],
    keywords: [
      ['marmot basin runs', 'phrase'],
      ['jasper ski map', 'exact'],
    ],
    negatives: ['jacket', 'jackets', 'tent', 'sleeping bag', 'hiking', 'summer', 'wildfire', 'hotel', 'lodge', 'cabins',
      'jobs', 'webcam', 'weather', 'road conditions'],
  },
  nakiska: {
    short: 'Nakiska',
    path: 'Nakiska',
    area: 'Gold Chair & Monster Glades',
    names: ['nakiska', 'nakiska ski hill', 'nakiska ski resort'],
    keywords: [
      ['nakiska runs', 'phrase'],
      ['kananaskis ski map', 'phrase'],
    ],
    // the tube park is as much searched as the hill
    negatives: ['tube park', 'tubing', 'snowshoe', 'snowshoeing', 'hiking', 'summer', 'olympics', 'kananaskis village', 'nordic spa', 'hotel',
      'lodge', 'jobs', 'webcam', 'weather', 'road conditions'],
  },
  'mont-tremblant': {
    short: 'Mont-Tremblant',
    path: 'Tremblant',
    area: 'South, North & Soleil',
    names: ['mont tremblant', 'tremblant', 'mount tremblant'],
    keywords: [
      ['carte des pistes tremblant', 'phrase'],
      ['tremblant north side map', 'phrase'],
    ],
    // the village, the town and the national park, lodging, the summer (golf, hiking, the luge, Ironman)
    negatives: ['village', 'hotel', 'lodging', 'condo', 'chalet', 'golf', 'hiking', 'randonnee', 'luge',
      'ironman', 'casino', 'parc national', 'national park', 'camping', 'webcam', 'jobs', 'emploi'],
  },
  'mont-sainte-anne': {
    short: 'Mont Ste-Anne',
    path: 'Mt-Ste-Anne',
    area: 'South, North, West Sides',
    names: ['mont sainte anne', 'mont ste anne', 'mount sainte anne'],
    keywords: [
      ['carte des pistes mont sainte anne', 'phrase'],
      ['plan des pistes mont sainte anne', 'phrase'],
    ],
    // the bike park and its world cup, the falls and the canyon, the shrine nearby, lodging, the cross-country center
    negatives: ['velo', 'bike', 'mountain bike', 'world cup', 'enduro', 'canyon', 'chutes', 'falls', 'basilique', 'basilica', 'golf', 'camping', 'hotel',
      'chalet', 'condo', 'chateau', 'spa', 'randonnee', 'hiking', 'cross country', 'ski de fond', 'webcam', 'emploi', 'jobs', 'meteo', 'weather'],
  },
  bromont: {
    short: 'Bromont',
    path: 'Bromont',
    area: 'All Seven Sides',
    // bare "bromont" is the town: only with skiing or the mountain
    names: ['ski bromont', 'bromont ski', 'bromont mountain'],
    keywords: [
      ['carte des pistes bromont', 'phrase'],
      ['bromont trail map', 'exact'],
    ],
    // the town, the water park and the bike park, lodging, the horse shows and the balloons
    negatives: ['parc aquatique', 'water park', 'velo', 'bike', 'mountain bike', 'golf', 'hotel', 'chalet', 'spa',
      'condo', 'camping', 'equestre', 'horse', 'randonnee', 'hiking', 'webcam', 'emploi', 'jobs', 'meteo'],
  },
  'mont-orford': {
    short: 'Mont Orford',
    path: 'Mont-Orford',
    area: 'Orford, Giroux & Alfred',
    // bare "orford" is towns in Suffolk, Tasmania and New Hampshire: only with the mountain
    names: ['mont orford', 'ski mont orford', 'mount orford'],
    keywords: [
      ['carte des pistes mont orford', 'phrase'],
      ['plan des pistes mont orford', 'phrase'],
    ],
    // the national park and its campgrounds and hikes, the music center, lodging, the gondola in summer
    negatives: ['parc national', 'national park', 'camping', 'randonnee', 'hiking', 'velo', 'bike', 'golf', 'musique', 'music', 'festival',
      'hotel', 'chalet', 'condo', 'spa', 'ete', 'summer', 'automne', 'webcam', 'emploi', 'jobs', 'meteo', 'weather'],
  },
  gore: {
    short: 'Gore Mountain',
    path: 'Gore-Mountain',
    area: 'Gore to North Creek',
    // bare "gore" is films and a surname: only with the mountain
    names: ['gore mountain', 'gore mtn'],
    keywords: [
      ['gore ski map', 'phrase'],
      ['gore ski trails', 'phrase'],
    ],
    // the summer (hiking, the mountain bikes, the fall gondola rides), lodging, the garnet mine
    negatives: ['hiking', 'mountain bike', 'summer', 'fall', 'foliage', 'hotel', 'lodging', 'cabins', 'rental', 'jobs',
      'webcam', 'wedding', 'garnet', 'al gore', 'movie'],
  },
  windham: {
    short: 'Windham',
    path: 'Windham',
    area: 'East Peak to Westside',
    // bare "windham" is towns in four New England states, a county and a hotel chain misspelt: only with the mountain, skiing or a map
    names: ['windham mountain', 'windham mountain club', 'ski windham'],
    keywords: [
      ['windham ski trails', 'phrase'],
      ['windham ski runs', 'phrase'],
      ['windham ny skiing', 'phrase'],
    ],
    // the club's membership, its tubing park, spa and golf, the bike park; the towns, the county and the hotels
    negatives: ['membership', 'wyndham', 'maine', 'new hampshire', 'connecticut', 'vermont', 'county', 'high school', 'tubing', 'spa', 'golf', 'bike', 'biking',
      'summer', 'hiking', 'fire tower', 'lodging', 'hotel', 'condo', 'airbnb', 'real estate', 'homes for sale', 'jobs', 'webcam', 'weather', 'snow report',
      'lift tickets', 'season pass'],
  },
  belleayre: {
    short: 'Belleayre',
    path: 'Belleayre',
    area: 'Gondola to Lightning Quad',
    names: ['belleayre', 'belleayre mountain', 'belleayre ski center'],
    keywords: [
      ['belleayre ski runs', 'phrase'],
      ['belleayre ski slopes', 'phrase'],
      ['highmount ny skiing', 'phrase'],
    ],
    // the lake beach, the summer music festival and the bikes, the cross-country trails; lodging, the planned resort, the day's conditions
    negatives: ['beach', 'festival', 'concert', 'summer', 'hiking', 'bike', 'biking', 'fall', 'foliage', 'gondola ride', 'cross country', 'nordic', 'campground',
      'lodging', 'hotel', 'airbnb', 'cabins', 'real estate', 'homes for sale', 'resort development', 'jobs', 'webcam', 'weather', 'snow report', 'lift tickets',
      'season pass', 'wedding'],
  },
  'greek-peak': {
    short: 'Greek Peak',
    path: 'Greek-Peak',
    area: 'Visions Express to Lift 5',
    names: ['greek peak', 'greek peak mountain resort', 'greek peak ny'],
    keywords: [
      ['greek peak ski runs', 'phrase'],
      ['greek peak ski slopes', 'phrase'],
      ['cortland ny skiing', 'phrase'],
    ],
    // the lodge, its indoor waterpark and the spa, the tubing, the coaster and the summer; Greece's mountains and the merchandise shop
    negatives: ['hope lake', 'waterpark', 'water park', 'cascades', 'spa', 'lodging', 'hotel', 'condo', 'campground', 'tubing', 'coaster', 'zipline',
      'ropes course', 'outdoor center', 'summer', 'hiking', 'bike', 'biking', 'wedding', 'birthday', 'greece', 'olympus', 'merch', 'jobs', 'webcam',
      'weather', 'snow report', 'lift tickets', 'season pass'],
  },
  'holiday-valley': {
    short: 'Holiday Valley',
    path: 'Holiday-Valley',
    area: 'SnowPine to Spruce Lake',
    names: ['holiday valley', 'holiday valley resort', 'holiday valley ny'],
    keywords: [
      ['ellicottville ski map', 'phrase'],
      ['holiday valley ski runs', 'phrase'],
      ['holiday valley ski slopes', 'phrase'],
    ],
    // HoliMont, the private club next door; the inn and the lodge, the golf, the coaster and the climbing park, the tubing
    negatives: ['holimont', 'inn', 'tamarack', 'lodging', 'hotel', 'condo', 'chalet', 'cabin', 'golf', 'coaster', 'sky high', 'zipline', 'tubing',
      'summer', 'hiking', 'bike', 'biking', 'wedding', 'real estate', 'jobs', 'webcam', 'weather', 'snow report', 'lift tickets', 'season pass'],
  },
};

/** Keywords for a resort's names: the first gets the full set. */
function keywordsFor(names) {
  const [first, ...rest] = names;
  const kws = [
    [`${first} trail map`, 'exact'],
    [`${first} ski map`, 'exact'],
    [`${first} trail map`, 'phrase'],
    [`${first} ski map`, 'phrase'],
    [`${first} ski trails`, 'phrase'],
    [`${first} trail list`, 'phrase'],
    [`${first} run map`, 'phrase'],
  ];
  if (!first.includes(' ')) kws.push([`${first} mountain map`, 'phrase']);
  for (const n of rest) kws.push([`${n} trail map`, 'exact'], [`${n} trail map`, 'phrase'], [`${n} ski map`, 'phrase']);
  return kws;
}

// Searches the trail-map campaign doesn't want: what else
// people look for with a resort's name. Negative keywords don't match plurals
// or misspellings, so those are listed too.
const TRAIL_MAP_NEGATIVES = [
  // summer and other sports: the app is winter trail maps
  'bike', 'bikes', 'biking', 'mtb', 'mountain bike', 'mountain biking', 'bike park', 'hike', 'hikes',
  'hiking', 'summer', 'golf', 'disc golf', 'zipline', 'zip line', 'alpine slide', 'coaster',
  'trail running', 'foliage', 'fishing', 'camping', 'horseback', 'atv', 'snowmobile', 'snowmobiling',
  // (not "snowshoe": Snowshoe Mountain is a resort; the sport's other words instead)
  'snowshoes', 'snowshoeing', 'snowshoe tour', 'snowshoe tours', 'snowshoe rental', 'nordic', 'cross country', 'xc', 'fat bike', 'tubing', 'ice skating',
  'waterpark', 'water park',
  // lodging, food, property
  'hotel', 'hotels', 'lodging', 'condo', 'condos', 'airbnb', 'vrbo', 'rental', 'rentals', 'real estate',
  'homes for sale', 'restaurant', 'restaurants', 'dining', 'menu', 'brewery',
  // tickets and prices
  'lift ticket', 'lift tickets', 'ticket', 'tickets', 'epic pass', 'ikon pass', 'season pass',
  'indy pass', 'price', 'prices', 'cost', 'deals', 'discount', 'coupon',
  // reports the app doesn't have
  'weather', 'forecast', 'snow report', 'webcam', 'webcams', 'web cam', 'cam', 'cams', 'live cam',
  'grooming report', 'lift status', 'trails open', 'open today', 'closed', 'closure', 'closures',
  'hours', 'opening day', 'closing day', 'snowfall', 'snow depth', 'parking', 'shuttle', 'bus',
  'directions', 'airport', 'address',
  // jobs
  'job', 'jobs', 'employment', 'careers', 'hiring', 'salary', 'internship',
  // trail-map merchandise
  'poster', 'posters', 'framed', 'canvas', 'art', 'artwork', 'decor', 'puzzle', 'jigsaw', 'shirt',
  't shirt', 'tshirt', 'hoodie', 'sweatshirt', 'mug', 'glass', 'glasses', 'pint glass', 'blanket',
  'pillow', 'rug', 'ornament', 'sticker', 'stickers', 'wallpaper', 'vintage', '3d', 'wood', 'wooden',
  'carved', 'painting', 'etsy', 'amazon', 'buy', 'shop',
  // news
  'accident', 'death', 'died', 'dies', 'killed', 'injury', 'lawsuit', 'avalanche', 'crash', 'news',
  // other services
  'wedding', 'weddings', 'conference', 'employee', 'lessons', 'ski school', 'demo', 'tuning',
  'lockers', 'daycare', 'childcare',
];

// ------------------------------------------------------- shared ad lines

const RESORT_SHARED_HEADLINES = [
  'Tap a Run to Mark It Skied',
  "See What's Left to Ski",
  'Free, No App to Download',
  'Works Offline on the Mountain',
  'Log Every Ski Trip',
  'Share Your Trip Recap',
  'Skier-Rated Trail Conditions',
  'My Ski Runs',
];

const FREE_LINE = 'A free, independent web app. No app download or sign-up, and it works offline once opened.';
const TRIPS_LINE = 'Log every trip, see runs that are new to you and your difficulty mix, and share a recap.';

// ------------------------------------------------- "Ski Run Tracker" ads
// pinned: the two headlines that alternate in position 1 (the search's own
// words); headlines: the group's own lines, then TRACKER_SHARED_HEADLINES fill
// it to 15; path: display path 1.

const TRACKER_GROUPS = [
  {
    name: 'Ski Run Tracker',
    path: 'Ski-Run-Tracker',
    pinned: ['Free Ski Run Tracker', 'Track Every Run You Ski'],
    headlines: ['East Coast to the West Coast'],
    lead: "Tap the runs you ski on the resort's own trail map. See your progress and what's left.",
    keywords: [
      ['ski run tracker', 'exact'],
      ['ski trail tracker', 'exact'],
      ['track ski runs', 'exact'],
      ['ski run tracker', 'phrase'],
      ['ski trail tracker', 'phrase'],
      ['ski run tracker app', 'phrase'],
      ['track ski runs', 'phrase'],
      ['track my ski runs', 'phrase'],
      ['app to track ski runs', 'phrase'],
      ['ski run log', 'phrase'],
      ['ski run logger', 'phrase'],
      ['ski run counter', 'phrase'],
      ['ski runs app', 'phrase'],
      ['snowboard run tracker', 'phrase'],
      ['ski tracker app', 'phrase'],
      ['ski tracking app', 'phrase'],
      ['free ski tracker', 'phrase'],
    ],
  },
  {
    name: 'Ski Trail Checklist',
    path: 'Trail-Checklist',
    pinned: ['Your Ski Trail Checklist', 'Check Off Every Ski Run'],
    headlines: ['Ski Every Trail on the Map', 'Progress by Difficulty'],
    lead: "Every run on the trail map is a checkbox. Tap the ones you ski and see what's left.",
    keywords: [
      ['ski trail checklist', 'exact'],
      ['ski every run', 'exact'],
      ['ski trail checklist', 'phrase'],
      ['ski run checklist', 'phrase'],
      ['ski every run', 'phrase'],
      ['ski every trail', 'phrase'],
      ['ski resort checklist', 'phrase'],
      ['ski bucket list app', 'phrase'],
      ['ski run list app', 'phrase'],
      ['runs skied', 'phrase'],
      ['trails skied', 'phrase'],
    ],
  },
  {
    name: 'Ski Trip Log',
    path: 'Ski-Trip-Log',
    pinned: ['Your Ski Trip Log', 'Log Every Ski Day'],
    headlines: ['Day-by-Day Run Log', 'Runs That Are New to You', 'Free Ski Journal App'],
    lead: 'Name each trip, tap the runs you ski, and get a day-by-day log with your toughest runs.',
    keywords: [
      ['ski log app', 'exact'],
      ['ski journal app', 'exact'],
      ['ski log app', 'phrase'],
      ['ski journal app', 'phrase'],
      ['ski diary app', 'phrase'],
      ['ski day log', 'phrase'],
      ['ski trip log', 'phrase'],
      ['ski days tracker', 'phrase'],
      ['ski logbook', 'phrase'],
      ['snowboard log app', 'phrase'],
      ['ski journal', 'phrase'],
      ['ski log', 'phrase'],
    ],
  },
  {
    name: 'Interactive Trail Maps',
    path: 'Trail-Maps',
    pinned: ['Interactive Ski Trail Maps', 'Offline Ski Trail Maps'],
    headlines: ['Search Any Run by Name', 'Add It to Your Home Screen'],
    lead: "The resorts' own trail maps, every run clickable. Search a run and the map zooms to it.",
    keywords: [
      ['interactive ski trail map', 'exact'],
      ['ski trail maps', 'exact'],
      ['interactive ski trail map', 'phrase'],
      ['interactive ski map', 'phrase'],
      ['ski trail map app', 'phrase'],
      ['ski trail maps app', 'phrase'],
      ['ski resort map app', 'phrase'],
      ['ski map app', 'phrase'],
      ['offline ski map', 'phrase'],
      ['offline ski trail map', 'phrase'],
      ['ski resort trail maps', 'phrase'],
    ],
  },
  {
    name: 'Brand',
    path: 'Ski-Run-Tracker',
    pinned: ['My Ski Runs', 'My Ski Runs: Track Every Run'],
    headlines: [],
    lead: "Tap the runs you ski on the resort's own trail map. See your progress and what's left.",
    keywords: [
      ['myskiruns', 'exact'],
      ['my ski runs', 'exact'],
      ['myskiruns app', 'exact'],
      ['my ski runs', 'phrase'],
      ['my ski runs app', 'phrase'],
    ],
  },
];

// Tracking searches the app doesn't answer: automatic GPS tracking and
// watches, other apps by name, other "ski" things.
const TRACKER_NEGATIVES = [
  'gps', 'watch', 'apple watch', 'garmin', 'fitbit', 'smartwatch', 'wear os', 'speed', 'speedometer',
  'altimeter', 'vertical', 'heart rate', 'strava', 'slopes app', 'ski tracks', 'skitracks', 'epicmix',
  'epic mix', 'epic', 'my epic', 'ikon', 'fatmap', 'snocru', 'skiing yeti', 'trace snow', 'carv',
  'jet ski', 'jetski', 'water ski', 'waterski', 'ski boat', 'skierg', 'ski erg', 'ski machine',
  'simulator', 'indoor', 'game', 'games', 'roblox', 'minecraft', 'nordic', 'cross country', 'xc',
  'backcountry', 'touring', 'skate ski', 'apk', 'mod', 'hack', 'job', 'jobs', 'career', 'careers',
  'beacon', 'transceiver', 'avalanche', 'airtag', 'device', 'lift line', 'wait time', 'wait times',
  'weather', 'forecast', 'snow report', 'cabin', 'cabins', 'log home', 'log homes', 'magazine',
  'subscription',
];

// ----------------------------------------------------------- assets

const CALLOUTS = (total, resorts) => [
  'Free to Use',
  'No App to Download',
  'No Sign-Up Needed',
  'Works Offline',
  'No GPS Needed',
  'Trip Recaps to Share',
  'Skier-Rated Conditions',
  `${total}+ Runs on ${resorts}+ Maps`,
  'Phone, Tablet or Computer',
  'Add to Your Home Screen',
];

// Sitelinks per campaign, the resorts with the most runs first. Google shows at
// most 6 with an ad on a computer (support.google.com/google-ads/answer/2375416),
// so a longer list adds nothing, and Google Ads may refuse one.
const MAX_SITELINKS = 20;

// An eastern resort's own sitelinks, in place of the campaign's (its biggest
// resorts, all western): others in its region first, then the best known.
// Google shows at most 6.
const EAST_SITELINKS = {
  Vermont: ['killington', 'stowe', 'okemo', 'sugarbush', 'jay-peak', 'stratton'],
  'New Hampshire': ['bretton-woods', 'cannon', 'waterville-valley', 'attitash', 'gunstock'],
  Maine: ['sunday-river', 'sugarloaf'],
  'New York': ['whiteface', 'gore', 'holiday-valley', 'greek-peak', 'windham', 'belleayre'],
  Quebec: ['mont-tremblant', 'mont-sainte-anne', 'bromont', 'mont-orford'],
  Michigan: ['mount-bohemia', 'boyne-mountain', 'the-highlands', 'nubs-nob', 'snowriver', 'lutsen'],
  Minnesota: ['lutsen', 'welch-village', 'mount-bohemia', 'boyne-mountain'],
};
const EAST_BEST_KNOWN = ['killington', 'stowe', 'sunday-river', 'sugarloaf', 'okemo', 'sugarbush', 'mont-tremblant'];
const MAX_EAST_SITELINKS = 6;

// sitelinks of the "Ski Run Tracker" campaign: the best-known resorts
const TRACKER_SITELINKS = ['killington', 'stowe', 'vail', 'breckenridge', 'park-city', 'whistler-blackcomb'];

// Other map panels get sitelinks of their own (distinct pages); peak: the
// trail-list group whose runs the panel shows, for the run count
const PANEL_SITELINKS = {
  vail: [
    { panel: 'back-bowls', peak: 'back-bowls', text: 'Vail Back Bowls Map', line: 'Sun Down, Sun Up, China, Siberia' },
    { panel: 'blue-sky', peak: 'blue-sky', text: 'Blue Sky Basin Map', line: "Pete's Bowl and Earl's Bowl" },
  ],
  'palisades-tahoe': [
    { panel: 'alpine-front', peak: 'alpine', text: 'Alpine Meadows Trail Map', line: "Alpine's front and back sides" },
  ],
  'crystal-mountain': [
    { panel: 'northway', peak: 'north', text: 'Crystal Northway Map', line: 'Brand-X, Glory Days, Paradise' },
  ],
  'big-bear': [
    { panel: 'bear-mountain', peak: 'bear-mountain', text: 'Bear Mountain Trail Map', line: 'Geronimo, Park Run, Central Park' },
    { panel: 'snow-valley', peak: 'snow-valley', text: 'Snow Valley Trail Map', line: 'Wine Rock to Thunder Mountain' },
  ],
  'arapahoe-basin': [
    { panel: 'zuma-bowl', peak: 'montezuma-bowl', text: 'Zuma Bowl Trail Map', line: 'Zuma Cornice to Elk Meadows' },
  ],
  telluride: [
    { panel: 'black-iron-bowl', peak: 'prospect-hike-to', text: 'Black Iron Bowl Map', line: 'Palmyra Peak and its chutes' },
  ],
  'crested-butte': [
    { panel: 'teocalli-bowls', peak: 'high-lift', text: 'Teocalli Bowls Map', line: 'The High Lift\'s 16 numbered runs' },
  ],
};

// ---------------------------------------------------------- checking

const LIMITS = { headline: 30, description: 90, path: 15, sitelink: 25, sitelinkLine: 35, callout: 25, snippet: 25 };
const errors = [];

/** The first alternative within the limit for `kind` (an error if none is). */
function fit(kind, ...alternatives) {
  const ok = alternatives.find((t) => t.length <= LIMITS[kind]);
  if (ok === undefined) errors.push(`${kind} over ${LIMITS[kind]} characters: "${alternatives.at(-1)}"`);
  return ok ?? alternatives.at(-1);
}

function checkText(kind, text, where) {
  if (text.length > LIMITS[kind]) errors.push(`${where}: ${kind} over ${LIMITS[kind]} characters: "${text}"`);
  if (!/^[\x20-\x7e]+$/.test(text)) errors.push(`${where}: non-ASCII character in "${text}"`);
  if (text !== text.trim() || text.includes('  ')) errors.push(`${where}: stray spaces in "${text}"`);
  if (kind === 'headline' && text.includes('!')) errors.push(`${where}: headlines can't have "!": "${text}"`);
  if (kind === 'path' && /\s/.test(text)) errors.push(`${where}: display path with a space: "${text}"`);
}

function checkKeyword(text, where) {
  if (!/^[a-z0-9][a-z0-9 '&.-]*$/.test(text)) errors.push(`${where}: keyword "${text}" has an unusual character`);
  if (text.length > 80 || text.split(' ').length > 10) errors.push(`${where}: keyword "${text}" too long`);
}

// ------------------------------------------------------------ build

const resorts = [];
for (const entry of RESORTS) {
  const ads = RESORT_ADS[entry.id];
  if (!ads) {
    errors.push(`resort "${entry.id}" (${entry.name}) has no entry in RESORT_ADS`);
    continue;
  }
  const { trails, peaks } = await import(`../../src/data/resorts/${entry.id}/trails.ts`);
  const perPeak = Object.fromEntries(peaks.map((p) => [p.id, trails.filter((t) => t.peak === p.id).length]));
  resorts.push({ ...entry, ...ads, count: trails.length, perPeak, east: EAST.has(entry.region) });
}
for (const id of Object.keys(RESORT_ADS)) {
  if (!RESORTS.some((r) => r.id === id)) errors.push(`RESORT_ADS has "${id}", which isn't in src/resorts.ts`);
}

const total = resorts.reduce((n, r) => n + r.count, 0);
const resortUrl = (id, panel) => `${SITE}?resort=${id}${panel ? `&panel=${panel}` : ''}`;
const campaignName = Object.fromEntries(CAMPAIGNS.map((c) => [c.key, c.name]));

// "18 resorts in Vermont, ...": regions east to west (too many to list: the two ends)
const rank = (region) => (REGION_ORDER.includes(region) ? REGION_ORDER.indexOf(region) : REGION_ORDER.length);
const regions = [...new Set(resorts.map((r) => r.region))].sort((a, b) => rank(a) - rank(b));
const listed = (names) => `${names.slice(0, -1).join(', ')} and ${names.at(-1)}`;
const resortsLine = fit(
  'description',
  `${resorts.length} resorts in ${listed(regions)}.`,
  `${resorts.length} resorts in ${listed(regions.map((r) => (r === 'British Columbia' ? 'BC' : r)))}.`,
  `${resorts.length} resorts from ${regions[0]} to ${regions.at(-1)}.`,
);

const TRACKER_SHARED_HEADLINES = [
  'Tap the Runs You Skied',
  "On the Resort's Own Trail Map",
  'No GPS, Just Tap the Map',
  'Works Offline on the Mountain',
  fit('headline', `${resorts.length} Resorts, ${total.toLocaleString('en-US')} Runs`),
  "See What's Left to Ski",
  'Free, No App to Download',
  'Log Every Ski Trip',
  'Share Your Trip Recap',
  'Skier-Rated Trail Conditions',
  'Vail, Stowe, Park City & More',
  'My Ski Runs',
];

const sitelinkFor = (r) => ({
  text: fit('sitelink', `${r.name} Trail Map`, `${r.name} Map`, `${r.short} Trail Map`),
  line1: `${r.count} runs to check off`,
  line2: r.area,
  url: resortUrl(r.id),
});
const byId = (id) => resorts.find((r) => r.id === id);
// the most runs first (snippets show 10 at most)
const biggest = [...resorts].sort((a, b) => b.count - a.count);
const eastern = biggest.filter((r) => r.east);
const western = biggest.filter((r) => !r.east);
const names = (list) => list.map((r) => r.name).slice(0, 10);

/** An eastern resort's sitelinks: its neighbors, then the best known. */
const eastSitelinks = (r) =>
  [...new Set([...(EAST_SITELINKS[r.region] ?? []), ...EAST_BEST_KNOWN])]
    .filter((id) => id !== r.id)
    .slice(0, MAX_EAST_SITELINKS)
    .map((id) => sitelinkFor(byId(id)));

/** One ad group: its responsive search ad, keywords, negatives and (eastern resorts) own sitelinks and snippet. */
const groups = [];

for (const r of resorts) {
  const name = r.name;
  const headlines = [
    { text: fit('headline', `${name} Trail Map`, `${r.short} Trail Map`), pin: 1 },
    {
      text: fit('headline', `Interactive ${name} Trail Map`, `Interactive ${r.short} Trail Map`, `Interactive ${r.short} Map`),
      pin: 1,
    },
    { text: fit('headline', `${name} Run Tracker`, `${r.short} Run Tracker`) },
    {
      text: fit(
        'headline',
        `${r.count} ${r.short} Runs to Check Off`,
        `${r.count} ${r.short} Runs, One Map`,
        `${r.count} Runs to Check Off`,
      ),
    },
    { text: fit('headline', `Ski Every Run at ${r.short}`, `Ski Every ${r.short} Run`) },
    { text: fit('headline', `Track the ${r.short} Runs You Ski`, `Track Your ${r.short} Runs`) },
    { text: r.area },
    ...RESORT_SHARED_HEADLINES.map((text) => ({ text })),
  ];
  const descriptions = [
    fit(
      'description',
      `Tap any of the ${r.count} runs on the ${name} trail map to mark it skied. See what's left.`,
      `Tap any of ${r.count} runs on the ${name} trail map to mark it skied. See what's left.`,
      `Tap any of ${r.count} runs on the ${name} trail map to mark it skied.`,
    ),
    FREE_LINE,
    TRIPS_LINE,
    fit('description', `Rate today's conditions on any ${r.short} run and see what other skiers report.`),
  ];
  groups.push({
    campaign: 'maps',
    name,
    url: resortUrl(r.id),
    path1: r.path,
    path2: 'Trail-Map',
    headlines,
    descriptions,
    keywords: [...keywordsFor(r.names), ...(r.keywords ?? [])],
    negatives: r.negatives ?? [],
    sitelinks: r.east ? eastSitelinks(r) : [],
    snippet: r.east ? names(eastern) : [],
  });
}

for (const g of TRACKER_GROUPS) {
  const headlines = g.pinned.map((text) => ({ text, pin: 1 }));
  for (const text of [...g.headlines, ...TRACKER_SHARED_HEADLINES]) {
    if (headlines.length < 15 && !headlines.some((h) => h.text === text)) headlines.push({ text });
  }
  groups.push({
    campaign: 'tracker',
    name: g.name,
    url: SITE,
    path1: g.path,
    path2: '',
    headlines,
    descriptions: [g.lead, FREE_LINE, TRIPS_LINE, resortsLine],
    keywords: g.keywords,
    negatives: [],
    sitelinks: [],
    snippet: [],
  });
}

const campaignNegatives = {
  maps: TRAIL_MAP_NEGATIVES,
  tracker: TRACKER_NEGATIVES,
};

// the campaigns' own; an ad group with its own shows those instead
const sitelinks = {
  maps: western.flatMap((r) => [
    sitelinkFor(r),
    ...(PANEL_SITELINKS[r.id] ?? []).map((p) => ({
      text: p.text,
      line1: `${r.perPeak[p.peak] ?? errors.push(`${r.id}: no trail-list group "${p.peak}"`)} runs to check off`,
      line2: p.line,
      url: resortUrl(r.id, p.panel),
    })),
  ]).slice(0, MAX_SITELINKS),
  tracker: TRACKER_SITELINKS.map((id) => sitelinkFor(byId(id))),
};

// rounded down, so the callout stays true as resorts are added
const callouts = CALLOUTS((Math.floor(total / 1000) * 1000).toLocaleString('en-US'), Math.floor(resorts.length / 10) * 10);

// Structured snippets: Google shows at most 10 values
const snippets = {
  maps: names(western),
  tracker: regions.slice(0, 10),
};

// ------------------------------------------------------------ checks

for (const g of groups) {
  const where = `${campaignName[g.campaign]} > ${g.name}`;
  if (g.headlines.length < 3 || g.headlines.length > 15) errors.push(`${where}: ${g.headlines.length} headlines`);
  if (g.descriptions.length < 2 || g.descriptions.length > 4) errors.push(`${where}: ${g.descriptions.length} descriptions`);
  const seen = new Set();
  for (const h of g.headlines) {
    checkText('headline', h.text, where);
    if (seen.has(h.text.toLowerCase())) errors.push(`${where}: headline twice: "${h.text}"`);
    seen.add(h.text.toLowerCase());
  }
  for (const d of g.descriptions) checkText('description', d, where);
  for (const p of [g.path1, g.path2].filter(Boolean)) checkText('path', p, where);
  const kwSeen = new Set();
  for (const [text, match] of g.keywords) {
    checkKeyword(text, where);
    if (kwSeen.has(`${match}:${text}`)) errors.push(`${where}: keyword twice: ${match} "${text}"`);
    kwSeen.add(`${match}:${text}`);
  }
  for (const n of g.negatives) checkKeyword(n, `${where} (negative)`);
}
for (const [key, list] of Object.entries(campaignNegatives)) {
  if (new Set(list).size !== list.length) errors.push(`${campaignName[key]}: a negative keyword is listed twice`);
  for (const n of list) checkKeyword(n, `${campaignName[key]} (negative)`);
}
// a keyword containing one of its negatives would never show an ad
const contains = (text, phrase) => ` ${text} `.includes(` ${phrase} `);
for (const g of groups) {
  for (const n of [...campaignNegatives[g.campaign], ...g.negatives]) {
    for (const [text] of g.keywords) {
      if (contains(text, n)) errors.push(`${campaignName[g.campaign]} > ${g.name}: negative "${n}" blocks keyword "${text}"`);
    }
  }
}
const sitelinkLists = [
  ...Object.entries(sitelinks).map(([key, list]) => [`${campaignName[key]} sitelinks`, list]),
  ...groups.filter((g) => g.sitelinks.length).map((g) => [`${campaignName[g.campaign]} > ${g.name} sitelinks`, g.sitelinks]),
];
for (const [where, list] of sitelinkLists) {
  for (const s of list) {
    checkText('sitelink', s.text, where);
    checkText('sitelinkLine', s.line1, where);
    checkText('sitelinkLine', s.line2, where);
  }
  if (new Set(list.map((s) => s.url)).size !== list.length) errors.push(`${where}: two sitelinks share a page`);
  if (new Set(list.map((s) => s.text)).size !== list.length) errors.push(`${where}: two sitelinks share a text`);
}
for (const c of callouts) checkText('callout', c, 'callouts');
for (const [key, values] of Object.entries(snippets)) {
  if (values.length < 3) errors.push(`${campaignName[key]}: a structured snippet needs 3 values`);
  for (const v of values) checkText('snippet', v, `${campaignName[key]} snippet`);
}
for (const g of groups) for (const v of g.snippet) checkText('snippet', v, `${campaignName[g.campaign]} > ${g.name} snippet`);

if (errors.length) {
  console.error(`Not written: ${errors.length} problem(s)\n  ${errors.join('\n  ')}`);
  process.exit(1);
}

// ------------------------------------------------------------ write

/** CSV text: a header row, then one row per object. */
function csv(columns, rows) {
  const cell = (v) => {
    const s = v == null ? '' : String(v);
    return /[",\n]/.test(s) ? `"${s.replaceAll('"', '""')}"` : s;
  };
  return [columns, ...rows.map((r) => columns.map((c) => r[c]))].map((r) => r.map(cell).join(',')).join('\n') + '\n';
}

const MATCH = { exact: 'Exact', phrase: 'Phrase' };
const files = {
  '1-campaigns.csv': csv(
    ['Campaign', 'Campaign type', 'Campaign status', 'Budget', 'Networks', 'Bid strategy type', 'Maximum CPC bid limit',
      'Languages', 'Final URL suffix'],
    CAMPAIGNS.map((c) => ({
      Campaign: c.name,
      'Campaign type': 'Search',
      'Campaign status': 'Paused',
      Budget: c.budget.toFixed(2),
      Networks: 'Google Search',
      'Bid strategy type': 'Maximize clicks',
      'Maximum CPC bid limit': c.cpcLimit.toFixed(2),
      Languages: c.languages,
      'Final URL suffix': `utm_source=google&utm_medium=cpc&utm_campaign=${c.utm}`,
    })),
  ),
  '2-locations.csv': csv(
    ['Campaign', 'Location', 'Location ID'],
    CAMPAIGNS.flatMap((c) => LOCATIONS.map((l) => ({ Campaign: c.name, Location: l.name, 'Location ID': l.id }))),
  ),
  '3-ad-groups.csv': csv(
    ['Campaign', 'Ad group', 'Ad group status'],
    groups.map((g) => ({ Campaign: campaignName[g.campaign], 'Ad group': g.name, 'Ad group status': 'Enabled' })),
  ),
  '4-keywords.csv': csv(
    ['Campaign', 'Ad group', 'Keyword', 'Criterion type', 'Status'],
    groups.flatMap((g) =>
      g.keywords.map(([text, match]) => ({
        Campaign: campaignName[g.campaign],
        'Ad group': g.name,
        Keyword: text,
        'Criterion type': MATCH[match],
        Status: 'Enabled',
      })),
    ),
  ),
  '5-negative-keywords.csv': csv(
    ['Campaign', 'Ad group', 'Keyword', 'Criterion type'],
    [
      ...CAMPAIGNS.flatMap((c) =>
        campaignNegatives[c.key].map((k) => ({ Campaign: c.name, Keyword: k, 'Criterion type': 'Campaign negative phrase' })),
      ),
      ...groups.flatMap((g) =>
        g.negatives.map((k) => ({
          Campaign: campaignName[g.campaign],
          'Ad group': g.name,
          Keyword: k,
          'Criterion type': 'Negative phrase',
        })),
      ),
    ],
  ),
  '6-responsive-search-ads.csv': csv(
    [
      'Campaign', 'Ad group', 'Status', 'Final URL', 'Path 1', 'Path 2',
      ...Array.from({ length: 15 }, (_, i) => [`Headline ${i + 1}`, `Headline ${i + 1} position`]).flat(),
      ...Array.from({ length: 4 }, (_, i) => [`Description ${i + 1}`, `Description ${i + 1} position`]).flat(),
    ],
    groups.map((g) => ({
      Campaign: campaignName[g.campaign],
      'Ad group': g.name,
      Status: 'Enabled',
      'Final URL': g.url,
      'Path 1': g.path1,
      'Path 2': g.path2,
      ...Object.fromEntries(g.headlines.flatMap((h, i) => [[`Headline ${i + 1}`, h.text], [`Headline ${i + 1} position`, h.pin ?? '']])),
      ...Object.fromEntries(g.descriptions.map((d, i) => [`Description ${i + 1}`, d])),
    })),
  ),
  // an empty Ad group: the whole campaign's
  '7-sitelinks.csv': csv(
    ['Campaign', 'Ad group', 'Link text', 'Description line 1', 'Description line 2', 'Final URL'],
    [
      ...CAMPAIGNS.map((c) => ({ campaign: c.key, sitelinks: sitelinks[c.key] })),
      ...groups,
    ].flatMap((x) =>
      x.sitelinks.map((s) => ({
        Campaign: campaignName[x.campaign],
        'Ad group': x.name,
        'Link text': s.text,
        'Description line 1': s.line1,
        'Description line 2': s.line2,
        'Final URL': s.url,
      })),
    ),
  ),
  '8-callouts.csv': csv(
    ['Campaign', 'Callout text'],
    CAMPAIGNS.flatMap((c) => callouts.map((t) => ({ Campaign: c.name, 'Callout text': t }))),
  ),
  '9-structured-snippets.csv': csv(
    ['Campaign', 'Ad group', 'Header', 'Snippet values'],
    [
      ...CAMPAIGNS.map((c) => ({ campaign: c.key, snippet: snippets[c.key] })),
      ...groups.filter((g) => g.snippet.length),
    ].map((x) => ({
      Campaign: campaignName[x.campaign],
      'Ad group': x.name,
      Header: 'Destinations',
      'Snippet values': x.snippet.join(';'),
    })),
  ),
};

mkdirSync(OUT, { recursive: true });
for (const [name, text] of Object.entries(files)) writeFileSync(join(OUT, name), text);

// preview.md: every ad, keyword and asset, for reading and review
const md = [
  '# Google Ads campaign: preview',
  '',
  `Generated by \`npm run ads:build\` from \`build.mjs\` (don't edit by hand). ${resorts.length} resorts, ` +
    `${total.toLocaleString('en-US')} runs. Headlines marked *(pin 1)* alternate in position 1; Google picks the ` +
    'rest of each ad from the lists.',
  '',
];
for (const c of CAMPAIGNS) {
  md.push(`## ${c.name}`, '');
  md.push(
    `$${c.budget.toFixed(2)}/day, Maximize clicks (max CPC $${c.cpcLimit.toFixed(2)}), Google Search only, ` +
      `${LOCATIONS.map((l) => l.name).join(' and ')}, languages ${c.languages}.`,
    '',
  );
  for (const g of groups.filter((x) => x.campaign === c.key)) {
    const display = `myskiruns.app/${[g.path1, g.path2].filter(Boolean).join('/')}`;
    md.push(`### ${g.name}`, '', `Final URL: ${g.url} (shown as ${display})`, '');
    md.push('| Headlines | | Descriptions |', '|---|---|---|');
    for (let i = 0; i < Math.max(g.headlines.length, g.descriptions.length); i++) {
      const h = g.headlines[i];
      md.push(`| ${h ? `${h.text}${h.pin ? ' *(pin 1)*' : ''}` : ''} | ${h ? h.text.length : ''} | ${g.descriptions[i] ?? ''} |`);
    }
    const kws = g.keywords.map(([t, m]) => (m === 'exact' ? `[${t}]` : `"${t}"`));
    md.push('', `Keywords: ${kws.join(', ')}`);
    if (g.negatives.length) md.push('', `Negative keywords (this ad group): ${g.negatives.join(', ')}`);
    if (g.sitelinks.length) md.push('', `Sitelinks (this ad group): ${g.sitelinks.map((s) => s.text).join(', ')}`);
    if (g.snippet.length) md.push('', `Structured snippet (this ad group, Destinations): ${g.snippet.join(', ')}`);
    md.push('');
  }
  md.push(`**Negative keywords (whole campaign, phrase match):** ${campaignNegatives[c.key].join(', ')}`, '');
  md.push('**Sitelinks:**', '', '| Text | Line 1 | Line 2 | Page |', '|---|---|---|---|');
  for (const s of sitelinks[c.key]) md.push(`| ${s.text} | ${s.line1} | ${s.line2} | ${s.url} |`);
  md.push('', `**Callouts:** ${callouts.join(' · ')}`, '', `**Structured snippet (Destinations):** ${snippets[c.key].join(', ')}`, '');
}
writeFileSync(join(HERE, 'preview.md'), md.join('\n'));

const count = (k) => groups.reduce((n, g) => n + g[k].length, 0);
console.log(
  `Wrote ${Object.keys(files).length} files to ${OUT} and preview.md: ${CAMPAIGNS.length} campaigns, ` +
    `${groups.length} ad groups, ${count('keywords')} keywords, ` +
    `${Object.values(campaignNegatives).reduce((n, l) => n + l.length, 0) + count('negatives')} negative keywords, ` +
    `${groups.length} ads, ${sitelinkLists.reduce((n, [, l]) => n + l.length, 0)} sitelinks.`,
);
