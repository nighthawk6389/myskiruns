# Save to Map

Share an Instagram post or reel to the **Save to Map** shortcut on your iPhone and the place it
is about appears as a pin on your own Google Map, installable on the home screen. Tapping a pin
opens the original post.

```
Instagram ─share─▶ iOS Shortcut ─POST─▶ Apps Script web app ─▶ Google Sheet "Pins"
                                           │  caption: oEmbed / embed page / og tags
                                           │  Claude: place, city, country, category, kids, note
                                           │  Google: Geocoding + Places text search
                                           ▼
                        GitHub Pages map (web/) ◀─GET JSON─ same web app (doGet)
```

| Folder | What |
|---|---|
| `apps-script/` | The backend: `Code.js` (routes), `Instagram.js` (caption), `Extract.js` (Claude), `Geocode.js`, `Sheet.js`, `Kml.js`, `Setup.js` |
| `web/` | The map: static PWA (Google Maps JS, marker clustering, filters, list by country, search, KML export) |
| `shortcut/` | The iOS Shortcut: step-by-step build and an unsigned `.plist` |
| `setup/` | `deploy_apps_script.sh`, `configure.sh`, `bootstrap_repo.sh` |
| `tools/` | `import_instagram_export.mjs`: queues every post from an Instagram data export |
| `test/` | `e2e.mjs` runs the backend in Node (live Instagram; Claude and Google live with `--live`); `web_check.cjs` drives the map in headless Chromium |

## Setup (in order)

Everything that can be scripted is. You do the logins, the keys and the iPhone taps.

### 0. Prerequisites on your Mac/PC

Node.js 18+, git, and the GitHub CLI (`gh auth login`). Nothing else: clasp runs through `npx`.

### 1. Keys → `secrets.env`

```sh
cp secrets.env.example secrets.env
```

Fill in:

1. **ANTHROPIC_API_KEY** from <https://platform.claude.com/settings/keys>.
2. In Google Cloud <https://console.cloud.google.com/>: create (or pick) a project, **enable** *Geocoding API*, *Places API (New)* and *Maps JavaScript API* (<https://console.cloud.google.com/apis/library>), then under *Credentials* create two API keys:
   - **GOOGLE_MAPS_SERVER_KEY**: Application restrictions *None*; API restrictions *Geocoding API, Places API (New)*. Used only by the Apps Script backend.
   - **GOOGLE_MAPS_BROWSER_KEY**: Application restrictions *Websites* with `https://<your-github-user>.github.io/*` (add `http://localhost:*/*` if you want to test locally); API restrictions *Maps JavaScript API*. This key is published in `web/config.js`; the referrer restriction is what protects it.
3. Optional **META_OEMBED_TOKEN**: a Meta app's `app_id|app_secret` with the *oEmbed Read* feature, for the official caption endpoint. Without it the backend reads Instagram's public embed page, which works for public posts.
4. Leave `SHARED_SECRET` and `READ_TOKEN` empty: the deploy script generates them.

### 2. Enable the Apps Script API once

<https://script.google.com/home/usersettings> → *Google Apps Script API* → **On**. (clasp cannot create projects without it.)

### 3. Deploy the backend

```sh
setup/deploy_apps_script.sh
```

It logs you into Google (browser opens once), creates a Google Sheet **Save to Map** with the script bound to it, pushes the code, then pauses for the **one manual step**: open the printed editor link, run `installSecrets`, approve the permissions. The script then removes the installer, deploys the web app, pings it, and prints the **backend URL** and the **shortcut secret**. Re-run the same script after any code change (the deployment id is kept, so the URL never changes).

Sanity check from the editor: run `selfTest` in `Setup.gs`. It pins *Grand Hotel Tremezzo* and logs the result (View → Logs).

### 4. Build the map config and publish

```sh
setup/configure.sh                               # writes web/config.js
setup/bootstrap_repo.sh <you>/save-to-map        # private repo + GitHub Pages (Actions)
```

The map is live at `https://<you>.github.io/save-to-map/` a minute later (Actions tab shows the deploy).
Then go back to the browser key and make sure its referrer restriction matches that URL.

> GitHub Pages on a **private** repo needs a GitHub Pro / Team plan; on the Free plan the repo must be public. Either way the page itself is public: the only secret it carries is the read token, which can read your pins but never write. Keep the shortcut secret out of the repo (it is: `secrets.env` is git-ignored).

### 5. iPhone

