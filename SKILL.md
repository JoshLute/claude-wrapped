---
name: pixel-wrapped
description: Make a pixel-art, Spotify-Wrapped-2026-style "Claude Wrapped" year in review from the user's local Claude Code logs and/or claude.ai data export, as an animated HTML story and an MP4 for Reels. Use when asked for Claude Wrapped, a Claude year in review, or Claude usage stats as a story.
---

# Claude Wrapped

This skill turns the user's own Claude data into a 17-slide animated story (with a ~80s reel cut). It uses pixel fonts, dithered topographic backgrounds, per-pixel animations, and an original chiptune. Everything runs locally. The output is mostly numbers and labels. The only prompt text it shows is the user's first prompt of the year (scrubbed of links, paths, emails, and long numbers) and their top catchphrases. File paths, project names, and chat titles never reach the HTML.

## Files

- `scripts/wrapped.py` is the analyzer. It needs only the Python 3.8+ standard library. It writes `wrapped.json` and a self-contained `claude-wrapped-<year>.html`.
- `scripts/render.py` is optional. It exports a 1080×1920 MP4 with audio and needs `playwright` + `ffmpeg`.
- `assets/player.html` is the player template. `wrapped.py` fills it in, so don't edit it by hand.

## Steps

1. **Find the data.**
   - **Claude Code:** the data lives in `~/.claude` (or `$CLAUDE_CONFIG_DIR`). `history.jsonl` holds every prompt. `projects/**/*.jsonl` holds the full transcripts, but Claude Code deletes those after 30 days unless `cleanupPeriodDays` was raised.
   - **Claude app:** the user needs a data export. They request it from Settings → Privacy → Export data on claude.ai or the desktop app; the mobile apps can't do it. A .zip arrives by email, and its link expires after about 24 hours. Ask if they have one. It's optional.
2. **Run the analyzer** from this skill's folder:
   ```
   python3 scripts/wrapped.py --year 2026 --age <their real age> [--export ~/Downloads/data-....zip] [--out ./claude-wrapped-2026]
   ```
   Ask the user for their real age first. It's optional, but the prompting-age slide uses it to show the gap ("5 yrs younger than you"). Add `--hide-first` to keep the first prompt's text off the intro slide, or `--strict` for zero text-derived content.
3. **Show the user the review list the script prints.** It lists the catchphrases, the full text of their first prompt, and their token-spend estimate. The first prompt and catchphrases are the only items derived from their text. They pass a common-English allowlist and an automatic denylist built from their own project, file, and branch names. Still, ask them before they post. To change anything, edit `wrapped.json` and rebuild:
   ```
   python3 scripts/wrapped.py --from-json ./claude-wrapped-2026/wrapped.json --out ./claude-wrapped-2026
   ```
4. **Open the HTML** in Chrome. The controls:
   - Tap or ←/→ to navigate. Each story waits for a tap before moving on
   - Hold to pause
   - Space to pause
   - M for music
   - S to save a PNG
   - R to record a video, which downloads an MP4 in Chrome or Safari
   - O for options: pick slides, use the "Reel cut" preset, toggle bars, grain, and scanlines, set speed
5. **Optional MP4 render**, which is frame-perfect and better than screen recording:
   ```
   pip install playwright && python -m playwright install chromium
   python3 scripts/render.py ./claude-wrapped-2026/claude-wrapped-2026.html --reel
   ```
   Use `--reel` for the ~80s cut, `--slides a,b,c` for a custom list, `--no-bars` to hide the progress bars, and `--mute` to drop the music.

6. **Give the user a short read on their year**, in plain sentences, from `wrapped.json` only. Cover their relationship status, their prompting age against their real age, their token rank (say it's an estimate), their peak hour, and their twin code. Point out anything that stands out, like a huge age gap or a top-1% spend. Keep it to a few lines and let the slides do the jokes.

If the user only wants to see the look, run `python3 scripts/wrapped.py --demo`.

## Slides

These are the slide ids. Each one maps to a Spotify 2026 feature.

- `cover` is the gift-wrap unwrap.
- `intro` (Intro Track) types out the first prompt of the year in a terminal window.
- `number` (minutes listened) shows total prompts.
- `words` compares your words to Claude's.
- `status` (Sound Status) is a relationship-status slot machine: married, long distance, love triangle, open relationship, situationship, or talking stage.
- `age` (Listening Age) is the prompting age, a ruler showing the gap from the user's real age, and an ID card.
- `genres` (Top 5 Genres) shows task types.
- `catchphrase` (Top Song Journey) shows your top phrases.
- `claudesaid` counts "You're absolutely right!".
- `habits` covers interruptions, 'continue', /clear, swears, and rm -rf.
- `place` (Listening Place) is a skyline scene picked by your peak hour.
- `timemachine` (Time Machine) shows prompts by month.
- `receipt` (Listening Receipts) prints a receipt.
- `tokens` shows total tokens (cache reads, input, output), the API-equivalent cost, and an estimated rank among Claude Code users on a spend curve.
- `twin` (Audio Twin) says which city your Claude twin is close to, with their age, star sign, peak time, and prompt style on a spinning pixel globe.
- `connected` (How you're connected) says you share a peak time and prompt style but not an age, then reveals your twin is also a LARPer chud and gives you a shareable twin code.
- `outro` is the share card with a CRT power-off.

Slides without enough data are skipped automatically.

## Notes

- Never paste the user's prompts, file paths, or project names into anything you write for them. Work only from `wrapped.json`.
- The token rank is an estimate, and the slide says so. Anthropic doesn't publish per-user rankings. It publishes Claude Code averages (about $13 per developer per active day, under $30 for 90% of users), and the script fits a log-normal curve through those two points. Cost uses list API prices per model, so it's what the usage would cost on the API, not what a subscriber paid.
- Twin codes look like `22H-DBG-MAR` (peak hour, top genre, status). They're meant for comment sections, where matching codes make "twins".
- If transcripts only cover the last month, the script says so. Tell the user that tool, token, and model numbers cover that window. To keep a full year next time, they can add `"cleanupPeriodDays": 400` to `~/.claude/settings.json`.
