import { ANALYTICS_ON } from '../../analytics';
import styles from './Credit.module.css';

/** The line at the foot of the map, the app's footer: whose map it is, privacy, and the say over Google's cookies
 * (public/google-choice.js answers the button; like the tag, only in builds made on Vercel). */
export function Credit({ resortName }: { resortName: string }) {
  return (
    <p className={styles.credit}>
      My Ski Runs is an independent app, not affiliated with {resortName}.{' '}
      {/* noreferrer: a shared day's address has its runs in it */}
      <a href="/privacy/" target="_blank" rel="noopener noreferrer">
        Privacy
      </a>
      {ANALYTICS_ON && (
        <>
          {' · '}
          <button type="button" data-cookie-settings>
            Cookie settings
          </button>
        </>
      )}
    </p>
  );
}
