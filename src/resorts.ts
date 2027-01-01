import type { PeakData, Trail } from './types';

/** A trail's overlay: line segments and/or a label marker, in percent of the
 * map image (see scripts/applyTrailProposals.mjs). */
export interface TrailPath {
  segments: number[][][];
  label?: number[];
  source: string;
}

/** One trail map image and the overlays drawn on it. */
export interface MapPanel {
  id: string;
  /** shown on the panel switcher when a resort has several panels */
  name: string;
  /** trail map image under public/ */
  mapSrc: string;
  paths: Record<string, TrailPath>;
}

export interface Resort {
  id: string;
  name: string;
  /** the trail map: one image, or several panels (Vail: Front Side, Back
   * Bowls, Blue Sky Basin), each with its own overlays; a trail may be drawn
   * on more than one */
  maps: MapPanel[];
  /** areas (peaks) in the order the trail list groups them */
  peaks: PeakData[];
  trails: Trail[];
}

/** A resort in the picker. Its trail list and overlays load when it is
 * opened: each resort's data is its own chunk (vite.config.ts), so a visit
 * downloads the resorts it opens, not all of them. */
export interface ResortEntry {
  id: string;
  name: string;
  /** state or province, for the picker's search and grouping */
  region: string;
  /** other places the picker's search finds it by (Heavenly's second state, the lake) */
  also?: string[];
  load: () => Promise<Resort>;
}

type TrailsModule = { peaks: PeakData[]; trails: Trail[] };
type PathsModule = { default: unknown };

const pathsOf = (doc: PathsModule) => (doc.default as { trails: Record<string, TrailPath> }).trails;

/** A resort drawn on a single map image, public/maps/<id>.jpg. */
function oneMap(
  id: string,
  name: string,
  region: string,
  trails: () => Promise<TrailsModule>,
  paths: () => Promise<PathsModule>,
  also?: string[],
): ResortEntry {
  return {
    id,
    name,
    region,
    also,
    load: async () => {
      const [t, p] = await Promise.all([trails(), paths()]);
      const maps = [{ id: 'map', name: 'Trail map', mapSrc: `/maps/${id}.jpg`, paths: pathsOf(p) }];
      return { id, name, maps, peaks: t.peaks, trails: t.trails };
    },
  };
}

/** A resort drawn on several map panels (one trail list; per panel its overlays in
 * src/data/resorts/<id>/panels/<panel>/ and its map in public/maps/<id>-<panel>.jpg). */
function panels(
  id: string,
  name: string,
  region: string,
  trails: () => Promise<TrailsModule>,
  maps: { id: string; name: string; paths: () => Promise<PathsModule> }[],
  also?: string[],
): ResortEntry {
  return {
    id,
    name,
    region,
    also,
    load: async () => {
      const [t, ps] = await Promise.all([trails(), Promise.all(maps.map((m) => m.paths()))]);
      const panelMaps = maps.map((m, i) => ({ id: m.id, name: m.name, mapSrc: `/maps/${id}-${m.id}.jpg`, paths: pathsOf(ps[i]) }));
      return { id, name, maps: panelMaps, peaks: t.peaks, trails: t.trails };
    },
  };
}

