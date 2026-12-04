# Messages Wrapped

A year in review of your own texts, as a tap-through story: your top people, what your friends call you, the words only you say, "remember when" moments, quizzes, and people who should text each other.

It's a skill for [Blob](https://app.blob.cloud/get/mac). Your own Blob reads Messages on your Mac and builds the story as a private app in your Space. Nothing is shared for you, and no text is ever sent for you.

## Use it

In Blob on your Mac, send:

> Install the Messages Wrapped skill from github.com/veeeeeeeeeez/messages-wrapped, then make my Messages Wrapped

It needs Messages on that Mac and Full Disk Access for Blob. It takes about ten minutes.

## What leaves your Mac

Your texts are read and counted locally. About 2,400 of your own sent texts go to Blob's decision model to label their mood, and your agent reads excerpts to write the cards. That's all.

## What it won't show

Arguments, apologies, who drifted away, anything about family, anything intimate, slurs, money, or work secrets. The rules are in [CARDS.md](CARDS.md), and `scripts/finish.py` refuses any quote that isn't a real text.

## What's inside

- `SKILL.md`: the steps your agent follows.
- `CARDS.md`: the card catalogue, the rules, and the voice.
- `scripts/`: read Messages, count, label moods, check and assemble.
- `app/`: the story itself, with a sync screen while it's being made.
- `scripts/gate/`: the anti-slop voice gate from [poseljacob/Inkling-2-Mini-tweet-v5](https://huggingface.co/poseljacob/Inkling-2-Mini-tweet-v5) (MIT), used to keep the lines from reading as AI writing.

MIT licensed.
