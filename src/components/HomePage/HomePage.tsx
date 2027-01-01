import { useEffect, useRef, useState, type CSSProperties } from 'react';
import '@fontsource-variable/hanken-grotesk';
import { useAccount } from '../../account/account';
import { ANALYTICS_ON } from '../../analytics';
import { latestTripResort } from '../../home';
import { startOffline } from '../../offline';
import { RESORTS, resortEntry } from '../../resorts';
import { isLive } from '../../trips/log';
import { getTripsState } from '../../trips/store';
import { AccountDialog } from '../Account/AccountDialog';
import { ResortSearch } from '../ResortPicker/ResortSearch';
import home from './home.json';
import styles from './HomePage.module.css';

interface HomePageProps {
  /** a resort picked, or a trail of one */
  onChoose: (id: string, trailId?: string) => void;
}

interface Run {
  id: string;
  name: string;
  /** its name on the picture, where (percent of the map), and the side of the line it's on */
  tag?: (string | number)[];
  /** SVG paths, on a map 100 wide */
  lines: string[];
}

const { hero } = home;
const day: Run[] = hero.day.flat();
const lines = day.flatMap((run) => run.lines);
const percent = (n: number) => `${+n.toFixed(3)}%`;
/** A piece of the map filling the picture: how large the whole map is then, and where it starts. */
const stage = ([left, top, width, height]: number[]) => ({
  w: percent(1e4 / width),
  x: percent((-100 * left) / width),
  y: percent((-100 * top) / height),
  shape: `${width} / ${(height * hero.height) / 100}`,
});
const wide = stage(hero.wide);
const phone = stage(hero.phone);
const tripsResort = () => latestTripResort(getTripsState().trips.filter(isLive));
const inPhone = (x: number) => x >= hero.phone[0] && x <= hero.phone[0] + hero.phone[2];

/** The page for someone new (src/home.ts says when): what the site does, the
 * search over every resort and trail, and a few well-known mountains. The
 * picture is a real trail map from the app with a day's runs marked on it, in
 * the app's own overlays (tools/make_home_assets.cjs). */
