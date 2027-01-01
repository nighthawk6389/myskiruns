import { useEffect, useRef, useState } from 'react';
import type { Trail } from '../../types';
import { DIFFICULTY_ICONS, DIFFICULTY_LABELS, DIFFICULTY_UI_COLORS } from '../../types';
import type { Conditions } from '../../hooks/useConditions';
import { CONDITION_TAGS, MAX_TAGS, topTags } from '../../conditionTags';
import type { ReportKind } from '../../reports';
import { ReportForm } from './ReportForm';
import styles from './ImageMap.module.css';

/** the report form for a trail missing from the map, not one in the list */
const MISSING = '\u0000missing';

export interface SheetTrail {
  trail: Trail;
  /** screen px from the tap */
  distance: number;
}

interface TrailSheetProps {
  /** the run in front first, then the others near the tap */
  candidates: SheetTrail[];
  skiedTrails: Set<string>;
  skiedEver: Set<string>;
  onMark: (trail: Trail) => void;
  onHover: (id: string | null) => void;
  /** bring one of the others to the front */
  onChoose: (trail: Trail) => void;
  onClose: () => void;
  conditions: Conditions;
  /** a shared day: the trail's name and rating only */
  readOnly?: boolean;
  /** sends "Something wrong?" for a trail (null: one missing from the map here) */
  onReport?: (trailId: string | null, kind: ReportKind, note: string) => Promise<boolean>;
}

/** Bottom sheet for a tap on the map: the nearest run, with a large button to
 * mark or unmark it on the current trip and today's conditions, and under it
 * the other runs within a finger's width, a short row each: marked with one
 * tap too, or brought to the front by their name. */
