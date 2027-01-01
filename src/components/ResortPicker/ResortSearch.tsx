import { useEffect, useId, useLayoutEffect, useMemo, useRef, useState, type KeyboardEvent, type ReactNode } from 'react';
import { byRegion, searchResorts, type ResortOption } from '../../resortSearch';
import { loadTrailIndex, searchTrails, type TrailHit, type TrailIndex } from '../../trailSearch';
import { DIFFICULTY_COLORS, DIFFICULTY_ICONS, DIFFICULTY_LABELS, DIFFICULTY_UI_COLORS } from '../../types';
import styles from './ResortSearch.module.css';

interface ResortSearchProps {
  resorts: readonly ResortOption[];
  /** the resort on screen, if there is one */
  value?: string;
  /** a resort picked, or a trail found by the search across resorts (open its resort on it) */
  onChoose: (id: string, trailId?: string) => void;
  /** Escape */
  onClose: () => void;
  /** is the list showing? */
  open: boolean;
  /** typing, a click or an arrow key asks for the list */
  onOpen?: () => void;
  placeholder: string;
  autoFocus?: boolean;
  /** the search box's looks, and the list's place */
  inputClass?: string;
  listClass?: string;
  /** a light list, on the home page */
  onLight?: boolean;
}

type Option = { kind: 'resort'; resort: ResortOption } | { kind: 'trail'; hit: TrailHit };

/** A search box over the resorts, grouped by state until something is typed,
 * then best match first, and under them the trails of every resort whose name
 * matches (src/trailSearch.ts). Arrow keys move, Enter picks, Escape closes.
 * The header's resort button opens one (ResortPicker); the home page has one
 * in sight. */
