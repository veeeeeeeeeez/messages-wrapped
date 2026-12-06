# Messages Wrapped

A year in review of your own texts, as a tap-through story that is always the same nine slides: your year in texts, your top 5, what your friends call you, a who-texted-this quiz, the words only you say, potty mouth, your texting personality, your group chat of the year with its awards, and Blends, a short Wrapped of just you and one friend or group chat, ready to send them.

It's a skill for [Blob](https://app.blob.cloud/get/mac). Your own Blob reads Messages on your Mac and builds the story as a private app in your Space. Nothing is shared for you, and no text is ever sent for you.

## Use it

In Blob on your Mac, send:

> Install the Messages Wrapped skill from github.com/veeeeeeeeeez/messages-wrapped, then make my Messages Wrapped

It needs Messages on that Mac and Full Disk Access for Blob. It takes about five minutes.

## What leaves your Mac

Your texts are read and counted locally, and your agent reads excerpts to write the words on the slides. That's all. A Blend you choose to send is built on its own, with only what's between you and that friend in it, and is shared only when you say so.

## What it won't show

Arguments, apologies, who drifted away, anything about family, anything intimate, slurs, money, or work secrets. It also skips the everyday: what it picks is what you say that nobody says back. The rules are in [CARDS.md](CARDS.md), and `scripts/finish.py` refuses any quote that isn't a real text.

## What's inside

- `SKILL.md`: the steps your agent follows.
- `CARDS.md`: the nine slides, the words each needs, the rules, and the voice.
- `scripts/`: read Messages, count, check the words, and build the slides and Blends. Every number comes from here; the agent writes only words.
- `app/`: the story itself, with a sync screen while it's being made, and the Blend view. The Blend slides follow the ones Blob's own Messages Wrapped makes.
- `scripts/gate/`: the anti-slop voice gate from [poseljacob/Inkling-2-Mini-tweet-v5](https://huggingface.co/poseljacob/Inkling-2-Mini-tweet-v5) (MIT), used to keep the lines from reading as AI writing.

MIT licensed.
