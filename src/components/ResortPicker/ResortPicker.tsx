import { useEffect, useRef, useState } from 'react';
import type { ResortOption } from '../../resortSearch';
import { ResortSearch } from './ResortSearch';
import styles from './ResortPicker.module.css';

interface ResortPickerProps {
  resorts: readonly ResortOption[];
  value: string;
  /** a resort picked, or a trail found by the search across resorts (open its resort on it) */
  onChange: (id: string, trailId?: string) => void;
  /** the chosen resort's data is still loading */
  busy: boolean;
}

/** A resort was just picked: the header (and this button with it) is rebuilt
 * for the new resort, so the new button takes the focus when it mounts. */
let refocusOnMount = false;

/** The header's resort button: it opens the search over the resorts and their
 * trails (ResortSearch). */
export function ResortPicker({ resorts, value, onChange, busy }: ResortPickerProps) {
  const [open, setOpen] = useState(false);
  const wrapRef = useRef<HTMLDivElement>(null);
  const buttonRef = useRef<HTMLButtonElement>(null);
  const current = resorts.find((r) => r.id === value);

  const close = (refocus: boolean) => {
    setOpen(false);
    if (refocus) buttonRef.current?.focus();
  };
  const choose = (id: string, trailId?: string) => {
    close(true);
    if (id !== value) refocusOnMount = true;
    else if (!trailId) return;
    onChange(id, trailId);
  };

  useEffect(() => {
    if (!refocusOnMount) return;
    refocusOnMount = false;
    buttonRef.current?.focus();
  }, []);

  // close on a click or tap outside
  useEffect(() => {
    if (!open) return;
    const outside = (e: PointerEvent) => {
      if (!wrapRef.current?.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener('pointerdown', outside);
    return () => document.removeEventListener('pointerdown', outside);
  }, [open]);

  return (
    <div
      className={styles.wrap}
      ref={wrapRef}
      // Tab (or anything else) taking the focus out of the picker closes it
      onBlur={(e) => {
        if (open && !wrapRef.current?.contains(e.relatedTarget as Node | null)) setOpen(false);
      }}
    >
      <button
        ref={buttonRef}
        type="button"
        className={styles.button}
        onClick={() => (open ? close(false) : setOpen(true))}
        aria-haspopup="dialog"
        aria-expanded={open}
        aria-label={`Resort: ${current?.name ?? ''}. Change resort`}
        aria-busy={busy}
      >
        <span className={styles.name}>{current?.name}</span>
        <span className={styles.chevron} aria-hidden="true">
          ▾
        </span>
      </button>
      {open && (
        <div className={styles.panel} role="dialog" aria-label="Choose a resort">
          <ResortSearch
            resorts={resorts}
            value={value}
            onChoose={choose}
            onClose={() => close(true)}
            open
            placeholder={`Search ${resorts.length} resorts, a state or a trail…`}
            autoFocus
          />
        </div>
      )}
    </div>
  );
}