export function ResortSearch({
  resorts,
  value,
  onChoose,
  onClose,
  open,
  onOpen,
  placeholder,
  autoFocus,
  inputClass,
  listClass,
  onLight = false,
}: ResortSearchProps): ReactNode {
  const [query, setQuery] = useState('');
  // start on the current resort, so Enter keeps it and the arrows move from it; with none, on nothing (-1)
  const [active, setActive] = useState(() => byRegion(resorts).flatMap((g) => g.resorts).findIndex((r) => r.id === value));
  const listId = useId();

  const groups = useMemo(
    () => (query.trim() ? [{ region: '', resorts: searchResorts(resorts, query) }] : byRegion(resorts)),
    [resorts, query],
  );
  // the trail index loads the first time a search is typed
  const [trailIndex, setTrailIndex] = useState<TrailIndex | null>(null);
  const [indexFailed, setIndexFailed] = useState(false);
  const typed = query.trim().length >= 2;
  useEffect(() => {
    if (!typed || trailIndex) return;
    let live = true;
    loadTrailIndex().then(
      (ix) => live && setTrailIndex(ix),
      () => live && setIndexFailed(true),
    );
    return () => {
      live = false;
    };
  }, [typed, trailIndex]);
  const trails = useMemo(
    () => (trailIndex && typed ? searchTrails(trailIndex, query, 25) : { hits: [], total: 0 }),
    [trailIndex, typed, query],
  );
  const options = useMemo<Option[]>(
    () => [
      ...groups.flatMap((g) => g.resorts.map((resort) => ({ kind: 'resort' as const, resort }))),
      ...trails.hits.map((hit) => ({ kind: 'trail' as const, hit })),
    ],
    [groups, trails],
  );
  const optionId = (i: number) => `${listId}-${i}`;

  const choose = (o: Option) => (o.kind === 'trail' ? onChoose(o.hit.resortId, o.hit.trailId) : onChoose(o.resort.id));

  // keep the active option in view
  useEffect(() => {
    if (open && active >= 0) document.getElementById(optionId(active))?.scrollIntoView({ block: 'nearest' });
  });

  // the list ends where the screen does, or a phone's keyboard: that covers the page without resizing it
  const listRef = useRef<HTMLUListElement>(null);
  useLayoutEffect(() => {
    const list = listRef.current;
    const seen = window.visualViewport;
    if (!open || !list || !seen) return;
    const fit = () => {
      const room = seen.offsetTop + seen.height - list.getBoundingClientRect().top - 8;
      list.style.setProperty('--room', `${Math.max(132, Math.round(room))}px`);
    };
    fit();
    seen.addEventListener('resize', fit);
    seen.addEventListener('scroll', fit);
    document.addEventListener('scroll', fit, true); // the page moving under it
    return () => {
      seen.removeEventListener('resize', fit);
      seen.removeEventListener('scroll', fit);
      document.removeEventListener('scroll', fit, true);
    };
  }, [open]);

  const onKeyDown = (e: KeyboardEvent) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      onOpen?.();
      if (!options.length) return;
      const down = e.key === 'ArrowDown';
      setActive((a) => (a < 0 ? (down ? 0 : options.length - 1) : (a + (down ? 1 : -1) + options.length) % options.length));
    } else if (e.key === 'Home' || e.key === 'End') {
      if (!options.length || query) return; // in a typed query they move the caret
      e.preventDefault();
      setActive(e.key === 'Home' ? 0 : options.length - 1);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      const pick = options[active] ?? (query.trim() ? options[0] : undefined);
      if (!open || !pick) onOpen?.();
      else choose(pick);
    } else if (e.key === 'Escape') {
      e.preventDefault();
      onClose();
    }
  };

  let index = 0;
  return (
    <>
      <input
        className={inputClass ?? styles.search}
        type="search"
        role="combobox"
        aria-expanded={open}
        aria-controls={listId}
        aria-autocomplete="list"
        aria-activedescendant={open && options[active] ? optionId(active) : undefined}
        aria-label="Search resorts and trails"
        placeholder={placeholder}
        value={query}
        autoFocus={autoFocus}
        autoComplete="off"
        spellCheck={false}
        onClick={onOpen}
        onChange={(e) => {
          setQuery(e.target.value);
          setActive(0);
          onOpen?.();
        }}
        onKeyDown={onKeyDown}
      />
      {/* tabIndex -1: the search box drives the list (arrow keys), so Tab skips this scroll box */}
      {open && (
        <ul ref={listRef} className={`${styles.list} ${onLight ? styles.light : ''} ${listClass ?? ''}`} id={listId} role="listbox" aria-label="Resorts" tabIndex={-1}>
          {groups.map((g) => (
            <li key={g.region || 'matches'} role="presentation">
              {g.region && (
                <div className={styles.region} role="presentation">
                  {g.region}
                </div>
              )}
              <ul role="group" aria-label={g.region || 'Matches'} className={styles.group}>
                {g.resorts.map((r) => {
                  const i = index++;
                  return (
                    <li
                      key={r.id}
                      id={optionId(i)}
                      role="option"
                      aria-selected={r.id === value}
                      className={`${styles.option} ${i === active ? styles.active : ''}`}
                      onPointerEnter={() => setActive(i)}
                      // pick on click; keep the focus in the search box meanwhile
                      onPointerDown={(e) => e.preventDefault()}
                      onClick={() => choose({ kind: 'resort', resort: r })}
                    >
                      <span className={styles.optionName}>{r.name}</span>
                      {!g.region && <span className={styles.optionRegion}>{r.region}</span>}
                      {r.id === value && (
                        <span className={styles.check} aria-hidden="true">
                          ✓
                        </span>
                      )}
                    </li>
                  );
                })}
              </ul>
            </li>
          ))}
          {trails.hits.length > 0 && (
            <li role="presentation">
              <div className={styles.region} role="presentation">
                Trails named “{query.trim()}” · {trails.total}
              </div>
              <ul role="group" aria-label="Trails" className={styles.group}>
                {trails.hits.map((h) => {
                  const i = index++;
                  return (
                    <li
                      key={`${h.resortId}/${h.trailId}`}
                      id={optionId(i)}
                      role="option"
                      aria-selected={false}
                      aria-label={`${h.name}, ${DIFFICULTY_LABELS[h.difficulty]}, at ${h.resortName}`}
                      className={`${styles.option} ${i === active ? styles.active : ''}`}
                      onPointerEnter={() => setActive(i)}
                      onPointerDown={(e) => e.preventDefault()}
                      onClick={() => choose({ kind: 'trail', hit: h })}
                    >
                      <span className={styles.trailIcon} style={{ color: (onLight ? DIFFICULTY_COLORS : DIFFICULTY_UI_COLORS)[h.difficulty] }} aria-hidden="true">
                        {DIFFICULTY_ICONS[h.difficulty]}
                      </span>
                      <span className={styles.optionName}>{h.name}</span>
                      <span className={styles.optionRegion}>
                        {h.resortName} · {h.region}
                      </span>
                    </li>
                  );
                })}
                {trails.total > trails.hits.length && (
                  <li className={styles.more} role="presentation">
                    {trails.total - trails.hits.length} more: type more of the name
                  </li>
                )}
              </ul>
            </li>
          )}
          {!options.length && (
            <li className={styles.empty} role="presentation">
              {typed && !trailIndex && !indexFailed
                ? 'Searching trails…'
                : `No resort or trail matches “${query.trim()}”${indexFailed ? ' (trails need a connection the first time)' : ''}`}
            </li>
          )}
        </ul>
      )}
    </>
  );
}