1. Build the shortcut: `shortcut/README.md` (five minutes), with the backend URL and secret from step 3.
2. Open the map URL in Safari → Share → **Add to Home Screen**.
3. Share any Instagram post → **Save to Map**. The notification says `Saved: Place, City`.

## How a save works

1. The Shortcut POSTs `{url, sharedText, secret}`. Bad secret → `ERROR`.
2. The URL is canonicalised (`/p/<code>/`, `/reel/<code>/`); if the Sheet already has it → `DUPLICATE`.
3. The caption is read: Meta oEmbed (if token) → `instagram.com/p/<code>/embed/captioned/` → `og:` tags. No caption and no `place` from you → `NEEDS_PLACE`, and the Shortcut asks "Where is this?" and resends with `place`.
4. Claude (`claude-opus-5-5`, structured JSON output, low effort, server-side refusal fallback on) returns `{place, city, country, category, kid_friendly, note, geocode_query}`.
5. Geocoding: Places Text Search (New) first for hotels/restaurants/activities, Geocoding API first for sights/nature/beaches; each falls back to the other, then to the city.
6. A row is appended to **Pins**: `timestamp, place, city, country, category, kid_friendly, note, lat, lng, instagram_url, thumbnail_url, caption_source, caption`. Errors go to the **Log** tab.

Categories: hotel, restaurant, cafe, kids activity, nature, beach, city sight, museum, shop, other.

## Importing your existing saved posts

Instagram has no API for your saved posts, but its data export lists them.

1. Instagram app → profile → ☰ → **Your activity** → **Download your information** (or Accounts Center → *Your information and permissions* → *Download your information*) → **Download or transfer information** → *Some of your information* → tick **Saved** (and **Likes** if you want those too) → *Download to device* → format **JSON**, date range *All time*.
2. Instagram emails a zip within a few minutes to a couple of days. Save it on your Mac/PC.
3. Queue everything in it:

   ```sh
   node tools/import_instagram_export.mjs ~/Downloads/instagram-<you>-<date>.zip
   node tools/import_instagram_export.mjs ~/Downloads/instagram-… --dry-run      # just list what it found
   node tools/import_instagram_export.mjs my-links.txt --hint "Lake Como"       # any file of URLs; the hint is given to every post
   ```

   It reads `PINS_URL` and `SHARED_SECRET` from `secrets.env`, dedupes against pins already on the map, and fills the Sheet's **Queue** tab.
4. The backend's trigger (installed by `installSecrets`) pins the queue about ten posts every five minutes, so 300 saved posts take a couple of hours. Progress: the **Queue** tab (`status` column) and the map's status line after a refresh. `runQueueNow` in `Setup.gs` processes a batch immediately.
5. Posts whose caption named no place end up `needs_place`: type where it is in the **place_hint** column and they are retried on the next run. Private or deleted posts stay `needs_place` / `error`; delete those rows or hint them.

Costs: each queued post is one Claude call (fractions of a cent on the default model) and one or two Google geocoding calls, inside Google's monthly free allowance for a few hundred pins.

## Adding places without Instagram

- **From the map**: tap **＋**, type the place (and optionally a note, a category, kid-friendly, a link). The first time, the app asks for the shortcut secret and keeps it in that browser only (⋯ → *Set the shortcut secret* to change it). Claude still fills in city, country and category; what you typed wins over what it infers.
- **From a Shortcut**: an "Add Place" shortcut is three actions: *Ask for Input* ("Where?") → *Get Contents of URL* POST JSON `{place: <Provided Input>, secret: …}` → *Show Notification* with `message`. Put it on the Action Button or in a widget. Steps in `shortcut/README.md`.
- **From the Sheet**: paste a URL into the **Queue** tab (column A, status `pending`) or type a row straight into **Pins** with `lat`/`lng`.

Typed places dedupe by name (case-insensitive), so "tivoli gardens" twice is one pin.

## Endpoints

| | |
|---|---|
| `POST <exec>` body `{url, sharedText?, place?, secret}` | → `{status: SAVED\|DUPLICATE\|NEEDS_PLACE\|ERROR, message, pin?}` |
| `POST <exec>` body `{place, note?, category?, kid_friendly?, url?, secret}` | a typed place; same statuses |
| `POST <exec>` body `{action: "enqueue", urls: [...], hint?, secret}` | → `{status: "OK", queued, skipped}` into the Queue tab |
| `GET <exec>?token=<READ_TOKEN>` | → `{status: "OK", count, pins: [...], queue: {pending, needs_place, …}}` |
| `GET <exec>?token=<READ_TOKEN>&format=kml` | → KML download (one folder per category) |
| `GET <exec>?ping=1` | → `{status: "OK", message: "alive"}` |