export function HomePage({ onChoose }: HomePageProps) {
  const [listOpen, setListOpen] = useState(false);
  const searchRef = useRef<HTMLDivElement>(null);
  const account = useAccount();
  // the sign-in is open: with the mountain of the trips on this device before it
  const [signIn, setSignIn] = useState<{ had: string | null } | null>(null);
  const heroResort = resortEntry(hero.id);

  // no map loads here to start the offline copy (src/offline.ts): start it if the visitor stays a while
  useEffect(() => {
    const t = setTimeout(startOffline, 8000);
    return () => clearTimeout(t);
  }, []);

  // close the list on a click or tap outside
  useEffect(() => {
    if (!listOpen) return;
    const outside = (e: PointerEvent) => {
      if (!searchRef.current?.contains(e.target as Node)) setListOpen(false);
    };
    document.addEventListener('pointerdown', outside);
    return () => document.removeEventListener('pointerdown', outside);
  }, [listOpen]);

  // on a phone the keyboard takes the lower half of the screen: the search goes to the top, its list under it
  const openList = () => {
    setListOpen(true);
    if (!matchMedia('(max-width: 760px), (max-height: 500px)').matches) return;
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    searchRef.current?.scrollIntoView({ block: 'start', behavior: still ? 'auto' : 'smooth' });
  };

  const closeSignIn = () => {
    setSignIn(null);
    // signed in on a new device, and their trips are here now: on to their mountain
    const theirs = tripsResort();
    if (theirs && !signIn?.had) onChoose(theirs);
  };

  return (
    <div className={styles.page}>
      <header className={styles.top}>
        <span className={styles.brand}>
          <span aria-hidden="true">⛷</span> My Ski Runs
        </span>
        <nav className={styles.nav}>
          <a href="/trail-maps/">All trail maps</a>
          {account.status !== 'off' && (
            <button type="button" onClick={() => setSignIn({ had: tripsResort() })} disabled={account.status === 'loading'}>
              {account.status === 'signed-in' ? 'Account' : 'Sign in'}
            </button>
          )}
        </nav>
      </header>

      <main>
        <section className={styles.hero}>
          <div className={styles.pitch}>
            <h1>Mark every run you ski</h1>
            <p>
              Pick from {RESORTS.length} resorts’ own trail maps, tap each run as you ski it, and see what’s left. It’s
              free, with no app to download, and it works without signal.
            </p>
            <div
              className={styles.search}
              ref={searchRef}
              onBlur={(e) => {
                if (!searchRef.current?.contains(e.relatedTarget as Node | null)) setListOpen(false);
              }}
            >
              <ResortSearch
                resorts={RESORTS}
                onChoose={onChoose}
                onClose={() => setListOpen(false)}
                open={listOpen}
                onOpen={openList}
                placeholder="Search a resort, state or trail"
                inputClass={styles.input}
                listClass={styles.list}
                onLight
              />
            </div>
          </div>

          <div
            className={styles.picture}
            style={
              {
                '--wide-w': wide.w, '--wide-x': wide.x, '--wide-y': wide.y, '--wide-shape': wide.shape,
                '--phone-w': phone.w, '--phone-x': phone.x, '--phone-y': phone.y, '--phone-shape': phone.shape,
              } as CSSProperties
            }
          >
            <picture>
              <source media="(max-width: 760px)" srcSet="/home/hero-phone.webp" />
              <img src="/home/hero-wide.webp" alt={`${heroResort.name}'s trail map with a day's runs marked on it`} fetchPriority="high" />
            </picture>
            <div className={styles.stage}>
              <svg viewBox={`0 0 100 ${hero.height}`} aria-hidden="true">
                {/* all the casings first, so that where two runs meet neither cuts the other's line */}
                {[styles.casing, styles.line].map((look) =>
                  lines.map((d, n) => <path key={look + d} className={look} d={d} pathLength={1} style={{ '--n': n } as CSSProperties} />),
                )}
              </svg>
              {day.map((run, n) => {
                if (!run.tag) return null;
                const [name, x, y, side] = run.tag as [string, number, number, string];
                return (
                  <button
                    key={run.id}
                    type="button"
                    className={`${styles.tag} ${side === 'left' ? styles.left : ''} ${inPhone(x) ? '' : styles.wideOnly}`}
                    style={{ left: percent(x), top: percent(y), '--n': n } as CSSProperties}
                    onClick={() => onChoose(hero.id, run.id)}
                    aria-label={`${name} at ${heroResort.name}: open it on the map`}
                  >
                    {name}
                  </button>
                );
              })}
            </div>
          </div>
        </section>

        <section className={styles.mountains} aria-labelledby="mountains">
          <h2 id="mountains">Start with a mountain you know</h2>
          <ul>
            {home.mountains.map((m) => {
              const r = resortEntry(m.id);
              return (
                <li key={m.id}>
                  <a
                    href={`/?resort=${m.id}`}
                    onClick={(e) => {
                      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; // a new tab or window
                      e.preventDefault();
                      onChoose(m.id);
                    }}
                  >
                    <img src={`/home/${m.id}.webp`} alt="" width={560} height={420} loading="lazy" />
                    <span className={styles.name}>{r.name}</span>
                    <span className={styles.where}>
                      {r.region}, <span>{m.runs} runs</span>
                    </span>
                  </a>
                </li>
              );
            })}
          </ul>
          <a className={styles.all} href="/trail-maps/">
            See all {RESORTS.length} trail maps
          </a>
        </section>
      </main>

      <footer className={styles.foot}>
        <p>
          My Ski Runs is an independent app, not affiliated with any resort. The trail maps are the resorts’ own.
        </p>
        <p className={styles.links}>
          <a href="/privacy/">Privacy</a>
          {ANALYTICS_ON && (
            <button type="button" data-cookie-settings>
              Cookie settings
            </button>
          )}
        </p>
      </footer>
      {signIn && <AccountDialog onClose={closeSignIn} />}
    </div>
  );
}
