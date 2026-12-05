# Home Display

A dark, large-type slideshow for a wall or desk display: clock, today's events, up next (with a live countdown), the next 12 hours of weather, the coming week of events, and a 6-day forecast.

- Weather comes from [Open-Meteo](https://open-meteo.com) (free, no API key).
- Calendar events come from your Apple (iCloud) calendars. A GitHub Action fetches them every ~15 minutes and publishes them alongside the page as `events.json`.
- Until you connect a calendar, the page shows demo events.

## 1. Put the files on GitHub

1. Create a new repository, e.g. `home-display`.
2. Upload everything in this folder **including the hidden `.github` folder** (drag the whole folder contents into GitHub's "Add file → Upload files" page; on a Mac press ⌘⇧. in Finder to show hidden folders).
3. In the repo go to **Settings → Pages** and set **Source** to **GitHub Actions**.

## 2. Share your Apple calendars

For each calendar you want to show (it has to be an iCloud calendar, not "On My Mac"):

- **Mac:** Calendar app → right-click the calendar → **Share Calendar…** → tick **Public Calendar** → copy the `webcal://` link.
- **iPhone:** Calendar → Calendars → ⓘ next to the calendar → turn on **Public Calendar** → **Share Link…** → Copy.
- **iCloud.com:** Calendar → click the share icon next to a calendar → **Public Calendar** → copy link.

## 3. Give the links to GitHub

In the repo: **Settings → Secrets and variables → Actions → New repository secret**

- Name: `ICS_URLS`
- Value: one calendar per line. You can just paste URLs, or add a display name and colour:

```
Family | #ff9f43 | webcal://p00-caldav.icloud.com/published/2/AAAA...
Work   | #6cb6ff | webcal://p00-caldav.icloud.com/published/2/BBBB...
Kids   | webcal://p00-caldav.icloud.com/published/2/CCCC...
```

Then go to the **Actions** tab → **Update calendar & publish** → **Run workflow**. After it finishes (about a minute) your page is at:

`https://YOUR-USERNAME.github.io/home-display/`

Google Calendar, Outlook and other services that give you a "secret address in iCal format" work the same way: just add their URL as another line.

## 4. Point the Apolosign at it

Use the URL above. Add settings to the end of the URL so you never have to edit code:

| Add to URL | What it does |
|---|---|
| `?lat=42.36&lon=-71.06&place=Boston` | Your weather location (find lat/lon by right-clicking a spot in Google Maps) |
| `&units=c` | Celsius |
| `&h24=1` | 24-hour clock |
| `&night=0` | Turn off night dimming (default dims 10 PM – 6 AM) |
| `&demo=1` | Force demo events |
| `&slide=week&hold=1` | Show one slide and stop (handy while tweaking) |

Example: `https://you.github.io/home-display/?lat=42.36&lon=-71.06&place=Boston`

Tap the right side of the screen to skip ahead, the left third to go back.

## Customising

Open `index.html` and look for the `CONFIG` block near the top of the script: default location, slide durations (set one to `0` to hide that slide), and night-dim hours. The time zone used for the calendar is `CAL_TZ` in `.github/workflows/display.yml`.

## Good to know

- **Privacy:** GitHub Pages sites are public. Anyone who knows the URL can see your event titles, times and locations in `events.json`. The URL isn't listed anywhere, but if that matters, use a non-obvious repo name, or only share calendars you're comfortable with.
- **Refresh rate:** GitHub runs scheduled jobs roughly every 15 minutes but can be late at busy times. The page re-checks for new data every 5 minutes and weather every 15.
- **Inactivity:** GitHub pauses scheduled workflows in repos with no commits for 60 days and emails you first. Click the button in that email (or make any small commit) to resume.
- If a calendar fetch fails, the run stops and the site keeps showing the last good data. The bottom-right corner shows a note if the calendar data is more than 3 hours old.