// To add a resort: put its data in src/data/resorts/<id>/ and its map in
// public/maps/<id>.jpg (docs/trail-map-playbook.md), then list it here with
// its state or province (the picker searches and groups by it; `also`, other
// places it searches by). A
// resort drawn on several panels keeps one trail list and, per panel, its
// overlays in src/data/resorts/<id>/panels/<panel>/ and its map in
// public/maps/<id>-<panel>.jpg.
export const RESORTS: ResortEntry[] = [
  oneMap('killington', 'Killington', 'Vermont', () => import('./data/resorts/killington/trails'), () => import('./data/resorts/killington/trailPaths.json')),
  oneMap('stowe', 'Stowe', 'Vermont', () => import('./data/resorts/stowe/trails'), () => import('./data/resorts/stowe/trailPaths.json')),
  oneMap('okemo', 'Okemo', 'Vermont', () => import('./data/resorts/okemo/trails'), () => import('./data/resorts/okemo/trailPaths.json')),
  oneMap('sugarbush', 'Sugarbush', 'Vermont', () => import('./data/resorts/sugarbush/trails'), () => import('./data/resorts/sugarbush/trailPaths.json')),
  oneMap('jay-peak', 'Jay Peak', 'Vermont', () => import('./data/resorts/jay-peak/trails'), () => import('./data/resorts/jay-peak/trailPaths.json')),
  oneMap('whiteface', 'Whiteface', 'New York', () => import('./data/resorts/whiteface/trails'), () => import('./data/resorts/whiteface/trailPaths.json')),
  oneMap('winter-park', 'Winter Park', 'Colorado', () => import('./data/resorts/winter-park/trails'), () => import('./data/resorts/winter-park/trailPaths.json')),
  oneMap('breckenridge', 'Breckenridge', 'Colorado', () => import('./data/resorts/breckenridge/trails'), () => import('./data/resorts/breckenridge/trailPaths.json')),
  oneMap('copper-mountain', 'Copper Mountain', 'Colorado', () => import('./data/resorts/copper-mountain/trails'), () => import('./data/resorts/copper-mountain/trailPaths.json')),
  oneMap('keystone', 'Keystone', 'Colorado', () => import('./data/resorts/keystone/trails'), () => import('./data/resorts/keystone/trailPaths.json')),
  panels('vail', 'Vail', 'Colorado', () => import('./data/resorts/vail/trails'), [
    { id: 'front-side', name: 'Front Side', paths: () => import('./data/resorts/vail/panels/front-side/trailPaths.json') },
    { id: 'back-bowls', name: 'Back Bowls', paths: () => import('./data/resorts/vail/panels/back-bowls/trailPaths.json') },
    { id: 'blue-sky', name: 'Blue Sky Basin', paths: () => import('./data/resorts/vail/panels/blue-sky/trailPaths.json') },
  ]),
  oneMap('hunter', 'Hunter Mountain', 'New York', () => import('./data/resorts/hunter/trails'), () => import('./data/resorts/hunter/trailPaths.json')),
  oneMap('attitash', 'Attitash', 'New Hampshire', () => import('./data/resorts/attitash/trails'), () => import('./data/resorts/attitash/trailPaths.json'),
    ['Attitash Mountain', 'Bear Peak', 'Bartlett', 'North Conway', 'Mount Washington Valley', 'NH']),
  oneMap('cranmore', 'Cranmore', 'New Hampshire', () => import('./data/resorts/cranmore/trails'), () => import('./data/resorts/cranmore/trailPaths.json'),
    ['Cranmore Mountain Resort', 'Mount Cranmore', 'North Conway', 'Skimobile', 'Meister Hut', 'White Mountains', 'NH']),
  oneMap('gunstock', 'Gunstock', 'New Hampshire', () => import('./data/resorts/gunstock/trails'), () => import('./data/resorts/gunstock/trailPaths.json'),
    ['Gunstock Mountain Resort', 'Gilford', 'Laconia', 'Lakes Region', 'Lake Winnipesaukee', 'Belknap', 'Panorama', 'NH']),
  oneMap('mount-sunapee', 'Mount Sunapee', 'New Hampshire', () => import('./data/resorts/mount-sunapee/trails'), () => import('./data/resorts/mount-sunapee/trailPaths.json'),
    ['Mount Sunapee Resort', 'Mt. Sunapee', 'Lake Sunapee', 'Newbury', 'Sun Bowl', 'North Peak', 'South Peak', 'NH']),
  oneMap('waterville-valley', 'Waterville Valley', 'New Hampshire', () => import('./data/resorts/waterville-valley/trails'), () => import('./data/resorts/waterville-valley/trailPaths.json'),
    ['Waterville Valley Resort', 'Waterville', 'Mount Tecumseh', 'Mt. Tecumseh', 'Green Peak', 'High Country', 'Campton', 'White Mountains', 'NH']),
  oneMap('ragged', 'Ragged Mountain', 'New Hampshire', () => import('./data/resorts/ragged/trails'), () => import('./data/resorts/ragged/trailPaths.json'),
    ['Ragged Mountain Resort', 'Spear Mountain', 'Pinnacle Peak', 'Danbury', 'New London', 'NH']),
  oneMap('wildcat', 'Wildcat Mountain', 'New Hampshire', () => import('./data/resorts/wildcat/trails'), () => import('./data/resorts/wildcat/trailPaths.json')),
  oneMap('sunday-river', 'Sunday River', 'Maine', () => import('./data/resorts/sunday-river/trails'), () => import('./data/resorts/sunday-river/trailPaths.json')),
  oneMap('sugarloaf', 'Sugarloaf', 'Maine', () => import('./data/resorts/sugarloaf/trails'), () => import('./data/resorts/sugarloaf/trailPaths.json')),
  oneMap('saddleback', 'Saddleback', 'Maine', () => import('./data/resorts/saddleback/trails'), () => import('./data/resorts/saddleback/trailPaths.json'),
    ['Saddleback Mountain', 'Rangeley', 'Kennebago', 'Casablanca', 'ME']),
  oneMap('bolton-valley', 'Bolton Valley', 'Vermont', () => import('./data/resorts/bolton-valley/trails'), () => import('./data/resorts/bolton-valley/trailPaths.json'),
    ['Bolton Valley Resort', 'Bolton', 'Burlington', 'Timberline', 'VT']),
  oneMap('pico', 'Pico Mountain', 'Vermont', () => import('./data/resorts/pico/trails'), () => import('./data/resorts/pico/trailPaths.json'),
    ['Pico', 'Pico Peak', 'Little Pico', 'Outpost', 'Killington', 'Mendon', 'Rutland', 'VT']),
  oneMap('mad-river-glen', 'Mad River Glen', 'Vermont', () => import('./data/resorts/mad-river-glen/trails'), () => import('./data/resorts/mad-river-glen/trailPaths.json'),
    ['MRG', 'General Stark Mountain', 'Stark Mountain', 'Single Chair', 'Ski It If You Can', 'Mad River Valley', 'Fayston', 'Waitsfield', 'VT']),
  oneMap('magic-mountain', 'Magic Mountain', 'Vermont', () => import('./data/resorts/magic-mountain/trails'), () => import('./data/resorts/magic-mountain/trailPaths.json'),
    ['Magic Mountain Ski Area', 'Magic Mtn', 'Glebe Mountain', 'Londonderry', 'Black Line', 'Southern Vermont', 'VT']),
  oneMap('smugglers-notch', "Smugglers' Notch", 'Vermont', () => import('./data/resorts/smugglers-notch/trails'), () => import('./data/resorts/smugglers-notch/trailPaths.json')),
  panels('whistler-blackcomb', 'Whistler Blackcomb', 'British Columbia', () => import('./data/resorts/whistler-blackcomb/trails'), [
    { id: 'main', name: 'Both mountains', paths: () => import('./data/resorts/whistler-blackcomb/panels/main/trailPaths.json') },
    { id: 'symphony', name: 'Symphony', paths: () => import('./data/resorts/whistler-blackcomb/panels/symphony/trailPaths.json') },
    { id: 'glacier', name: 'Glacier', paths: () => import('./data/resorts/whistler-blackcomb/panels/glacier/trailPaths.json') },
  ]),
  oneMap('park-city', 'Park City Mountain', 'Utah', () => import('./data/resorts/park-city/trails'), () => import('./data/resorts/park-city/trailPaths.json')),
  panels('palisades-tahoe', 'Palisades Tahoe', 'California', () => import('./data/resorts/palisades-tahoe/trails'), [
    { id: 'palisades', name: 'Palisades', paths: () => import('./data/resorts/palisades-tahoe/panels/palisades/trailPaths.json') },
    { id: 'alpine-front', name: 'Alpine front', paths: () => import('./data/resorts/palisades-tahoe/panels/alpine-front/trailPaths.json') },
    { id: 'alpine-back', name: 'Alpine back', paths: () => import('./data/resorts/palisades-tahoe/panels/alpine-back/trailPaths.json') },
  ], ['Lake Tahoe']),
  panels('big-sky', 'Big Sky', 'Montana', () => import('./data/resorts/big-sky/trails'), [
    { id: 'main', name: 'All three mountains', paths: () => import('./data/resorts/big-sky/panels/main/trailPaths.json') },
    { id: 'south-face', name: 'South Face', paths: () => import('./data/resorts/big-sky/panels/south-face/trailPaths.json') },
    { id: 'bowl', name: 'The Bowl', paths: () => import('./data/resorts/big-sky/panels/bowl/trailPaths.json') },
  ]),
  panels('heavenly', 'Heavenly', 'California', () => import('./data/resorts/heavenly/trails'), [
    { id: 'main', name: 'California and Nevada', paths: () => import('./data/resorts/heavenly/panels/main/trailPaths.json') },
    { id: 'top-of-gondola', name: 'Top of Gondola', paths: () => import('./data/resorts/heavenly/panels/top-of-gondola/trailPaths.json') },
  ], ['Nevada', 'Lake Tahoe']),
  oneMap('deer-valley', 'Deer Valley', 'Utah', () => import('./data/resorts/deer-valley/trails'), () => import('./data/resorts/deer-valley/trailPaths.json'), ['Park City']),
  oneMap('mt-bachelor', 'Mt. Bachelor', 'Oregon', () => import('./data/resorts/mt-bachelor/trails'), () => import('./data/resorts/mt-bachelor/trailPaths.json'), ['Mount Bachelor', 'Bend']),
  oneMap('steamboat', 'Steamboat', 'Colorado', () => import('./data/resorts/steamboat/trails'), () => import('./data/resorts/steamboat/trailPaths.json'), ['Steamboat Springs']),
  panels('mammoth', 'Mammoth Mountain', 'California', () => import('./data/resorts/mammoth/trails'), [
    { id: 'main', name: 'Whole mountain', paths: () => import('./data/resorts/mammoth/panels/main/trailPaths.json') },
    { id: 'back-side', name: 'Back Side', paths: () => import('./data/resorts/mammoth/panels/back-side/trailPaths.json') },
  ], ['Mammoth', 'Mammoth Lakes']),
  panels('snowmass', 'Snowmass', 'Colorado', () => import('./data/resorts/snowmass/trails'), [
    { id: 'main', name: 'Whole mountain', paths: () => import('./data/resorts/snowmass/panels/main/trailPaths.json') },
    { id: 'hanging-valley', name: 'Hanging Valley', paths: () => import('./data/resorts/snowmass/panels/hanging-valley/trailPaths.json') },
  ], ['Aspen Snowmass', 'Aspen']),
  panels('aspen-mountain', 'Aspen Mountain', 'Colorado', () => import('./data/resorts/aspen-mountain/trails'), [
    { id: 'main', name: 'Whole mountain', paths: () => import('./data/resorts/aspen-mountain/panels/main/trailPaths.json') },
    { id: 'summit', name: 'Summit', paths: () => import('./data/resorts/aspen-mountain/panels/summit/trailPaths.json') },
    { id: 'heros', name: "Hero's", paths: () => import('./data/resorts/aspen-mountain/panels/heros/trailPaths.json') },
  ], ['Ajax', 'Aspen Snowmass', 'Aspen']),
  panels('aspen-highlands', 'Aspen Highlands', 'Colorado', () => import('./data/resorts/aspen-highlands/trails'), [
    { id: 'main', name: 'Whole mountain', paths: () => import('./data/resorts/aspen-highlands/panels/main/trailPaths.json') },
    { id: 'highland-bowl', name: 'Highland Bowl', paths: () => import('./data/resorts/aspen-highlands/panels/highland-bowl/trailPaths.json') },
    { id: 'olympic-bowl', name: 'Olympic Bowl', paths: () => import('./data/resorts/aspen-highlands/panels/olympic-bowl/trailPaths.json') },
  ], ['Highlands', 'Highland Bowl', 'Olympic Bowl', 'Steeplechase', 'Aspen Snowmass', 'Aspen']),
  oneMap('buttermilk', 'Buttermilk', 'Colorado', () => import('./data/resorts/buttermilk/trails'), () => import('./data/resorts/buttermilk/trailPaths.json'), ['Aspen Snowmass', 'Aspen']),
  oneMap('snowbasin', 'Snowbasin', 'Utah', () => import('./data/resorts/snowbasin/trails'), () => import('./data/resorts/snowbasin/trailPaths.json'), ['Ogden']),
  panels('whitefish', 'Whitefish Mountain', 'Montana', () => import('./data/resorts/whitefish/trails'), [
    { id: 'front-side', name: 'Front Side', paths: () => import('./data/resorts/whitefish/panels/front-side/trailPaths.json') },
    { id: 'north-side', name: 'North Side', paths: () => import('./data/resorts/whitefish/panels/north-side/trailPaths.json') },
    { id: 'hellroaring', name: 'Hellroaring Basin', paths: () => import('./data/resorts/whitefish/panels/hellroaring/trailPaths.json') },
  ], ['Big Mountain', 'Whitefish']),
  oneMap('great-divide', 'Great Divide', 'Montana', () => import('./data/resorts/great-divide/trails'), () => import('./data/resorts/great-divide/trailPaths.json'), ['Great Divide Ski Area', 'Mount Belmont', 'Rawhide Gulch', 'Wild West', 'Marysville', 'Helena']),
  oneMap('red-lodge', 'Red Lodge Mountain', 'Montana', () => import('./data/resorts/red-lodge/trails'), () => import('./data/resorts/red-lodge/trailPaths.json'),
    ['Red Lodge', 'Grizzly Peak', 'Cole Creek', 'Beartooth', 'Billings', 'MT']),
  oneMap('bridger-bowl', 'Bridger Bowl', 'Montana', () => import('./data/resorts/bridger-bowl/trails'), () => import('./data/resorts/bridger-bowl/trailPaths.json'), ['Bridger Bowl Ski Area', 'Bridger Mountains', 'The Ridge', 'Bozeman', 'MT']),
  panels('discovery', 'Discovery Ski Area', 'Montana', () => import('./data/resorts/discovery/trails'), [
    { id: 'front', name: 'Front Side', paths: () => import('./data/resorts/discovery/panels/front/trailPaths.json') },
    { id: 'back', name: 'Back Side', paths: () => import('./data/resorts/discovery/panels/back/trailPaths.json') },
    { id: 'silver-chief', name: 'Silver Chief', paths: () => import('./data/resorts/discovery/panels/silver-chief/trailPaths.json') },
  ], ['Discovery Basin', 'Disco', 'Rumsey Mountain', 'Limelight', 'Georgetown Lake', 'Philipsburg', 'Anaconda', 'Butte', 'MT']),
  panels('schweitzer', 'Schweitzer', 'Idaho', () => import('./data/resorts/schweitzer/trails'), [
    { id: 'schweitzer-bowl', name: 'Schweitzer Bowl', paths: () => import('./data/resorts/schweitzer/panels/schweitzer-bowl/trailPaths.json') },
    { id: 'outback-bowl', name: 'Outback Bowl', paths: () => import('./data/resorts/schweitzer/panels/outback-bowl/trailPaths.json') },
  ], ['Schweitzer Mountain', 'Sandpoint']),
  oneMap('alta', 'Alta', 'Utah', () => import('./data/resorts/alta/trails'), () => import('./data/resorts/alta/trailPaths.json'), ['Alta Ski Area', 'Little Cottonwood Canyon']),
  oneMap('kirkwood', 'Kirkwood', 'California', () => import('./data/resorts/kirkwood/trails'), () => import('./data/resorts/kirkwood/trailPaths.json'), ['Kirkwood Mountain Resort', 'Lake Tahoe', 'Carson Pass', 'Timber Creek', 'The Cirque']),
  panels('bear-valley', 'Bear Valley', 'California', () => import('./data/resorts/bear-valley/trails'), [
    { id: 'mountain', name: 'Mountain', paths: () => import('./data/resorts/bear-valley/panels/mountain/trailPaths.json') },
    { id: 'village', name: 'Village Side', paths: () => import('./data/resorts/bear-valley/panels/village/trailPaths.json') },
  ], ['Bear Valley Mountain Resort', 'Mount Reba', 'Mt. Reba', 'Koala', 'Mokelumne', 'Grizzly Bowl', 'Arnold', 'Lake Alpine', 'CA']),
  oneMap('dodge-ridge', 'Dodge Ridge', 'California', () => import('./data/resorts/dodge-ridge/trails'), () => import('./data/resorts/dodge-ridge/trailPaths.json'),
    ['Dodge Ridge Mountain Resort', 'Dodge Ridge Ski Resort', 'Boulder Creek', 'Stanislaus National Forest', 'Pinecrest', 'Sonora', 'Strawberry', 'CA']),
  oneMap('sugar-bowl', 'Sugar Bowl', 'California', () => import('./data/resorts/sugar-bowl/trails'), () => import('./data/resorts/sugar-bowl/trailPaths.json'), ['Sugar Bowl Resort', 'Mt. Judah', 'Mt. Lincoln', 'Mt. Disney', "Crow's Nest", 'Donner Summit', 'Norden', 'Lake Tahoe', 'Truckee']),
  panels('mt-rose', 'Mt. Rose Ski Tahoe', 'Nevada', () => import('./data/resorts/mt-rose/trails'), [
    { id: 'main', name: 'Main map', paths: () => import('./data/resorts/mt-rose/panels/main/trailPaths.json') },
    { id: 'slide-bowl', name: 'Slide Bowl', paths: () => import('./data/resorts/mt-rose/panels/slide-bowl/trailPaths.json') },
    { id: 'beginner', name: 'Beginner terrain', paths: () => import('./data/resorts/mt-rose/panels/beginner/trailPaths.json') },
  ], ['Mount Rose', 'Mt Rose', 'Slide Mountain', 'The Chutes', 'Winters Creek', 'Slide Bowl', 'Reno', 'Incline Village', 'Lake Tahoe', 'NV']),
  oneMap('donner-ski-ranch', 'Donner Ski Ranch', 'California', () => import('./data/resorts/donner-ski-ranch/trails'), () => import('./data/resorts/donner-ski-ranch/trailPaths.json'),
    ['DSR', 'Donner Summit', 'Donner Pass', 'Norden', 'Soda Springs', 'Truckee', 'Lake Tahoe', 'Tahoe', 'CA']),
  oneMap('homewood', 'Homewood', 'California', () => import('./data/resorts/homewood/trails'), () => import('./data/resorts/homewood/trailPaths.json'),
    ['Homewood Mountain Resort', 'Ski Homewood', 'Lake Tahoe', 'West Shore', 'Quail Face', 'Ellis Peak', 'Madden Village', 'Tahoma', 'Tahoe City']),
  oneMap('northstar', 'Northstar', 'California', () => import('./data/resorts/northstar/trails'), () => import('./data/resorts/northstar/trailPaths.json'), ['Northstar California', 'Lake Tahoe', 'Truckee']),
  oneMap('beaver-creek', 'Beaver Creek', 'Colorado', () => import('./data/resorts/beaver-creek/trails'), () => import('./data/resorts/beaver-creek/trailPaths.json'), ['Beaver Creek Resort', 'Bachelor Gulch', 'Arrowhead', 'Avon', 'Vail Valley']),
  panels('big-bear', 'Big Bear', 'California', () => import('./data/resorts/big-bear/trails'), [
    { id: 'snow-summit', name: 'Snow Summit', paths: () => import('./data/resorts/big-bear/panels/snow-summit/trailPaths.json') },
    { id: 'bear-mountain', name: 'Bear Mountain', paths: () => import('./data/resorts/big-bear/panels/bear-mountain/trailPaths.json') },
    { id: 'snow-valley', name: 'Snow Valley', paths: () => import('./data/resorts/big-bear/panels/snow-valley/trailPaths.json') },
  ], ['Big Bear Mountain Resort', 'Snow Summit', 'Bear Mountain', 'Snow Valley', 'Big Bear Lake']),
  panels('mountain-high', 'Mountain High', 'California', () => import('./data/resorts/mountain-high/trails'), [
    { id: 'east-west', name: 'East & West', paths: () => import('./data/resorts/mountain-high/panels/east-west/trailPaths.json') },
    { id: 'north', name: 'North', paths: () => import('./data/resorts/mountain-high/panels/north/trailPaths.json') },
  ], ['Mountain High Resort', 'Mt. High', 'Mtn High', 'Wrightwood', 'Angeles Crest', 'San Gabriel Mountains', 'Table Mountain', 'Ski Sunrise', 'Los Angeles', 'CA']),
  oneMap('jackson-hole', 'Jackson Hole', 'Wyoming', () => import('./data/resorts/jackson-hole/trails'), () => import('./data/resorts/jackson-hole/trailPaths.json'), ['Jackson Hole Mountain Resort', 'Teton Village', 'Jackson']),
  oneMap('snowbird', 'Snowbird', 'Utah', () => import('./data/resorts/snowbird/trails'), () => import('./data/resorts/snowbird/trailPaths.json'), ['Snowbird Ski Resort', 'Little Cottonwood Canyon', 'Mineral Basin', 'Salt Lake City']),
  panels('arapahoe-basin', 'Arapahoe Basin', 'Colorado', () => import('./data/resorts/arapahoe-basin/trails'), [
    { id: 'frontside', name: 'Frontside & The Beavers', paths: () => import('./data/resorts/arapahoe-basin/panels/frontside/trailPaths.json') },
    { id: 'zuma-bowl', name: 'Zuma Bowl', paths: () => import('./data/resorts/arapahoe-basin/panels/zuma-bowl/trailPaths.json') },
  ], ['A-Basin', 'Arapahoe Basin Ski Area', 'Montezuma Bowl', 'Pallavicini', 'Summit County']),
  oneMap('loveland', 'Loveland', 'Colorado', () => import('./data/resorts/loveland/trails'), () => import('./data/resorts/loveland/trailPaths.json'), ['Loveland Ski Area', 'Loveland Basin', 'Loveland Valley', 'Loveland Pass', 'Continental Divide', 'Clear Creek County']),
  panels('telluride', 'Telluride', 'Colorado', () => import('./data/resorts/telluride/trails'), [
    { id: 'main', name: 'Telluride', paths: () => import('./data/resorts/telluride/panels/main/trailPaths.json') },
    { id: 'revelation', name: 'Revelation Bowl', paths: () => import('./data/resorts/telluride/panels/revelation/trailPaths.json') },
    { id: 'black-iron-bowl', name: 'Palmyra & Black Iron', paths: () => import('./data/resorts/telluride/panels/black-iron-bowl/trailPaths.json') },
  ], ['Telluride Ski Resort', 'Mountain Village', 'Palmyra Peak', 'Black Iron Bowl', 'Gold Hill']),
  panels('crested-butte', 'Crested Butte', 'Colorado', () => import('./data/resorts/crested-butte/trails'), [
    { id: 'main', name: 'Crested Butte', paths: () => import('./data/resorts/crested-butte/panels/main/trailPaths.json') },
    { id: 'teocalli-bowls', name: 'Teocalli Bowls', paths: () => import('./data/resorts/crested-butte/panels/teocalli-bowls/trailPaths.json') },
  ], ['Crested Butte Mountain Resort', 'CBMR', 'Mt. Crested Butte', 'The Extremes', 'North Face']),
  panels('purgatory', 'Purgatory', 'Colorado', () => import('./data/resorts/purgatory/trails'), [
    { id: 'main', name: 'Purgatory', paths: () => import('./data/resorts/purgatory/panels/main/trailPaths.json') },
    { id: 'couloir', name: 'Colorado Couloir', paths: () => import('./data/resorts/purgatory/panels/couloir/trailPaths.json') },
  ], ['Purgatory Resort', 'Durango Mountain Resort', 'Durango', 'Colorado Couloir', 'Legends', 'San Juan Mountains', 'CO']),
  oneMap('sunlight', 'Sunlight', 'Colorado', () => import('./data/resorts/sunlight/trails'), () => import('./data/resorts/sunlight/trailPaths.json'), ['Sunlight Mountain Resort', 'Sunlight Mountain', 'Ski Sunlight', 'Compass Peak', 'East Ridge', 'Glenwood Springs', 'Roaring Fork Valley', 'CO']),
  oneMap('powderhorn', 'Powderhorn', 'Colorado', () => import('./data/resorts/powderhorn/trails'), () => import('./data/resorts/powderhorn/trailPaths.json'), ['Powderhorn Mountain Resort', 'Ski Powderhorn', 'Grand Mesa', 'Flat Top Flyer', 'West End', 'Mesa', 'Grand Junction', 'CO']),
  oneMap('eldora', 'Eldora', 'Colorado', () => import('./data/resorts/eldora/trails'), () => import('./data/resorts/eldora/trailPaths.json'),
    ['Eldora Mountain Resort', 'Lake Eldora', 'Nederland', 'Boulder', 'Little Hawk Mountain', 'Challenge Mountain', 'Indian Peaks', 'Corona Bowl', 'Front Range', 'CO']),
  panels('monarch', 'Monarch Mountain', 'Colorado', () => import('./data/resorts/monarch/trails'), [
    { id: 'front', name: 'Front Side', paths: () => import('./data/resorts/monarch/panels/front/trailPaths.json') },
    { id: 'noname', name: 'No Name Basin', paths: () => import('./data/resorts/monarch/panels/noname/trailPaths.json') },
    { id: 'mirkwood', name: 'Mirkwood Basin', paths: () => import('./data/resorts/monarch/panels/mirkwood/trailPaths.json') },
  ], ['Monarch', 'Monarch Ski Area', 'Ski Monarch', 'Monarch Pass', 'No Name Basin', 'Mirkwood Basin', 'Tomichi', 'Salida', 'Sawatch Range', 'CO']),
  panels('ski-cooper', 'Ski Cooper', 'Colorado', () => import('./data/resorts/ski-cooper/trails'), [
    { id: 'front', name: 'Front Side & Piney Basin', paths: () => import('./data/resorts/ski-cooper/panels/front/trailPaths.json') },
    { id: 'tennessee', name: 'Tennessee Creek Basin', paths: () => import('./data/resorts/ski-cooper/panels/tennessee/trailPaths.json') },
  ], ['Cooper', 'Cooper Hill', 'Tennessee Pass', 'Tennessee Creek Basin', 'Piney Basin', 'Chicago Ridge', '10th Mountain Division', 'Camp Hale', 'Leadville', 'CO']),
  oneMap('wolf-creek', 'Wolf Creek', 'Colorado', () => import('./data/resorts/wolf-creek/trails'), () => import('./data/resorts/wolf-creek/trailPaths.json'), ['Wolf Creek Ski Area', 'Wolf Creek Pass', 'Alberta Peak', 'Knife Ridge', 'Pagosa Springs', 'South Fork', 'San Juan Mountains', 'CO']),
  panels('taos', 'Taos Ski Valley', 'New Mexico', () => import('./data/resorts/taos/trails'), [
    { id: 'main', name: 'Whole mountain', paths: () => import('./data/resorts/taos/panels/main/trailPaths.json') },
    { id: 'ridges', name: 'Kachina Peak & Ridges', paths: () => import('./data/resorts/taos/panels/ridges/trailPaths.json') },
  ], ['Taos', 'TSV', 'Kachina Peak', 'Highline Ridge', 'West Basin', 'Sangre de Cristo', 'NM']),
  oneMap('ski-santa-fe', 'Ski Santa Fe', 'New Mexico', () => import('./data/resorts/ski-santa-fe/trails'), () => import('./data/resorts/ski-santa-fe/trailPaths.json'), ['Santa Fe Ski Basin', 'Santa Fe', 'Tesuque Peak', 'Millennium', 'Hyde Park', 'Sangre de Cristo', 'NM']),
  oneMap('angel-fire', 'Angel Fire', 'New Mexico', () => import('./data/resorts/angel-fire/trails'), () => import('./data/resorts/angel-fire/trailPaths.json'), ['Angel Fire Resort', 'Agua Fria Peak', 'Moreno Valley', 'Enchanted Circle', 'Sangre de Cristo', 'NM']),
  oneMap('ski-apache', 'Ski Apache', 'New Mexico', () => import('./data/resorts/ski-apache/trails'), () => import('./data/resorts/ski-apache/trailPaths.json'),
    ['Ruidoso', 'Alto', 'Sierra Blanca', 'Apache Bowl', 'Apache Arrow', 'Mescalero Apache', 'Sacramento Mountains', 'NM']),
  panels('red-river', 'Red River', 'New Mexico', () => import('./data/resorts/red-river/trails'), [
    { id: 'front-side', name: 'Front Side', paths: () => import('./data/resorts/red-river/panels/front-side/trailPaths.json') },
    { id: 'backside', name: 'Backside', paths: () => import('./data/resorts/red-river/panels/backside/trailPaths.json') },
    { id: 'base-camp', name: 'Base Camp', paths: () => import('./data/resorts/red-river/panels/base-camp/trailPaths.json') },
  ], ['Red River Ski & Summer Area', 'Red River Ski Area', 'Ski Tip', 'Enchanted Circle', 'Sangre de Cristo', 'NM']),
  oneMap('sunrise-park', 'Sunrise Park', 'Arizona', () => import('./data/resorts/sunrise-park/trails'), () => import('./data/resorts/sunrise-park/trailPaths.json'),
    ['Sunrise Park Resort', 'Sunrise Ski Park', 'Sunrise Peak', 'Apache Peak', 'Cyclone Circle', 'White Mountains', 'Greer', 'Pinetop', 'AZ']),
  oneMap('mount-snow', 'Mount Snow', 'Vermont', () => import('./data/resorts/mount-snow/trails'), () => import('./data/resorts/mount-snow/trailPaths.json'),
    ['Mt. Snow', 'Carinthia', 'Sunbrook', 'North Face', 'West Dover']),
  oneMap('stratton', 'Stratton', 'Vermont', () => import('./data/resorts/stratton/trails'), () => import('./data/resorts/stratton/trailPaths.json'),
    ['Stratton Mountain', 'Stratton Mountain Resort', 'Sun Bowl', 'Bondville']),
  panels('crystal-mountain', 'Crystal Mountain', 'Washington', () => import('./data/resorts/crystal-mountain/trails'), [
    { id: 'main', name: 'Crystal Mountain', paths: () => import('./data/resorts/crystal-mountain/panels/main/trailPaths.json') },
    { id: 'northway', name: 'Northway', paths: () => import('./data/resorts/crystal-mountain/panels/northway/trailPaths.json') },
  ], ['Crystal Mountain Resort', 'Mt. Rainier Gondola', 'Northway', 'Southback', 'Enumclaw']),
  oneMap('brighton', 'Brighton', 'Utah', () => import('./data/resorts/brighton/trails'), () => import('./data/resorts/brighton/trailPaths.json'),
    ['Brighton Resort', 'Big Cottonwood Canyon', 'Milly', 'Great Western', 'Salt Lake City']),
  oneMap('solitude', 'Solitude', 'Utah', () => import('./data/resorts/solitude/trails'), () => import('./data/resorts/solitude/trailPaths.json'),
    ['Solitude Mountain Resort', 'Big Cottonwood Canyon', 'Honeycomb Canyon', 'Eagle Ridge', 'Salt Lake City']),
  panels('powder-mountain', 'Powder Mountain', 'Utah', () => import('./data/resorts/powder-mountain/trails'), [
    { id: 'upper', name: 'Upper Map', paths: () => import('./data/resorts/powder-mountain/panels/upper/trailPaths.json') },
    { id: 'lower', name: 'Lower Map', paths: () => import('./data/resorts/powder-mountain/panels/lower/trailPaths.json') },
  ], ['Powder Mountain Resort', 'PowMow', 'Powder Haven', 'Lightning Ridge', 'James Peak', 'Hidden Lake', 'Eden', 'Ogden Valley']),
  oneMap('snowshoe', 'Snowshoe', 'West Virginia', () => import('./data/resorts/snowshoe/trails'), () => import('./data/resorts/snowshoe/trailPaths.json'),
    ['Snowshoe Mountain', 'Silver Creek', 'Western Territory', 'Cupp Run', 'Pocahontas County']),
  panels('mount-bohemia', 'Mount Bohemia', 'Michigan', () => import('./data/resorts/mount-bohemia/trails'), [
    { id: 'front', name: 'Front Side', paths: () => import('./data/resorts/mount-bohemia/panels/front/trailPaths.json') },
    { id: 'back', name: 'Back Side', paths: () => import('./data/resorts/mount-bohemia/panels/back/trailPaths.json') },
    { id: 'little-boho', name: 'Little Boho', paths: () => import('./data/resorts/mount-bohemia/panels/little-boho/trailPaths.json') },
    { id: 'voodoo', name: 'Voodoo Mountain', paths: () => import('./data/resorts/mount-bohemia/panels/voodoo/trailPaths.json') },
  ], ['Mt. Bohemia', 'Boho', 'Haunted Valley', 'Middle Earth', 'Bear Den', 'Pirates Cove', 'Voodoo Mountain', 'Lac La Belle', 'Keweenaw', 'Upper Peninsula', 'Midwest', 'MI']),
  oneMap('boyne-mountain', 'Boyne Mountain', 'Michigan', () => import('./data/resorts/boyne-mountain/trails'), () => import('./data/resorts/boyne-mountain/trailPaths.json'),
    ['Boyne Mountain Resort', 'Boyne', 'Boyne Falls', 'Disciples Ridge', 'Disciples 8', 'SkyBridge Michigan', 'Lower Peninsula', 'Midwest', 'MI']),
  oneMap('the-highlands', 'The Highlands', 'Michigan', () => import('./data/resorts/the-highlands/trails'), () => import('./data/resorts/the-highlands/trailPaths.json'),
    ['Boyne Highlands', 'The Highlands at Harbor Springs', 'Harbor Springs', 'Petoskey', 'North Peak', 'Camelot 6', 'Lower Peninsula', 'Midwest', 'MI']),
  panels('nubs-nob', "Nub's Nob", 'Michigan', () => import('./data/resorts/nubs-nob/trails'), [
    { id: 'front', name: 'Front Side', paths: () => import('./data/resorts/nubs-nob/panels/front/trailPaths.json') },
    { id: 'south', name: 'South Side', paths: () => import('./data/resorts/nubs-nob/panels/south/trailPaths.json') },
  ], ['Nubs Nob', 'Nubs Nob Ski Area', 'Pintail Peak', "Nub's Nob South", 'Harbor Springs', 'Petoskey', 'Lower Peninsula', 'Midwest', 'MI']),
  panels('snowriver', 'Snowriver', 'Michigan', () => import('./data/resorts/snowriver/trails'), [
    { id: 'jackson-creek', name: 'Jackson Creek Summit', paths: () => import('./data/resorts/snowriver/panels/jackson-creek/trailPaths.json') },
    { id: 'black-river', name: 'Black River Basin', paths: () => import('./data/resorts/snowriver/panels/black-river/trailPaths.json') },
  ], ['Snowriver Mountain Resort', 'Snow River', 'Indianhead Mountain', 'Blackjack Mountain', 'Big Snow Resort', 'Wakefield', 'Bessemer', 'Ironwood', 'Upper Peninsula', 'Midwest', 'MI']),
  oneMap('granite-peak', 'Granite Peak', 'Wisconsin', () => import('./data/resorts/granite-peak/trails'), () => import('./data/resorts/granite-peak/trailPaths.json'), ['Granite Peak Ski Area', 'Rib Mountain', 'Wausau', 'WI']),
  panels('lutsen', 'Lutsen Mountains', 'Minnesota', () => import('./data/resorts/lutsen/trails'), [
    { id: 'eagle', name: 'Ullr & Eagle', paths: () => import('./data/resorts/lutsen/panels/eagle/trailPaths.json') },
    { id: 'moose', name: 'Moose & Mystery', paths: () => import('./data/resorts/lutsen/panels/moose/trailPaths.json') },
  ], ['Lutsen', 'Eagle Mountain', 'Moose Mountain', 'Ullr Mountain', 'Mystery Mountain', 'Lake Superior', 'North Shore', 'Midwest', 'MN']),
  panels('welch-village', 'Welch Village', 'Minnesota', () => import('./data/resorts/welch-village/trails'), [
    { id: 'front', name: 'Front Side', paths: () => import('./data/resorts/welch-village/panels/front/trailPaths.json') },
    { id: 'back', name: 'Back Bowl', paths: () => import('./data/resorts/welch-village/panels/back/trailPaths.json') },
  ], ['Welch', 'Welch Village Ski Area', 'East Slopes', 'West Slopes', 'Back Bowl', 'Red Wing', 'Cannon Falls', 'Twin Cities', 'Midwest', 'MN']),
  oneMap('mt-hood-meadows', 'Mt. Hood Meadows', 'Oregon', () => import('./data/resorts/mt-hood-meadows/trails'), () => import('./data/resorts/mt-hood-meadows/trailPaths.json'),
    ['Mount Hood Meadows', 'Mt. Hood', 'Heather Canyon', 'Hood River Meadows', 'Portland']),
  oneMap('skibowl', 'Mt. Hood Skibowl', 'Oregon', () => import('./data/resorts/skibowl/trails'), () => import('./data/resorts/skibowl/trailPaths.json'),
    ['Mount Hood Skibowl', 'Skibowl', 'Ski Bowl', 'Mt. Hood', 'Multorpor', 'Government Camp', 'Tom Dick Peak', 'Outback', 'Portland', 'OR']),
  panels('stevens-pass', 'Stevens Pass', 'Washington', () => import('./data/resorts/stevens-pass/trails'), [
    { id: 'front-side', name: 'Front Side', paths: () => import('./data/resorts/stevens-pass/panels/front-side/trailPaths.json') },
    { id: 'mill-valley', name: 'Mill Valley', paths: () => import('./data/resorts/stevens-pass/panels/mill-valley/trailPaths.json') },
  ], ['Stevens Pass Resort', 'Mill Valley', 'Seventh Heaven', 'Skykomish', 'Leavenworth']),
  panels('snoqualmie', 'The Summit at Snoqualmie', 'Washington', () => import('./data/resorts/snoqualmie/trails'), [
    { id: 'west', name: 'Summit West', paths: () => import('./data/resorts/snoqualmie/panels/west/trailPaths.json') },
    { id: 'central', name: 'Summit Central', paths: () => import('./data/resorts/snoqualmie/panels/central/trailPaths.json') },
    { id: 'east', name: 'Summit East', paths: () => import('./data/resorts/snoqualmie/panels/east/trailPaths.json') },
    { id: 'hidden-valley', name: 'Hidden Valley', paths: () => import('./data/resorts/snoqualmie/panels/hidden-valley/trailPaths.json') },
    { id: 'alpental', name: 'Alpental Frontside', paths: () => import('./data/resorts/snoqualmie/panels/alpental/trailPaths.json') },
    { id: 'edelweiss', name: 'Edelweiss Bowl', paths: () => import('./data/resorts/snoqualmie/panels/edelweiss/trailPaths.json') },
  ], ['Summit at Snoqualmie', 'Snoqualmie Pass', 'Snoqualmie Summit', 'Alpental', 'Hyak', 'Ski Acres', 'Silver Fir', 'Back Bowls', 'North Bend', 'WA']),
  oneMap('49-degrees-north', '49 Degrees North', 'Washington', () => import('./data/resorts/49-degrees-north/trails'), () => import('./data/resorts/49-degrees-north/trailPaths.json'), ['49° North', '49 North', '49N', 'Forty-Nine Degrees North', 'Chewelah Peak', 'Chewelah', 'Angel Peak', 'Spokane', 'WA']),
  panels('mt-spokane', 'Mt. Spokane', 'Washington', () => import('./data/resorts/mt-spokane/trails'), [
    { id: 'front', name: 'Frontside', paths: () => import('./data/resorts/mt-spokane/panels/front/trailPaths.json') },
    { id: 'back', name: 'Backside', paths: () => import('./data/resorts/mt-spokane/panels/back/trailPaths.json') },
  ], ['Mount Spokane', 'Mt. Spokane Ski & Snowboard Park', 'Mount Spokane State Park', 'Northwood', 'Vista Cruiser', 'Spokane', 'Mead', 'Inland Northwest', 'WA']),
  oneMap('loon', 'Loon Mountain', 'New Hampshire', () => import('./data/resorts/loon/trails'), () => import('./data/resorts/loon/trailPaths.json'),
    ['Loon', 'Loon Mountain Resort', 'South Peak', 'North Peak', 'Lincoln', 'White Mountains']),
  panels('bretton-woods', 'Bretton Woods', 'New Hampshire', () => import('./data/resorts/bretton-woods/trails'), [
    { id: 'main', name: 'Bretton Woods', paths: () => import('./data/resorts/bretton-woods/panels/main/trailPaths.json') },
    { id: 'rosebrook-glades', name: 'Rosebrook Glades', paths: () => import('./data/resorts/bretton-woods/panels/rosebrook-glades/trailPaths.json') },
  ], ['Omni Mount Washington Resort', 'Mount Washington Resort', 'Mount Rosebrook', 'West Mountain', 'Mount Stickney', 'Carroll', 'Twin Mountain', 'White Mountains']),
  oneMap('cannon', 'Cannon Mountain', 'New Hampshire', () => import('./data/resorts/cannon/trails'), () => import('./data/resorts/cannon/trailPaths.json'),
    ['Cannon', 'Mittersill', 'Tuckerbrook', 'Front Five', 'Franconia Notch', 'Franconia', 'White Mountains', 'NH']),
  oneMap('alyeska', 'Alyeska', 'Alaska', () => import('./data/resorts/alyeska/trails'), () => import('./data/resorts/alyeska/trailPaths.json'),
    ['Alyeska Resort', 'Mount Alyeska', 'Girdwood', 'Anchorage', 'Chugach', 'AK']),
  panels('sun-valley', 'Sun Valley', 'Idaho', () => import('./data/resorts/sun-valley/trails'), [
    { id: 'bald-mountain', name: 'Bald Mountain', paths: () => import('./data/resorts/sun-valley/panels/bald-mountain/trailPaths.json') },
    { id: 'dollar-mountain', name: 'Dollar Mountain', paths: () => import('./data/resorts/sun-valley/panels/dollar-mountain/trailPaths.json') },
  ], ['Sun Valley Resort', 'Bald Mountain', 'Baldy', 'Dollar Mountain', 'Ketchum']),
  oneMap('silver-mountain', 'Silver Mountain', 'Idaho', () => import('./data/resorts/silver-mountain/trails'), () => import('./data/resorts/silver-mountain/trailPaths.json'), ['Silver Mountain Resort', 'Silver Mountain Ski Resort', 'Kellogg Peak', 'Wardner Peak', 'Kellogg', 'Silver Valley', "Coeur d'Alene", 'ID']),
  panels('lookout-pass', 'Lookout Pass', 'Idaho', () => import('./data/resorts/lookout-pass/trails'), [
    { id: 'front', name: 'Front Side', paths: () => import('./data/resorts/lookout-pass/panels/front/trailPaths.json') },
    { id: 'north', name: 'Northstar Side', paths: () => import('./data/resorts/lookout-pass/panels/north/trailPaths.json') },
  ], ['Lookout Pass Ski Area', 'Lookout Pass Ski & Recreation Area', 'Lookout', 'Eagle Peak', 'Runt Mountain', 'Mullan', 'Wallace', 'Silver Valley', 'Montana', 'ID', 'MT']),
  oneMap('bogus-basin', 'Bogus Basin', 'Idaho', () => import('./data/resorts/bogus-basin/trails'), () => import('./data/resorts/bogus-basin/trailPaths.json'), ['Bogus Basin Mountain Recreation Area', 'Bogus', 'Shafer Butte', 'Deer Point', 'Boise', 'Treasure Valley', 'ID']),
  oneMap('pebble-creek', 'Pebble Creek', 'Idaho', () => import('./data/resorts/pebble-creek/trails'), () => import('./data/resorts/pebble-creek/trailPaths.json'),
    ['Pebble Creek Ski Area', 'Inkom', 'Pocatello', 'Skyline Peak', 'Bonneville Peak', 'Mount Bonneville', 'Portneuf Range', 'Green Canyon', 'ID']),
  oneMap('grand-targhee', 'Grand Targhee', 'Wyoming', () => import('./data/resorts/grand-targhee/trails'), () => import('./data/resorts/grand-targhee/trailPaths.json'),
    ['Grand Targhee Resort', 'Targhee', "Fred's Mountain", 'Peaked Mountain', 'Tetons', 'Alta', 'Driggs', 'Idaho']),
  panels('sun-peaks', 'Sun Peaks', 'British Columbia', () => import('./data/resorts/sun-peaks/trails'), [
    { id: 'main', name: 'Full map', paths: () => import('./data/resorts/sun-peaks/panels/main/trailPaths.json') },
    { id: 'west-bowl', name: 'West Bowl', paths: () => import('./data/resorts/sun-peaks/panels/west-bowl/trailPaths.json') },
  ], ['Sun Peaks Resort', 'Tod Mountain', 'Mount Tod', 'Mt. Morrisey', 'Sundance Mountain', 'Orient Ridge', 'Kamloops', 'Canada', 'BC']),
  panels('revelstoke', 'Revelstoke', 'British Columbia', () => import('./data/resorts/revelstoke/trails'), [
    { id: 'main', name: 'Full map', paths: () => import('./data/resorts/revelstoke/panels/main/trailPaths.json') },
    { id: 'north-bowl', name: 'North Bowl', paths: () => import('./data/resorts/revelstoke/panels/north-bowl/trailPaths.json') },
  ], ['Revelstoke Mountain Resort', 'RMR', 'Mount Mackenzie', 'Mt. Mackenzie', 'North Bowl', 'Greely Bowl', 'Selkirks', 'Canada', 'BC']),
  oneMap('big-white', 'Big White', 'British Columbia', () => import('./data/resorts/big-white/trails'),
    () => import('./data/resorts/big-white/trailPaths.json'), ['Big White Ski Resort', 'BWSR', 'Kelowna', 'Okanagan', 'Gem Lake', 'Happy Valley', 'Canada', 'BC']),
  panels('silverstar', 'SilverStar', 'British Columbia', () => import('./data/resorts/silverstar/trails'), [
    { id: 'front-side', name: 'Front Side', paths: () => import('./data/resorts/silverstar/panels/front-side/trailPaths.json') },
    { id: 'back-side', name: 'Back Side', paths: () => import('./data/resorts/silverstar/panels/back-side/trailPaths.json') },
    { id: 'alder-point', name: 'Alder Point', paths: () => import('./data/resorts/silverstar/panels/alder-point/trailPaths.json') },
  ], ['SilverStar Mountain Resort', 'Silver Star', 'Vernon', 'Okanagan', 'Vance Creek', 'Putnam Creek', 'Silver Woods', 'Attridge', 'Comet', 'Canada', 'BC']),
  panels('red-mountain', 'Red Mountain', 'British Columbia', () => import('./data/resorts/red-mountain/trails'), [
    { id: 'front', name: 'Front Side', paths: () => import('./data/resorts/red-mountain/panels/front/trailPaths.json') },
    { id: 'south', name: 'Granite South & Paradise', paths: () => import('./data/resorts/red-mountain/panels/south/trailPaths.json') },
    { id: 'north', name: 'Granite North', paths: () => import('./data/resorts/red-mountain/panels/north/trailPaths.json') },
  ], ['RED Mountain Resort', 'RED Resort', 'Rossland', 'Granite Mountain', 'Grey Mountain', 'Mount Kirkup', 'Topping Creek', 'Paradise', 'Monashees', 'Kootenays', 'Canada', 'BC']),
  panels('whitewater', 'Whitewater', 'British Columbia', () => import('./data/resorts/whitewater/trails'), [
    { id: 'raven', name: 'Raven', paths: () => import('./data/resorts/whitewater/panels/raven/trailPaths.json') },
    { id: 'summit', name: 'Summit', paths: () => import('./data/resorts/whitewater/panels/summit/trailPaths.json') },
    { id: 'glory', name: 'Glory', paths: () => import('./data/resorts/whitewater/panels/glory/trailPaths.json') },
    { id: 'short-side', name: 'Short Side', paths: () => import('./data/resorts/whitewater/panels/short-side/trailPaths.json') },
  ], ['Whitewater Mountain Resort', 'Whitewater Ski Resort', 'Ski Whitewater', 'Ymir', 'Silver King', 'Glory Ridge', 'Nelson', 'Selkirks', 'Kootenays', 'Canada', 'BC']),
  panels('panorama', 'Panorama', 'British Columbia', () => import('./data/resorts/panorama/trails'), [
    { id: 'main', name: 'Full map', paths: () => import('./data/resorts/panorama/panels/main/trailPaths.json') },
    { id: 'taynton-bowl', name: 'Taynton Bowl', paths: () => import('./data/resorts/panorama/panels/taynton-bowl/trailPaths.json') },
  ], ['Panorama Mountain Resort', 'Panorama Mountain Village', 'Invermere', 'Taynton Bowl', 'Goldie Plateau', 'Purcells', 'Columbia Valley', 'Canada', 'BC']),
  panels('kicking-horse', 'Kicking Horse', 'British Columbia', () => import('./data/resorts/kicking-horse/trails'), [
    { id: 'main', name: 'Full map', paths: () => import('./data/resorts/kicking-horse/panels/main/trailPaths.json') },
    { id: 'ridges', name: 'Ridges & Chutes', paths: () => import('./data/resorts/kicking-horse/panels/ridges/trailPaths.json') },
  ], ['Kicking Horse Mountain Resort', 'KHMR', 'Golden', 'CPR Ridge', 'Super Bowl', 'Feuz Bowl', 'Purcells', 'Canada', 'BC']),
  panels('fernie', 'Fernie', 'British Columbia', () => import('./data/resorts/fernie/trails'), [
    { id: 'main', name: 'Full map', paths: () => import('./data/resorts/fernie/panels/main/trailPaths.json') },
    { id: 'cedar-bowl', name: 'Cedar Bowl', paths: () => import('./data/resorts/fernie/panels/cedar-bowl/trailPaths.json') },
    { id: 'polar-peak', name: 'Polar Peak', paths: () => import('./data/resorts/fernie/panels/polar-peak/trailPaths.json') },
  ], ['Fernie Alpine Resort', 'FAR', 'Lizard Range', 'Lizard Bowl', 'Currie Bowl', 'Timber Bowl', 'Siberia Bowl', 'Griz', 'Kootenays', 'Canada', 'BC']),
  oneMap('kimberley', 'Kimberley', 'British Columbia', () => import('./data/resorts/kimberley/trails'), () => import('./data/resorts/kimberley/trailPaths.json'), ['Kimberley Alpine Resort', 'Ski Kimberley', 'Northstar Mountain', 'North Star', 'Tamarack Ridge', 'Vimy Ridge', 'Black Forest', 'Cranbrook', 'Kootenay Rockies', 'Canada', 'BC']),
  oneMap('apex', 'Apex Mountain', 'British Columbia', () => import('./data/resorts/apex/trails'), () => import('./data/resorts/apex/trailPaths.json'), ['Apex Mountain Resort', 'Apex Alpine', 'Beaconsfield Mountain', 'Wildside', 'Penticton', 'Okanagan', 'Canada', 'BC']),
  panels('cypress', 'Cypress Mountain', 'British Columbia', () => import('./data/resorts/cypress/trails'), [
    { id: 'black', name: 'Black Mountain', paths: () => import('./data/resorts/cypress/panels/black/trailPaths.json') },
    { id: 'strachan', name: 'Mount Strachan', paths: () => import('./data/resorts/cypress/panels/strachan/trailPaths.json') },
  ], ['Cypress Mountain Resort', 'Cypress Bowl', 'Cypress Provincial Park', 'Black Mountain', 'Mount Strachan', 'Raven Ridge', 'West Vancouver', 'Vancouver', 'North Shore', 'Canada', 'BC']),
  panels('banff-sunshine', 'Banff Sunshine', 'Alberta', () => import('./data/resorts/banff-sunshine/trails'), [
    { id: 'goats-eye', name: "Goat's Eye", paths: () => import('./data/resorts/banff-sunshine/panels/goats-eye/trailPaths.json') },
    { id: 'lookout', name: 'Lookout', paths: () => import('./data/resorts/banff-sunshine/panels/lookout/trailPaths.json') },
    { id: 'standish', name: 'Mount Standish', paths: () => import('./data/resorts/banff-sunshine/panels/standish/trailPaths.json') },
  ], ['Sunshine Village', 'Banff Sunshine Village', 'Lookout Mountain', "Goat's Eye Mountain", 'Delirium Dive', 'Great Divide', 'Banff', 'SkiBig3', 'Canada', 'AB']),
  panels('lake-louise', 'Lake Louise', 'Alberta', () => import('./data/resorts/lake-louise/trails'), [
    { id: 'front-side', name: 'Front Side & Larch', paths: () => import('./data/resorts/lake-louise/panels/front-side/trailPaths.json') },
    { id: 'back-side', name: 'Back Side', paths: () => import('./data/resorts/lake-louise/panels/back-side/trailPaths.json') },
  ], ['The Lake Louise Ski Resort', 'Lake Louise Ski Area', 'Whitehorn Mountain', 'West Bowl', 'Back Bowls', 'Larch', 'Ptarmigan', 'Paradise', "Richardson's Ridge", 'Banff', 'SkiBig3', 'Canada', 'AB']),
  panels('castle-mountain', 'Castle Mountain', 'Alberta', () => import('./data/resorts/castle-mountain/trails'), [
    { id: 'front', name: 'Front Side', paths: () => import('./data/resorts/castle-mountain/panels/front/trailPaths.json') },
    { id: 'chutes', name: 'The Chutes', paths: () => import('./data/resorts/castle-mountain/panels/chutes/trailPaths.json') },
    { id: 'huckleberry', name: 'Huckleberry', paths: () => import('./data/resorts/castle-mountain/panels/huckleberry/trailPaths.json') },
    { id: 'haig', name: 'Mount Haig', paths: () => import('./data/resorts/castle-mountain/panels/haig/trailPaths.json') },
  ], ['Castle Mountain Resort', 'Ski Castle', 'CMR', 'Westcastle', 'Gravenstafel', 'Gravenstafel Peak', 'Haig Ridge', 'North Peak', 'Pincher Creek', 'Canada', 'AB']),
  oneMap('marmot-basin', 'Marmot Basin', 'Alberta', () => import('./data/resorts/marmot-basin/trails'), () => import('./data/resorts/marmot-basin/trailPaths.json'), ['Ski Marmot', 'Marmot', 'Marmot Peak', 'Eagle Ridge', 'Tres Hombres', 'Jasper', 'Jasper National Park', 'Canadian Rockies', 'Canada', 'AB']),
  oneMap('nakiska', 'Nakiska', 'Alberta', () => import('./data/resorts/nakiska/trails'), () => import('./data/resorts/nakiska/trailPaths.json'), ['Nakiska Ski Area', 'Mount Allan', 'Monster Glades', 'Kananaskis', 'Canmore', 'Calgary', '1988 Olympics', 'Canada', 'AB']),
  panels('mont-tremblant', 'Mont-Tremblant', 'Quebec', () => import('./data/resorts/mont-tremblant/trails'), [
    { id: 'south', name: 'South Side & Soleil', paths: () => import('./data/resorts/mont-tremblant/panels/south/trailPaths.json') },
    { id: 'north', name: 'North Side & Edge', paths: () => import('./data/resorts/mont-tremblant/panels/north/trailPaths.json') },
  ], ['Tremblant', 'Mont Tremblant', 'Mount Tremblant', 'Versant Sud', 'Versant Nord', 'Versant Soleil', 'Le Edge', 'The Edge', 'Laurentians', 'Laurentides', 'Québec', 'Canada', 'QC']),
  panels('mont-sainte-anne', 'Mont-Sainte-Anne', 'Quebec', () => import('./data/resorts/mont-sainte-anne/trails'), [
    { id: 'south', name: 'South Side', paths: () => import('./data/resorts/mont-sainte-anne/panels/south/trailPaths.json') },
    { id: 'north', name: 'North & West Sides', paths: () => import('./data/resorts/mont-sainte-anne/panels/north/trailPaths.json') },
    { id: 'summit', name: 'Summit', paths: () => import('./data/resorts/mont-sainte-anne/panels/summit/trailPaths.json') },
  ], ['Mont Sainte Anne', 'Mont Ste-Anne', 'Mont Ste Anne', 'Mount Sainte Anne', 'MSA', 'Versant Sud', 'Versant Nord', 'Versant Ouest', 'Beaupré', 'Côte-de-Beaupré', 'Quebec City', 'Ville de Québec', 'Québec', 'Canada', 'QC']),
  panels('bromont', 'Bromont', 'Quebec', () => import('./data/resorts/bromont/trails'), [
    { id: 'main', name: 'Main map', paths: () => import('./data/resorts/bromont/panels/main/trailPaths.json') },
    { id: 'west', name: 'Côte Ouest & Midi', paths: () => import('./data/resorts/bromont/panels/west/trailPaths.json') },
    { id: 'summit', name: 'Summit', paths: () => import('./data/resorts/bromont/panels/summit/trailPaths.json') },
  ], ['Ski Bromont', "Bromont, montagne d'expériences", 'Mont Brome', 'Mont Soleil', 'Versant du Village', 'Versant du Lac', 'Eastern Townships', "Cantons-de-l'Est", 'Québec', 'Canada', 'QC']),
  oneMap('mont-orford', 'Mont Orford', 'Quebec', () => import('./data/resorts/mont-orford/trails'), () => import('./data/resorts/mont-orford/trailPaths.json'),
    ['Ski Mont Orford', 'Orford', 'Mount Orford', 'Mont Giroux', 'Giroux Nord', 'Giroux Est', 'Mont Alfred-Desrochers', 'Magog', 'Sherbrooke', 'Eastern Townships', "Cantons-de-l'Est", 'Québec', 'Canada', 'QC']),
  oneMap('gore', 'Gore Mountain', 'New York', () => import('./data/resorts/gore/trails'), () => import('./data/resorts/gore/trailPaths.json'),
    ['Gore', 'North Creek Ski Bowl', 'Little Gore Mountain', 'Burnt Ridge Mountain', 'Bear Mountain', 'Topridge', 'North Creek', 'Adirondacks', 'ORDA', 'NY']),
  oneMap('holiday-valley', 'Holiday Valley', 'New York', () => import('./data/resorts/holiday-valley/trails'), () => import('./data/resorts/holiday-valley/trailPaths.json'),
    ['Holiday Valley Resort', 'Ellicottville', 'SnowPine', 'Tannenbaum', 'Spruce Lake', 'Yodeler', 'Cattaraugus County', 'Western New York', 'Buffalo', 'NY']),
  oneMap('greek-peak', 'Greek Peak', 'New York', () => import('./data/resorts/greek-peak/trails'), () => import('./data/resorts/greek-peak/trailPaths.json'),
    ['Greek Peak Mountain Resort', 'Cortland', 'Virgil', 'Ithaca', 'Hope Lake', 'Visions Express', 'Finger Lakes', 'Central New York', 'NY']),
  oneMap('windham', 'Windham Mountain', 'New York', () => import('./data/resorts/windham/trails'), () => import('./data/resorts/windham/trailPaths.json'),
    ['Windham Mountain Club', 'Ski Windham', 'Catskills', 'Greene County', 'East Peak', 'Westside Six', 'Hudson Valley', 'NY']),
  oneMap('belleayre', 'Belleayre', 'New York', () => import('./data/resorts/belleayre/trails'), () => import('./data/resorts/belleayre/trailPaths.json'),
    ['Belleayre Mountain', 'Belleayre Ski Center', 'Highmount', 'Pine Hill', 'Catskills', 'Catskill Thunder Gondola', 'Ulster County', 'Hudson Valley', 'ORDA', 'NY']),
];

export const DEFAULT_RESORT = RESORTS[0];

export function resortEntry(id: string | null | undefined): ResortEntry {
  return RESORTS.find((r) => r.id === id) ?? DEFAULT_RESORT;
}

const loaded = new Map<string, Promise<Resort>>();

/** A resort's data, loaded once (React's use() needs the same promise on
 * every render). */
export function loadResort(id: string): Promise<Resort> {
  let p = loaded.get(id);
  if (!p) {
    p = resortEntry(id).load();
    loaded.set(id, p);
  }
  return p;
}