export function TrailSheet({
  candidates,
  skiedTrails,
  skiedEver,
  onMark,
  onHover,
  onChoose,
  onClose,
  conditions,
  readOnly = false,
  onReport,
}: TrailSheetProps) {
  const [{ trail }, ...nearby] = candidates;
  // the trail whose report form is open, or MISSING for the sheet's own,
  // until another tap lists other trails or another is brought to the front
  const shown = candidates.map((c) => c.trail.id).join(' ');
  const [open, setOpen] = useState<{ shown: string; id: string } | null>(null);
  const reporting = open?.shown === shown ? open.id : null;
  const setReporting = (id: string | null) => setOpen(id === null ? null : { shown, id });
  const canReport = !readOnly && !!onReport;
  const nameRef = useRef<HTMLHeadingElement>(null);

  // On touch screens the tap that opened the sheet is followed by a synthetic
  // click at the same spot; ignore input briefly so it can't hit a button.
  const armed = useRef(false);
  useEffect(() => {
    const t = setTimeout(() => {
      armed.current = true;
    }, 350);
    return () => clearTimeout(t);
  }, []);

  const icon = (t: Trail) => (
    <span className={styles.sheetIcon} style={{ color: DIFFICULTY_UI_COLORS[t.difficulty] }} aria-hidden="true">
      {DIFFICULTY_ICONS[t.difficulty]}
    </span>
  );
  const skiedWhen = (t: Trail) => {
    if (skiedTrails.has(t.id)) return readOnly ? 'Skied that day' : 'Skied this trip';
    return !readOnly && skiedEver.has(t.id) ? 'Skied on an earlier trip' : '';
  };
  const markButton = (t: Trail, look: string, undoLook: string) => {
    const skied = skiedTrails.has(t.id);
    return (
      <button
        className={skied ? undoLook : look}
        onClick={() => armed.current && onMark(t)}
        aria-label={`${skied ? 'Remove' : 'Skied it'}: ${t.name}`}
      >
        {skied ? 'Remove' : 'Skied it'}
      </button>
    );
  };

  const counts = conditions.countsFor(trail.id);
  const mine = conditions.myVote(trail.id);
  const myTags = conditions.myTags(trail.id);
  const reported = topTags(counts.tags);
  const meta = [DIFFICULTY_LABELS[trail.difficulty], trail.isGlade && 'Glade', trail.isTerrainPark && 'Park', skiedWhen(trail)];

  return (
    <div className={styles.sheet} data-map-ui role="dialog" aria-label="Trails here">
      <div className={styles.sheetHeader}>
        <div className={styles.sheetInfo}>
          <h2 className={styles.sheetName} ref={nameRef} tabIndex={-1}>
            {icon(trail)}
            {trail.name}
          </h2>
          <div className={styles.sheetMeta}>{meta.filter(Boolean).join(' · ')}</div>
        </div>
        <button className={styles.sheetClose} onClick={() => armed.current && onClose()} aria-label="Close">
          ✕
        </button>
      </div>

      {!readOnly && (
        <>
          <div className={styles.sheetActions}>
            <div className={styles.conditions} role="group" aria-label={`Conditions on ${trail.name} today`}>
              <button
                className={`${styles.thumb} ${mine === 1 ? styles.thumbUp : ''}`}
                onClick={() => armed.current && conditions.vote(trail.id, 1)}
                aria-pressed={mine === 1}
                aria-label={`Good conditions (${counts.up})`}
                title="Good conditions today"
              >
                👍 <span>{counts.up}</span>
              </button>
              <button
                className={`${styles.thumb} ${mine === -1 ? styles.thumbDown : ''}`}
                onClick={() => armed.current && conditions.vote(trail.id, -1)}
                aria-pressed={mine === -1}
                aria-label={`Poor conditions (${counts.down})`}
                title="Poor conditions today"
              >
                👎 <span>{counts.down}</span>
              </button>
              <span className={styles.conditionsNote}>today</span>
            </div>
            {markButton(trail, styles.sheetMark, styles.sheetUndo)}
          </div>
          {reported.length > 0 && (
            <div className={styles.tagSummary}>
              {reported.map(({ tag, count }) => (
                <span key={tag.key}>
                  {tag.emoji} {tag.label}
                  {count > 1 && <b> {count}</b>}
                </span>
              ))}
            </div>
          )}
          {(mine || myTags.length > 0) && (
            <div className={styles.tagPicker} role="group" aria-label={`What's ${trail.name} like? Pick up to ${MAX_TAGS}`}>
              <span className={styles.tagPrompt}>What's it like?</span>
              {CONDITION_TAGS.map((tag) => {
                const on = myTags.includes(tag.key);
                return (
                  <button
                    key={tag.key}
                    className={`${styles.tagChip} ${on ? (tag.good === false ? styles.tagBad : tag.good ? styles.tagGood : styles.tagOn) : ''}`}
                    onClick={() => armed.current && conditions.toggleTag(trail.id, tag.key)}
                    aria-pressed={on}
                  >
                    {tag.emoji} {tag.label}
                  </button>
                );
              })}
            </div>
          )}
        </>
      )}

      {nearby.length > 0 && (
        <div className={styles.nearby}>
          <div className={styles.nearbyTitle} id="or-nearby">
            Or nearby
          </div>
          <ul aria-labelledby="or-nearby">
            {nearby.map(({ trail: t }) => (
              <li
                key={t.id}
                className={styles.nearbyRow}
                onPointerEnter={() => onHover(t.id)}
                onPointerLeave={() => onHover(trail.id)}
              >
                <button
                  className={styles.nearbyName}
                  data-trail={t.name}
                  onClick={() => {
                    if (!armed.current) return;
                    onChoose(t);
                    nameRef.current?.focus(); // this row is gone: on to the run it brought up
                  }}
                >
                  {icon(t)}
                  <span>{t.name}</span>
                  {skiedWhen(t) && (
                    <span className={styles.nearbySkied} role="img" aria-label={skiedWhen(t)} title={skiedWhen(t)}>
                      ✓
                    </span>
                  )}
                </button>
                {!readOnly && markButton(t, styles.nearbyMark, styles.nearbyUndo)}
              </li>
            ))}
          </ul>
        </div>
      )}

      {canReport && (
        <div className={styles.reports}>
          {reporting === trail.id ? (
            <ReportForm
              subject={trail.name}
              onSend={(kind, note) => onReport(trail.id, kind, note)}
              onClose={() => setReporting(null)}
            />
          ) : (
            <button className={styles.reportLink} onClick={() => armed.current && setReporting(trail.id)}>
              Something wrong with {trail.name}?
            </button>
          )}
          {reporting === MISSING ? (
            <ReportForm
              subject="a trail missing from the map"
              missing
              onSend={(kind, note) => onReport(null, kind, note)}
              onClose={() => setReporting(null)}
            />
          ) : (
            <button className={styles.reportLink} onClick={() => armed.current && setReporting(MISSING)}>
              A trail here is missing from the map?
            </button>
          )}
        </div>
      )}
      {!readOnly && conditions.mode === 'local' && (
        <div className={styles.sheetFootnote}>Condition votes are saved on this device only; sharing isn't set up yet.</div>
      )}
    </div>
  );
}
