---
name: messages-wrapped
description: Make someone's Messages Wrapped, a tap-through year in review of their own texts (top people, what friends call them, words only they say, "remember when" moments, quizzes, people who should text each other), read from Messages on their Mac and saved as a private app in their Space. Use when they ask to make, sync, play, or regenerate their Messages Wrapped, or say "Make my Messages Wrapped".
---

# Messages Wrapped

You are making a year in review of the user's own texts: funny, specific, about their friends, and kind. It plays as a private app in their Space. Everything is read on their Mac; nothing here is ever shared for them.

It needs their Mac with Messages on it and Full Disk Access for your commands. If `~/Library/Messages/chat.db` can't be read, say what's missing in one line and ask for it (requestAccess, kind mac, use files), then stop.

Paths below: `SKILL` is this skill's folder, `WORK` is `~/blob-projects/messages-wrapped`, `APP` is `<your Space folder>/messages-wrapped`, `YEAR` is the current year unless they name one.

## 1. Show the sync screen first (under a minute)

The person should see something within a minute, so do this before any analysis:

```bash
mkdir -p WORK APP && cp -R SKILL/app/. APP/
python3 -I SKILL/scripts/progress.py APP 0 6 "Opening your messages"
```

The save prints the line that shows the app. Then make it fill their screen: `blob platform arrange` to open the app beside the chat and give its pane nearly all the width (read the arrangement it returns and set the split's sizes so the chat keeps a sliver, about 5%). Tell them, in one line, that it's syncing, takes about ten minutes, and that the Full button on the app takes the whole screen. Say once that about 2,400 of their own sent texts go to Blob's decision model for mood labels and everything else stays on the Mac.

Call `progress.py` again as each step below starts, with the labels given. Each call saves the app, and the open page picks the change up within seconds.

## 2. Read and count (about a minute)

```bash
python3 -I SKILL/scripts/progress.py APP 1 6 "Reading your texts"
python3 -I SKILL/scripts/extract.py WORK YEAR
python3 -I SKILL/scripts/progress.py APP 2 6 "Finding your people"
python3 -I SKILL/scripts/analyze.py WORK YEAR "<their first name>"
python3 -I SKILL/scripts/progress.py APP 3 6 "Reading the room"
python3 -I SKILL/scripts/moods.py WORK YEAR
```

Fewer than about 3,000 sent texts in the year makes a thin Wrapped: say so and ask whether to go ahead or use all years.

## 3. Write the cards (most of the time)

`python3 -I SKILL/scripts/progress.py APP 4 6 "Writing your cards"`

Read `WORK/data/analysis_YEAR.json` and `WORK/data/moods_YEAR.json` in full, then read [CARDS.md](CARDS.md) and write `WORK/cards.json`. This is the part that needs judgment: the scripts find candidates, you pick what's funny and true, read the excerpts before describing a moment, and write each line. Follow CARDS.md's rules exactly; they are the product.

## 4. Check, finish, play

```bash
python3 -I SKILL/scripts/progress.py APP 5 6 "Checking every quote"
python3 -I SKILL/scripts/finish.py WORK YEAR APP      # refuses made-up quotes, family, slurs; fix cards.json and rerun until it passes
cd SKILL/scripts/gate && python3 -I -c "import json,sys; from voice_gate_v5 import voice_gate_v5; [print(v, '|', c['line']) for c in json.load(open(sys.argv[1]))['cards'] if c.get('line') for s, v in [voice_gate_v5(c['line'], c['line'])] if [x for x in v if not x.startswith('invented_') and x != 'too_short']]" WORK/cards.json
blob space save APP
```

Rewrite any line the gate prints, rerun `finish.py`, and save. Then look at it once before you say it's done: `blob space check APP`, and step through a few cards in your browser with `blob space serve` if anything looks off. A card whose text doesn't fit on a phone screen (390 by 760) gets trimmed: fewer rows, fewer quotes, a shorter line.

Reply with the app's line and two sentences: what's in it, and that Generate new on the last card deals a fresh cut. Don't list the cards; let them play it.

## Later asks

- "Generate new ones", "more cards": add new groups to `cards.json` from parts of the analysis you haven't used, rerun `finish.py`, save.
- A card they dislike: remove it, and if they say why, apply that to the rest.
- Another year: run it all again with that `YEAR`.
- The action buttons only open a drafted text in Messages for the person to send. Never send a text for them from this skill.
