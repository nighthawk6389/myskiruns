# The "Save to Map" iOS Shortcut

Two ways to get it. The manual build takes about five minutes; the file import needs a Mac.

You need two values from `setup/deploy_apps_script.sh`'s final output (also in `secrets.env`):

- **Backend URL**: `https://script.google.com/macros/s/…/exec` (`PINS_URL`)
- **Secret**: `SHARED_SECRET`

## Option A: build it in the Shortcuts app (iPhone)

Open **Shortcuts → + (new shortcut)**, name it **Save to Map**, then:

1. Tap the **ⓘ** (info) button at the bottom → turn on **Show in Share Sheet**. Under *Share Sheet Types* keep only **URLs**, **Text** and **Safari web pages**.
2. The first action **Receive … input from Share Sheet** appears. Set *If there's no input* to **Ask For: Text** (so you can also paste a link by hand).
3. Add **Get URLs from Input** (input: *Shortcut Input*).
4. Add **Get Item from List** → *First Item* from *URLs*. Rename this result (tap it → Rename) to **PostURL**.
5. Add **Text** containing just the magic variable *Shortcut Input* → **Set Variable** `Shared`.
6. Add **Get Contents of URL**:
   - URL: your **Backend URL**
   - Tap **Show More** → Method **POST**, Request Body **JSON**
   - Add fields (all type *Text*):
     - `url` → *PostURL*
     - `sharedText` → *Shared*
     - `secret` → your secret (paste it)
7. Add **Get Dictionary Value** → *Value* for key `status` in *Contents of URL*. Set Variable `Status`.
8. Add **Get Dictionary Value** → key `message` in *Contents of URL*. Set Variable `Message`.
9. Add **If** *Status* **is** `NEEDS_PLACE`:
   - **Ask for Input** (Text) with prompt *Message* (it reads "I couldn't read that post. Where is this?"). Set Variable `Place`.
   - **Get Contents of URL**: same URL, POST, JSON, fields `url` → *PostURL*, `sharedText` → *Shared*, `secret` → secret, **`place` → *Place***.
   - **Get Dictionary Value** key `message` from that result → **Show Notification** with it.
   - **Otherwise**:
   - **Show Notification** with *Message*.
   - **End If**.
10. Done. In Instagram: **Share (paper-plane icon) → Share to… → Save to Map**. (On a reel: the three dots → Share → Share to…).

Responses you will see: `Saved: …`, `Already saved: …`, `Could not locate …`, or `Save failed: …`.
Pick **Allow** the first time it asks to contact `script.google.com`.

## Option B: import the file (needs a Mac once)

`SaveToMap.shortcut` in this folder is the same shortcut, unsigned. iOS only imports signed shortcut files, so on a Mac (macOS 12+):

```sh
# 1. put your backend URL and secret into the file
sed -e 's|__BACKEND_URL__|https://script.google.com/macros/s/XXX/exec|g' -e 's|__SECRET__|your-secret|g' \
    SaveToMap.shortcut.plist > SaveToMap.unsigned.shortcut
# 2. sign it, then AirDrop / iCloud it to the iPhone and open it
shortcuts sign --mode anyone --input SaveToMap.unsigned.shortcut --output SaveToMap.shortcut
```

Then in the Shortcuts app, open the shortcut's **ⓘ** panel and confirm **Show in Share Sheet** is on.
The plist is generated from the step list above and has not been executed on a device in this build; if it misbehaves, use Option A.

## Optional: an "Add Place" shortcut (no Instagram involved)

New shortcut **Add Place**:

1. **Ask for Input** (Text), prompt *Where? (place, city)*.
2. **Get Contents of URL**: your Backend URL, POST, JSON, fields `place` → *Provided Input*, `secret` → your secret.
3. **Get Dictionary Value** key `message` → **Show Notification**.

Assign it to the Action Button, a widget, or say "Hey Siri, Add Place". The map's **＋** button does the same thing from the home-screen app.

## Tips

- Add the shortcut to the Home Screen or Action Button too: "Save to Map" → Ask for Text lets you paste any Instagram link.
- To change the backend URL or secret later, edit the two **Get Contents of URL** actions.
