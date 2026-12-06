# Deploying the tracker to Vercel

The site is just static files in `public/` (built by `./build/build.sh`). There's no backend, no install step and no build on Vercel's side.

## Option A: GitHub + Vercel (auto-deploys on every push)

```bash
cd paladin-tracker
git init
git add .
git commit -m "Paladin tracker"
git branch -M main
git remote add origin git@github.com:<you>/paladin-tracker.git   # create the empty repo on GitHub first
git push -u origin main
```

Then on vercel.com: **Add New → Project → import the repo → Deploy**. `vercel.json` already tells Vercel to serve `public/` with no framework, so leave the build settings at their defaults.

## Option B: Vercel CLI (no GitHub)

```bash
npm i -g vercel
cd paladin-tracker
vercel          # first run links/creates the project, makes a preview URL
vercel --prod   # production URL
```

## Updating later

Edit `build/build_db.py` (research data) or `build/tracker.template.html` (app), run `./build/build.sh`, then `git push` (Option A) or `vercel --prod` (Option B). Your progress isn't affected: it lives in each browser, not on Vercel.

## Things to know

- **Progress is per device and per browser.** The site is the same everywhere; your ticks are not. Move them with *Data & settings → Copy progress as text*, then *Load pasted progress* on the other device (or Export/Import JSON).
- **First visit**: your progress from the local `tracker.html` doesn't carry over automatically. Export it from the local file and import it on the site once.
- **Privacy**: anyone with the URL can open the app (it only contains the public guide research), but nobody can see your progress. Search engines are asked not to index it (`noindex`). If you want the whole site behind a login, use Vercel's Deployment Protection settings for your project.
- **The addon** is downloadable from the site at `/downloads/PaladinTrackerExport-addon.zip` (also linked in Data & settings).
- Want real sync between PC and laptop (tick on one, see it on the other)? That needs a small database (e.g. Vercel KV/Upstash or Supabase) and a sign-in. Not included yet.