The map's **⋯ → Export KML** builds the same KML in the browser from the currently filtered pins; import it at <https://mymaps.google.com> (Create a new map → Import).

## Editing pins

The Sheet is the database: fix a name, move a pin by editing `lat`/`lng`, change a category or `kid_friendly` (`yes`/`no`), or delete a row. The map refreshes every time it is opened (and from ⋯ → Refresh).

## Rotating keys

| Key | Where | Then |
|---|---|---|
| Anthropic or Google server key | new value in `secrets.env` | `setup/deploy_apps_script.sh` (run `installSecrets` again when prompted) |
| Google browser key | new value in `secrets.env`, restrict it to the Pages URL | `setup/configure.sh`, commit and push `web/config.js` |
| Shortcut secret | blank `SHARED_SECRET=` in `secrets.env` | deploy script generates a new one; paste it into both *Get Contents of URL* actions of the Shortcut |
| Read token | blank `READ_TOKEN=` | deploy script, then `setup/configure.sh`, commit, push |

Script Properties can also be edited by hand: Apps Script editor → Project Settings → Script Properties. `showProperties` in `Setup.gs` lists which are set.

## Testing

```sh
node test/e2e.mjs            # backend in Node: live Instagram, mocked Claude + geocoding
ANTHROPIC_API_KEY=… GOOGLE_MAPS_SERVER_KEY=… node test/e2e.mjs --live
node test/web_check.cjs      # map UI in headless Chromium (needs Playwright + Chromium installed)
```

`e2e.mjs` posts three real public posts, answers a `NEEDS_PLACE`, re-posts each to check deduplication, saves a typed place, queues an export's worth of URLs and runs the queue, and reads the JSON and KML endpoints. `node tools/import_instagram_export.mjs test/fixtures/ig-export --dry-run` shows the export parser on a sample.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Shortcut shows nothing or "Bad secret" | The secret in the Shortcut differs from `SHARED_SECRET`; or the Shortcut's URL is the editor URL, not the `/exec` one |
| "Save failed: ANTHROPIC_API_KEY is not set" | `installSecrets` was not run after the last deploy; run it from the editor |
| `Claude HTTP 401/403` in the Log tab | Key invalid or no credit at platform.claude.com |
| `Geocoding REQUEST_DENIED` / `Places HTTP 403` | The server key's API restrictions must include Geocoding API and Places API (New); billing must be enabled on the project |
| Always `NEEDS_PLACE` | The post is private or Instagram changed its embed page; add a `META_OEMBED_TOKEN`. The share still works: answer the prompt |
| The map says "Google Maps failed to load" | Browser key referrer restriction doesn't match the Pages URL (include the trailing `/*`), or Maps JavaScript API isn't enabled |
| Map shows "Offline or backend error" | `PINS_URL`/`READ_TOKEN` in `web/config.js` are stale (re-run `configure.sh`), or the deployment access isn't "Anyone" |
| Thumbnails missing | Instagram CDN image URLs expire after a while; the pin and link still work |
| Import queue never moves | The trigger is missing: run `installTriggers` in `Queue.gs` (Triggers page in the editor shows it); or run `runQueueNow` |
| Many queued posts become `needs_place` at once | Instagram throttled the fetches from Google's servers; wait an hour and set their status back to `pending`, or add a `META_OEMBED_TOKEN` |
| "+" on the map says "Bad secret" | The secret you pasted differs from `SHARED_SECRET`; ⋯ → *Set the shortcut secret* |
| Pages workflow fails "web/config.js is missing" | Run `setup/configure.sh` and commit `web/config.js` |
| `clasp create` fails with "User has not enabled the Apps Script API" | Step 2 above |
| Browser pins the wrong spot | Edit `lat`/`lng` in the Sheet, or rename `place` to something Geocoding understands and delete the row to re-save |

## Security notes

- All keys live in Apps Script **Script Properties**; the code never contains them. The transient `Secrets.js` installer is git-ignored and removed from the project right after it runs.
- The web app runs as you with access "Anyone"; writes need `SHARED_SECRET`, reads need `READ_TOKEN`. Rotate both as above if they leak.
- The browser Maps key is public by design; its HTTP-referrer and API restrictions are the control. Set a daily quota on it in the Cloud console if you like.
