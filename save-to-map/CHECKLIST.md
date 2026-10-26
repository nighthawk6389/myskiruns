# Your checklist (in order)

Everything else is scripted. Budget: about 30 minutes, most of it waiting for Google.

## A. Accounts and keys (laptop)

- [ ] 1. Anthropic API key: <https://platform.claude.com/settings/keys> → Create key. Paste as `ANTHROPIC_API_KEY` in `secrets.env` (`cp secrets.env.example secrets.env` first).
- [ ] 2. Google Cloud project with billing: <https://console.cloud.google.com/> (Geocoding/Places/Maps JS have a monthly free allowance; a hobby map stays inside it).
- [ ] 3. Enable three APIs: <https://console.cloud.google.com/apis/library> → *Geocoding API*, *Places API (New)*, *Maps JavaScript API*.
- [ ] 4. Create two keys at <https://console.cloud.google.com/apis/credentials>:
      - server key (restrictions: none / APIs: Geocoding + Places (New)) → `GOOGLE_MAPS_SERVER_KEY`
      - browser key (Websites: `https://<your-github-user>.github.io/*` / API: Maps JavaScript API) → `GOOGLE_MAPS_BROWSER_KEY`
- [ ] 5. Turn on the Apps Script API: <https://script.google.com/home/usersettings>.
- [ ] 6. GitHub CLI logged in: `gh auth login`. (Pages on a private repo needs GitHub Pro; otherwise make the repo public in step C.)

## B. Backend (laptop, one browser approval)

- [ ] 7. `setup/deploy_apps_script.sh` → sign in to Google when the browser opens.
- [ ] 8. When the script pauses: open the printed editor link, run **installSecrets**, click through *Review permissions → Advanced → Go to Save to Map → Allow*, then press Enter in the terminal.
- [ ] 9. Copy the two lines it prints at the end: **Backend URL** and **Shortcut secret**.

## C. Map (laptop)

- [ ] 10. `setup/configure.sh`
- [ ] 11. `setup/bootstrap_repo.sh <you>/<repo-name>` (tell me the name and I can do this part from here instead).
- [ ] 12. Back in step 4's browser key, confirm the referrer is exactly `https://<you>.github.io/*`.

## D. iPhone

- [ ] 13. Build the Shortcut: `shortcut/README.md`, Option A (five minutes) with the Backend URL and secret from step 9.
- [ ] 14. Safari → open `https://<you>.github.io/<repo-name>/` → Share → **Add to Home Screen**.
- [ ] 15. Instagram → any post → Share → **Save to Map**. Expect a "Saved: …" notification; the pin is on the map after a refresh.

## E. Optional

- [ ] 16. Import your existing saved posts: request the export in Instagram (Your activity → Download your information → Saved → JSON), then `node tools/import_instagram_export.mjs <the zip>`. README → "Importing your existing saved posts".
- [ ] 17. On the map, tap **＋** once and paste the shortcut secret, so you can add places by hand from the home-screen app.

## If something fails

`README.md` → Troubleshooting. The Sheet's **Log** tab shows every error with the post's URL.
