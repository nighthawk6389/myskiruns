import { useEffect, useRef, useState } from 'react';
import styles from './ImageMap.module.css';

interface PanelTabsProps {
  panels: { id: string; name: string }[];
  current: string;
  onPick: (id: string) => void;
}

/** Which of a resort's maps is shown, when it's drawn on several (Vail). Where the names don't all fit they slide
 * sideways: the chosen one is brought into sight, and the row fades out at an edge with more beyond it. */
export function PanelTabs({ panels, current, onPick }: PanelTabsProps) {
  const row = useRef<HTMLDivElement>(null);
  const [more, setMore] = useState({ before: false, after: false });

  const look = () => {
    const e = row.current;
    if (!e) return;
    const before = e.scrollLeft > 4;
    const after = e.scrollWidth - e.clientWidth - e.scrollLeft > 4;
    setMore((m) => (m.before === before && m.after === after ? m : { before, after }));
  };

  useEffect(() => {
    if (!row.current) return;
    const ro = new ResizeObserver(look);
    ro.observe(row.current);
    return () => ro.disconnect();
  }, [panels]);

  useEffect(() => {
    const on = row.current?.querySelector<HTMLElement>('[aria-pressed="true"]');
    if (on && row.current) row.current.scrollLeft = on.offsetLeft - (row.current.clientWidth - on.offsetWidth) / 2;
  }, [panels, current]);

  return (
    <div className={styles.panelTabs} data-map-ui>
      <div
        ref={row}
        className={`${styles.panelRow} ${more.before ? styles.moreBefore : ''} ${more.after ? styles.moreAfter : ''}`}
        role="group"
        aria-label="Trail map"
        onScroll={look}
      >
        {panels.map((p) => (
          <button
            key={p.id}
            className={`${styles.panelTab} ${p.id === current ? styles.panelTabOn : ''}`}
            aria-pressed={p.id === current}
            onClick={() => onPick(p.id)}
          >
            {p.name}
          </button>
        ))}
      </div>
    </div>
  );
}
