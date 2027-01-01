import { Component, Suspense, use, useDeferredValue, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { Analytics } from '@vercel/analytics/react';
import { DEFAULT_RESORT, RESORTS, loadResort, resortEntry, type Resort } from './resorts';
import { addressOf, lastResort, latestTripResort, startAt } from './home';
import { isLive } from './trips/log';
import { getTripsState } from './trips/store';
import { useTrips } from './hooks/useTrips';
import { useTrailFilter } from './hooks/useTrailFilter';
import { useConditions } from './hooks/useConditions';
import { FilterBar } from './components/FilterBar/FilterBar';
import { StatsPanel } from './components/StatsPanel/StatsPanel';
import { TrailList } from './components/TrailList/TrailList';
import { ImageMap, type ImageMapHandle } from './components/ImageMap/ImageMap';
import { TripBar } from './components/TripBar/TripBar';
import { TripSummary } from './components/TripSummary/TripSummary';
import { HomePage } from './components/HomePage/HomePage';
import { ResortPicker } from './components/ResortPicker/ResortPicker';
import { RecapView } from './components/RecapView/RecapView';
import { Credit } from './components/Credit/Credit';
import { decodeRecap } from './recap/link';
import { countRunMarked } from './adGoal';
import { ANALYTICS_ON, ARRIVED, track, trackFirst } from './analytics';
import { reportMark } from './marks';
import styles from './App.module.css';

const RESORT_KEY = 'myskiruns.resort';
// index.html's title: the site's, for the home page (search engines index it as the site, not as a resort)
const SITE_TITLE = document.title;
// the address names a resort (an ad, a search result, a shared link): its tab is titled by it
const RESORT_IN_URL = new URLSearchParams(location.search).has('resort');

/** What the browser's history entry shows, so that Back and a reload come to the same page. */
const atEntry = () => (history.state as { at?: 'home' | 'map' } | null)?.at;

/** Where this visit starts (src/home.ts): `start`, a resort or null for the home page, and `resort`, the one behind the
 * home page, for the browser's Forward. */
function opening(): { start: string | null; resort: string } {
  let saved: string | null = null;
  try {
    saved = localStorage.getItem(RESORT_KEY);
  } catch {
    // storage blocked: the address or the home page
  }
  const device = {
    saved,
    tripResort: latestTripResort(getTripsState().trips.filter(isLive)),
    has: (id: string) => RESORTS.some((r) => r.id === id),
  };
  const first = DEFAULT_RESORT.id;
  const start = startAt({ ...device, search: location.search, at: atEntry(), first });
  return { start, resort: start ?? lastResort(device) ?? first };
}

/** The last resort used on this device: where the next visit starts. */
function saveResort(id: string) {
  try {
    localStorage.setItem(RESORT_KEY, id);
  } catch {
    // private mode: the choice lasts this session
  }
}

function App() {
  const [{ start, resort }] = useState(opening);
  const [atHome, setAtHome] = useState(start === null);
  // (nothing of it is loaded while the home page shows)
  const [resortId, setResortId] = useState(resort);
  // someone's shared day (?recap=), shown read-only until the visitor moves on
  const [recapPayload, setRecapPayload] = useState(() => new URLSearchParams(location.search).get('recap'));
  // a trail to show once its resort is on screen: picked in the search across
  // resorts, or ?trail=<id> in the URL (n: picked again, show it again)
  const [focus, setFocus] = useState<Focus | null>(() => {
    const trailId = new URLSearchParams(location.search).get('trail');
    return trailId && start ? { resortId: start, trailId, n: 0 } : null;
  });
  const leaveRecap = () => {
    if (!recapPayload) return;
    setRecapPayload(null);
    const url = new URL(location.href);
    url.searchParams.delete('recap');
    history.replaceState(history.state, '', url);
  };
  // the tab is titled by the resort once the address named one or the visitor picked one
  const [titled, setTitled] = useState(RESORT_IN_URL);

  // the browser's Back and Forward, between the home page and a map
  useEffect(() => {
    const moved = () => setAtHome(atEntry() === 'home');
    window.addEventListener('popstate', moved);
    return () => window.removeEventListener('popstate', moved);
  }, []);
  useEffect(() => {
    if (!atHome) return;
    document.title = SITE_TITLE;
    if (atEntry() !== 'home') history.replaceState({ at: 'home' }, '');
  }, [atHome]);
  const goHome = () => {
    leaveRecap();
    history.pushState({ at: 'home' }, '', addressOf(location.pathname, location.search, true));
    setAtHome(true);
  };

  const chooseResort = (id: string, trailId?: string) => {
    leaveRecap();
    setTitled(true);
    const next = resortEntry(id).id;
    if (atHome) {
      history.pushState({ at: 'map' }, '', addressOf(location.pathname, location.search, false));
      setAtHome(false);
    }
    setResortId(next);
    // (a trail looked at before isn't opened again when its resort is picked from the home page)
    if (trailId) {
      track('Trail found', { resort: next });
      setFocus((f) => ({ resortId: next, trailId, n: (f?.n ?? 0) + 1 }));
    } else if (atHome) setFocus(null);
    saveResort(next);
  };
  return (
    <>
      {atHome ? (
        <HomePage onChoose={chooseResort} />
      ) : (
        <Mountain
          resortId={resortId}
          onChoose={chooseResort}
          onHome={goHome}
          recapPayload={recapPayload}
          focus={focus}
          titled={titled}
        />
      )}
      {ANALYTICS_ON && <Analytics />}
    </>
  );
}

/** The chosen resort's map, or the shared day on it. */
function Mountain({
  resortId,
  onChoose,
  onHome,
  recapPayload,
  focus,
  titled,
}: {
  resortId: string;
  onChoose: (id: string, trailId?: string) => void;
  onHome: () => void;
  recapPayload: string | null;
  focus: Focus | null;
  titled: boolean;
}) {
  // the resort on screen: while the next one's data loads, the current one stays
  const shownId = useDeferredValue(resortId);
  const picker = (
    <>
      <button type="button" className={styles.logo} onClick={onHome} aria-label="My Ski Runs home page" title="Home page">
        ⛷
      </button>
      <Picker value={resortId} onChange={onChoose} busy={resortId !== shownId} />
    </>
  );
  return (
    <Suspense fallback={<Splash picker={picker}>Loading {resortEntry(shownId).name}…</Splash>}>
      <LoadError key={shownId} resortId={shownId} picker={picker}>
        <LoadedResort
          id={shownId}
          picker={picker}
          recapPayload={recapPayload}
          onLeaveRecap={() => onChoose(shownId)}
          focus={focus?.resortId === shownId ? focus : null}
          titled={titled}
        />
      </LoadError>
    </Suspense>
  );
}

interface Focus {
  resortId: string;
  trailId: string;
  n: number;
}

function LoadedResort({
  id,
  picker,
  recapPayload,
  onLeaveRecap,
  focus,
  titled,
}: {
  id: string;
  picker: ReactNode;
  recapPayload: string | null;
  onLeaveRecap: () => void;
  focus: Focus | null;
  titled: boolean;
}) {
  const resort = use(loadResort(id));
  const recap = useMemo(
    () => (recapPayload ? decodeRecap(recapPayload, resort.trails.map((t) => t.id)) : null),
    [recapPayload, resort.trails],
  );
  if (recap) return <RecapView key={`recap-${resort.id}`} resort={resort} recap={recap} onExit={onLeaveRecap} />;
  // everything below is per resort: remounting resets map view, filters,
  // conditions and the trip in view
  return <ResortApp key={resort.id} resort={resort} picker={picker} focus={focus} titled={titled} />;
}

function Picker({
  value,
  onChange,
  busy,
}: {
  value: string;
  onChange: (id: string, trailId?: string) => void;
  busy: boolean;
}) {
  if (RESORTS.length < 2) return <h1 className={styles.title}>{resortEntry(value).name} Trail Tracker</h1>;
  return <ResortPicker resorts={RESORTS} value={value} onChange={onChange} busy={busy} />;
}

/** The header and a message, while a resort loads or when it can't. */
function Splash({ picker, children }: { picker: ReactNode; children: ReactNode }) {
  return (
    <div className={styles.app}>
      <header className={styles.header}>
        <div className={styles.headerLeft}>
          {picker}
        </div>
      </header>
      <div className={styles.splash}>{children}</div>
    </div>
  );
}

/** Reload the page on a resort: the browser remembers a failed script load for
 * as long as the page is open, so trying again in place would fail again. */
function reopen(resortId: string) {
  const url = new URL(location.href);
  url.searchParams.set('resort', resortId);
  url.searchParams.delete('panel');
  location.assign(url);
}

/** A resort's data that couldn't be loaded: offline, and the resort was never
 * opened on this device (its data is cached once it has been). */
class LoadError extends Component<
  { resortId: string; picker: ReactNode; children: ReactNode },
  { failed: boolean }
> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <Splash picker={this.props.picker}>
        <p>
          Couldn&apos;t load {resortEntry(this.props.resortId).name}: it needs a connection the first time it&apos;s
          opened.
        </p>
        <button className={styles.retry} onClick={() => reopen(this.props.resortId)}>
          Try again
        </button>
      </Splash>
    );
  }
}

