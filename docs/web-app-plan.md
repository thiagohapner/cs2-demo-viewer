# Plan: turn the viewer into a web app

Status: approved 2026-12-06. Decisions: GitHub Pages with a public repository; drag-and-drop plus
an "Add match" button; automatic grouping of maps into matches; the double-click version is retired.

## Goal

A friend opens a link, drops a `.dem` file on the page, waits about half a minute, and sees the
match in the same viewer you have today. No install, no Python, works on Windows and Mac.
Demos never leave their computer.

## What your friend experiences

1. Opens the link. Your FURIA vs 1win match is already there.
2. Clicks **Add match** or drags one or more `.dem` files onto the page.
3. Sees a progress bar ("Reading Dust2… 40%"). About 15–35 s per map on a normal PC.
4. The match appears in the match dropdown. It is saved in their browser, so next time it is
   there immediately and they can delete the demo.
5. Maps of the same match are grouped automatically, like today (by name, or by the teams and
   date inside the demo; see "Grouping" below).

## What stays the same

- The whole look and feel: frosted panels, lime accent, layout, player selection, colors,
  avatar rings, zoom/pan/keyboard, phone layout.
- Player photos from `viewer/players/`, initials as fallback, "Set photo" for players without one.
- `index.html` stays one file for the viewer itself.

## What changes, and the rules it affects

| Today | Web app | Why |
|---|---|---|
| Opens by double-clicking `index.html` | Opens from a link (a website) | The browser parser only runs on a website, not from a double-clicked file. This drops the "must work on file://" rule. |
| Python turns demos into match files | The page does it itself, in the background | That's what makes it work without installing anything. |
| Matches are files in `viewer/matches/` | Your built-in match stays a file; added matches live in each person's browser | Each friend's matches are their own; nothing is uploaded. |
| `Update matches.cmd` | Retired, once the browser version gives the same results | One way to add matches instead of two. |

New files next to `index.html`: the parser (two files, about 3 MB, loaded once and then cached),
and radar images for every map (about 2–3 MB), so demos from any map work, not just Cache and Dust2.

## How it works inside (short version)

- **Parser:** the current demoparser2 code, built for the browser by me, with the small fix from
  the speed test. Rebuilding it after a CS2 update is one command.
- **Background worker:** the heavy reading runs in a separate background process of the page, so
  the viewer never freezes and the progress bar keeps moving.
- **Match builder:** the logic in `extract.py` and `build_data.py` (rounds, paths, grenades,
  kills, bomb, radar crop) rewritten in JavaScript. It produces exactly the same match data the
  viewer reads today, so the viewer code barely changes.
- **Storage:** finished matches go into the browser's built-in database (IndexedDB), which holds
  hundreds of MB. Photos set with "Set photo" stay where they are today.

## Steps (each one is a small commit you can look at)

1. **Parser + match builder in the browser.** A test page that turns both of our demos into
   match data. Done when its output matches the Python output for Cache and Dust2 (same rounds,
   kills, scores, paths). This is the biggest step.
2. **Make grenades faster.** The grenade step took 18 of the 33 seconds on Dust2. Ask the parser
   for less data (only every half second), aim for under 20 s per map.
3. **Add match in the viewer.** "Add match" button + drag-and-drop anywhere on the page, progress
   bar, error message for broken or unsupported demos, delete a match from the dropdown.
4. **All maps.** Radar images and coordinates for every current map.
5. **Put it online.** Free hosting (see decision 1), then check on your PC, a phone and, if you
   have one, a Mac.
6. **Clean up.** Update the README, retire `Update matches.cmd` and the Python pipeline (kept in
   git history), report the browser crash fix to the parser's author (only with your OK, since
   that posts publicly under your account).

After every viewer change I keep testing as today: no console errors, no overlapping panels at
1512×900 and phone width.

## Risks

- **Slow or old PCs.** A 300 MB demo needs about 2 GB of free memory. On an old 4 GB laptop it may
  fail; the page will then show a clear message instead of freezing.
- **CS2 updates.** When Valve changes the demo format, the parser needs a rebuild. Same is true for
  the Python version today.
- **Our parser fix.** Until the author includes it, we keep our 2-line change and re-apply it when
  updating.
- **Browser storage can be cleared.** If a friend clears their browser data, their added matches
  are gone and they need the demo again. An "export match" button could fix this later.

## Decisions for you (with my recommendation)

1. **Where to host it.**
   *Recommended: GitHub Pages*: free, no server, and every commit you push updates the site.
   It needs a free GitHub account and a repository you create (I can't create accounts for you).
   On the free plan the repository has to be public, so the code and the player photos in it can
   be seen by anyone who finds it.
   If you'd rather keep the repository private: *Cloudflare Pages* or *Netlify*, also free; slightly
   more setup. Either way the website itself is reachable by anyone who has the link.
2. **How friends add demos.**
   *Recommended: drag-and-drop plus an "Add match" button*, which work in every browser. The
   "pick your demos folder once" option only works in Chrome/Edge; I'd add it later if you miss it.
3. **Grouping maps into one match.**
   *Recommended: automatic.* Same two teams within a few hours = one match, with the file-name
   rule as before when it's used. Friends won't rename their demos, so the name rule alone isn't
   enough.
4. **Keep the double-click version?**
   *Recommended: no.* Keeping both doubles the work on every change. Your matches move over
   automatically, so nothing is lost.

## Rough effort

Step 1 is the main work; steps 2–6 are smaller. I'd do it over a few sessions, with something you
can try after step 3.
