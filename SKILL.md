---
name: messages-wrapped
description: Make someone's Messages Wrapped, a tap-through year in review of their own texts in nine fixed slides (texts and topics, top 5, what friends call them, a quiz, words only they say, potty mouth, texting personality, group chat of the year with awards, and Blends to send to friends), read from Messages on their Mac and saved as a private app in their Space. Use when they ask to make, sync, play, or regenerate their Messages Wrapped, say "Make my Messages Wrapped", or ask for a Blend, a blended Messages Wrapped with one friend or group chat.
---

# Messages Wrapped

You are making a year in review of the user's own texts: funny, specific, about their friends, and kind. It is always the same nine slides, in the same order. The scripts count every number and lay the slides out; you only choose and write the words. It plays as a private app in their Space. Everything is read on their Mac; nothing here is ever shared for them.

It needs their Mac with Messages on it and Full Disk Access for your commands. If `~/Library/Messages/chat.db` can't be read, say what's missing in one line and ask for it (requestAccess, kind mac, use files), then stop.

Paths below: `SKILL` is this skill's folder, `WORK` is `~/blob-projects/messages-wrapped`, `APP` is `<your Space folder>/messages-wrapped`, `YEAR` is the current year unless they name one.

## 1. Show the sync screen first (under a minute)

The person should see something within a minute, so do this before any analysis:

```bash
mkdir -p WORK APP && cp -R SKILL/app/. APP/
python3 -I SKILL/scripts/progress.py APP 0 4 "Opening your messages"
```

The save prints the line that shows the app. Then make it fill their screen: `blob platform arrange` to open the app beside the chat and give its pane nearly all the width (read the arrangement it returns and set the split's sizes so the chat keeps a sliver, about 5%). Tell them, in one line, that it's syncing, takes about five minutes, and that the Full button on the app takes the whole screen. Their texts stay on the Mac: only you read excerpts, to write the words.

Call `progress.py` again as each step below starts, with the labels given. Each call saves the app, and the open page picks the change up within seconds.

## 2. Read and count (under a minute)

```bash
python3 -I SKILL/scripts/progress.py APP 1 4 "Reading your texts"
python3 -I SKILL/scripts/extract.py WORK YEAR
python3 -I SKILL/scripts/progress.py APP 2 4 "Finding your people"
python3 -I SKILL/scripts/analyze.py WORK YEAR "<their first name>"
```

Fewer than about 3,000 sent texts in the year makes a thin Wrapped: say so and ask whether to go ahead or use all years.

## 3. Write the words (most of the time)

`python3 -I SKILL/scripts/progress.py APP 3 4 "Writing your slides"`

Read `WORK/data/analysis_YEAR.json` in full, then read [CARDS.md](CARDS.md) and write `WORK/copy.json`. This is the part that needs judgment: the analysis ranks candidates by how unusual they are, you pick what's funny and true of this person, and write each line. Follow CARDS.md's rules exactly; they are the product.

## 4. Check, finish, play

```bash
python3 -I SKILL/scripts/finish.py WORK YEAR APP      # refuses made-up quotes, family, slurs, missing slots; fix copy.json and rerun until it passes
python3 -I SKILL/scripts/voice.py WORK              # the voice gate: prints any line you wrote that reads as AI writing
blob space save APP
```

Rewrite any line the gate prints, rerun `finish.py`, and save. Then look at it once before you say it's done: `blob space check APP`, and step through the slides in your browser with `blob space serve` if anything looks off. `finish.py` always writes exactly nine slides; a line that runs long on a phone screen (390 by 700) gets shortened in `copy.json`, never dropped.

Reply with the app's line and two sentences: what's in it, and that the last slide has their Blends, each opening with See our Blend. Don't list the slides; let them play it.

## Blends

A Blend is a short Wrapped of just them and one friend or one group chat, said by them to that friend. The Wrapped's last slide carries five, the group chat of the year first, and a last card, Who else gets a blend, with the people they text most after those. See our Blend opens one inside their private app at once. Sending one is always their step:

- **"Hey Blob, make me a blended Messages Wrapped between me and Sam"**, or "... for the Hacker House chat" (their press on Send it at the end of a Blend, or typed): find the key in `analysis_YEAR.json`'s `blends.stats` (a person by their contact name, a group as `group:<its name>`), for a person make sure `copy.json`'s `blends` has their word (write it if not, as CARDS.md says), then build it alone in a folder of its own and save it:

  ```bash
  OUT="<your Space folder>/blend-<their-first-name>" && mkdir -p "$OUT" && cp -R SKILL/app/. "$OUT/"
  python3 -I SKILL/scripts/finish.py WORK YEAR "$OUT" --blend "<key>"
  blob space save "$OUT"
  ```

  That copy holds the one Blend and nothing else of theirs. Show it, and ask whether to share it by link. Only on their yes: `blob platform shareItem` with `access: "link"` for that item, then draft, never send, one line in their own texting voice with the link, for them to send themselves.
- **"Make blends for Sam, Jo, Priya"** (the last card's button): for each name, add its word to `copy.json`'s `blends` and build it as above. Someone past `blends.stats` can't have one yet: say so.

Nothing is shared or sent before their yes, and only what that yes names. Never send a text for them from this skill.

## Later asks

- A slide's words they dislike: rewrite that slot in `copy.json`, apply what they said to the rest, rerun `finish.py`, save.
- Another year: run it all again with that `YEAR`.
- The deck is always these nine slides. A request for a new kind of slide is a change to this skill, not to one person's deck.
