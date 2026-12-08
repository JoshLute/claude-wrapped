# Claude Wrapped (pixel edition)

A Spotify Wrapped-style year in review for Claude, built from your own usage. It reads the Claude Code logs on your machine (and, if you add it, your claude.ai data export), works out your stats, and plays them back as a pixel-art story you can tap through or record as a vertical video.

Everything runs locally. Nothing is uploaded.

## What you get

17 stories, each built from your own numbers:

- **Intro prompt:** the first thing you asked Claude this year, typed out in a terminal
- **Total prompts:** prompts, sessions and active days
- **Relationship status:** married, long distance, love triangle, situationship and so on, based on how you show up
- **Prompting age:** how old you sound when you prompt, compared with your real age
- **Top genres, catchphrases, and how often Claude said "You're absolutely right!"**
- **Bad habits:** interruptions, 'continue', /clear, swearing, rm -rf
- **Token burn:** total tokens, what they'd cost at API prices, and roughly where you rank among Claude Code users
- **Your Claude twin:** a city, an age and a star sign, plus what you share and what you don't. It turns out your twin is a LARPer chud, and so are you
- Coding place, time machine, a receipt, and a share card at the end

## Install

**Claude Code:**

```
git clone https://github.com/JoshLute/claude-wrapped ~/.claude/skills/pixel-wrapped
```

Then ask Claude: **"make my Claude Wrapped"**. It will ask your age (optional, for the prompting-age gap), run the analyzer on your logs, show you what will appear on screen, and give you a short read on your year.

**Claude app:** download this repo as a zip and add it as a skill.

## Run it yourself

Requires Python 3.8+; no packages needed.

```
python3 scripts/wrapped.py --age 24
python3 scripts/wrapped.py --age 24 --export ~/Downloads/<your claude.ai export>.zip
```

Open `claude-wrapped-<year>/claude-wrapped-<year>.html` in Chrome.

- Tap to go to the next story; each one waits for you
- Hold to pause
- M turns on the music
- S saves a PNG of the current story
- R records the whole thing as a video
- O picks which stories to include

Useful flags:

| Flag | What it does |
|---|---|
| `--age N` | your real age, for the prompting-age gap |
| `--export PATH` | add your claude.ai data export (.zip, folder or conversations.json) |
| `--hide-first` | don't show your first prompt of the year |
| `--strict` | no text from your prompts at all |
| `--demo` | fake data, to see the look |
| `--from-json PATH` | rebuild after editing `wrapped.json` |

### Export an MP4 for Reels or TikTok

```
pip install playwright && python -m playwright install chromium
python3 scripts/render.py claude-wrapped-2026/claude-wrapped-2026.html --reel
```

`--reel` makes an ~80-second cut. Use `--slides cover,number,age,tokens,twin,connected` for your own list. Needs ffmpeg.

## Privacy

The page shows numbers and labels. The only text taken from your prompts is your first prompt of the year and your top catchphrases. Links, file paths, emails and long numbers in the first prompt are replaced with placeholders. Catchphrases only use common English words, and words that match your own project, file and branch names are blocked. The script prints all of it before you post, and `--hide-first` or `--strict` turns it off.

It never shows file or folder names, repo or branch names, chat titles, or your username.

## About the numbers

- **Claude Code only keeps full session logs for 30 days by default.** Prompt counts, streaks and catchphrases cover the whole year, but token and tool stats cover what's still on disk. Add `"cleanupPeriodDays": 400` to `~/.claude/settings.json` to keep a full year for next time.
- **The token rank is an estimate.** Anthropic doesn't publish where individual users rank. It does publish Claude Code averages: about $13 per developer per active day, with 90% under $30. The script fits a curve through those two numbers and places your daily spend on it.
- **Cost is the API price of your usage**, using list prices per model. It's not what a Pro or Max subscription charged you.
- **Your twin is made up.** The city, age and star sign come from your twin code. Your peak hour and prompt style come from your own data.

## Credits

- Fonts: Press Start 2P, Jersey 10 and Silkscreen, under the SIL Open Font License, converted to bitmaps
- Common-word list derived from [wordfreq](https://github.com/rspeer/wordfreq), whose word data is CC BY-SA 4.0
- Name filter derived from the NLTK names corpus
- World map derived from the [global-land-mask](https://github.com/toddkarin/global-land-mask) package

Not affiliated with Spotify or Anthropic.