function ResortApp({
  resort,
  picker,
  focus,
  titled,
}: {
  resort: Resort;
  picker: ReactNode;
  focus: Focus | null;
  titled: boolean;
}) {
  const { trails } = resort;
  const {
    trips,
    allTrips,
    activeTrip,
    skiedThisTrip: skiedTrails,
    skiedEver,
    createTrip: newTrip,
    selectTrip,
    updateTrip,
    deleteTrip,
    toggleRun,
    exportJson,
    importJson,
  } = useTrips(resort.id, resort.name);
  const {
    activeDifficulties,
    filterMode,
    searchQuery,
    filteredTrails,
    toggleDifficulty,
    setAllDifficulties,
    setFilterMode,
    setSearchQuery,
  } = useTrailFilter(trails, skiedTrails);

  const [hoveredTrail, setHoveredTrail] = useState<string | null>(null);
  const mapRef = useRef<ImageMapHandle>(null);
  const conditions = useConditions(resort.id);
  const [summaryOpen, setSummaryOpen] = useState(false);
  const toggle = (id: string) => {
    const marking = !skiedTrails.has(id);
    if (marking) {
      track('Run marked', { resort: resort.id, from: ARRIVED });
      countRunMarked();
    }
    reportMark(resort.id, id, marking);
    toggleRun(id);
  };
  const createTrip: typeof newTrip = (...args) => {
    track('Trip created', { resort: resort.id });
    return newTrip(...args);
  };
  const openSummary = () => {
    track('Summary opened', { resort: resort.id });
    setSummaryOpen(true);
  };

  useEffect(() => {
    track('Resort opened', { resort: resort.id, from: ARRIVED });
    saveResort(resort.id); // however it was opened: picked, or named by an ad or a link
  }, [resort.id]);

  // a trail found by the search across resorts: zoom to it and open its sheet
  const focusTrailId = focus?.trailId;
  const focusN = focus?.n;
  useEffect(() => {
    if (focusTrailId) mapRef.current?.focusTrail(focusTrailId);
  }, [focusTrailId, focusN]);

  const filteredTrailIds = useMemo(
    () => new Set(filteredTrails.map((t) => t.id)),
    [filteredTrails]
  );

  // the tab names the resort's map: searches (and ads) for "<resort> trail
  // map" land on ?resort=<id>. An address that names none keeps the site's
  // title, though it opens on the last resort used.
  useEffect(() => {
    document.title = titled ? `${resort.name} Trail Map · My Ski Runs` : SITE_TITLE;
  }, [resort.name, titled]);

  return (
    <div className={styles.app}>
      <header className={styles.header}>
        <div className={styles.headerLeft}>
          {picker}
        </div>
        <div className={styles.headerRight}>
          <TripBar
            resortName={resort.name}
            trips={trips}
            activeTrip={activeTrip}
            onSelect={selectTrip}
            onCreate={createTrip}
            onUpdate={updateTrip}
            onDelete={deleteTrip}
            onExport={exportJson}
            onImport={importJson}
            onSummary={openSummary}
          />
        </div>
      </header>

      <FilterBar
        activeDifficulties={activeDifficulties}
        filterMode={filterMode}
        onToggleDifficulty={toggleDifficulty}
        onSetFilterMode={setFilterMode}
      />

      <div className={styles.main}>
        <div className={styles.mapArea}>
          <ImageMap
            ref={mapRef}
            resort={resort}
            filteredTrailIds={filteredTrailIds}
            skiedTrails={skiedTrails}
            skiedEver={skiedEver}
            hoveredTrail={hoveredTrail}
            onToggleTrail={toggle}
            onTapTrail={() => trackFirst('Run tapped', { resort: resort.id, from: ARRIVED })}
            onHoverTrail={setHoveredTrail}
            showHint={skiedTrails.size === 0}
            conditions={conditions}
          />
          <Credit resortName={resort.name} />
        </div>

        <aside className={styles.sidebar}>
          <StatsPanel
            trails={trails}
            skiedTrails={skiedTrails}
            skiedEver={skiedEver}
            tripName={activeTrip?.name ?? null}
            onOpenSummary={activeTrip ? openSummary : undefined}
          />
          <TrailList
            trails={filteredTrails}
            peaks={resort.peaks}
            skiedTrails={skiedTrails}
            skiedEver={skiedEver}
            searchQuery={searchQuery}
            onSearchChange={setSearchQuery}
            onToggleTrail={toggle}
            onLocateTrail={(id) => mapRef.current?.focusTrail(id)}
            onHoverTrail={setHoveredTrail}
            onClearFilters={() => {
              setAllDifficulties();
              setFilterMode('all');
              setSearchQuery('');
            }}
            conditions={conditions}
          />
        </aside>
      </div>

      {summaryOpen && activeTrip && (
        <TripSummary
          trip={activeTrip}
          trips={allTrips}
          resort={resort}
          onClose={() => setSummaryOpen(false)}
          onLocateTrail={(id) => mapRef.current?.focusTrail(id)}
        />
      )}
    </div>
  );
}

export default App;
