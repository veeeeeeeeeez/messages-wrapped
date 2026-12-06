# Writing the words

The deck is always the same nine slides. `analyze.py` counts everything, `finish.py` lays the slides out and fills in every number, and you write `copy.json`: only the words, one slot per slide. A slot left empty or breaking a rule stops `finish.py`, which says what to fix.

```json
{
  "owner": "Alex",
  "year": 2026,
  "names": { "Samantha Rivera": "Sam" },
  "open": { "about": "getting the pottery studio its permit, a van for the Baja trip, sourdough failures with Jo, and whose turn it is to host", "standout": "I am one bad email away from moving to a lighthouse and communicating by lamp" },
  "top": { "Sam Rivera": { "label": "gets the bug reports", "quote": "ok it broke again but in a new way" } },
  "called": { "names": ["lexi", "al", "alexander the ok"], "fact": "Jo has merged you and Sam into \"salex\" twice" },
  "quiz": { "text": "Alex did u take my bike", "wrong": ["Jo", "Sam", "Priya"], "line": "march 3, in front of the whole group chat. you gave it a haha" },
  "words": { "words": ["perchance", "yonder", "dang", "gnarly", "ope"], "line": "19 of your 22 perchances went to Sam. she keeps answering" },
  "potty": { "on": { "fuck": "the kiln with Sam, parking tickets with Jo", "shit": "sourdough with Jo" }, "roast": "Sam got 212 of these directly. she knows exactly who she is dating" },
  "personality": { "name": "Polite Chaos Agent", "types": "like a butler who lost a bet: perchance, yonder, ope, dang", "mood": "delighted by default, deadpan in the group chat, soft at goodnight" },
  "group": { "awards": { "funniest": ["Priya", "31 hahas, one for \"we are so back (we are not back)\""], "dictator": ["Jo", "900 texts, and 60 of them tell everyone what to do"] } },
  "blends": { "Sam Rivera": { "word": "debugging", "line": "you're who i text when it breaks in a new way." }, "group:Hacker House": { "tagline": "a group of 8 that plans trips it never takes" } }
}
```

`names` is optional: it changes how a contact is shown (the analysis already shows first names, and drops a prefix many contacts share, such as "Pledge").

## The one test: interesting means unusual

Every pick is something that deviates from the norm: what this person says, does, or is called that other people aren't. The analysis ranks candidates that way already (each with how often they sent it and how often friends sent it back), so the top of each list is where to look.

- Never pick what everyone texts. "Coming", "ok", "on my way", food, plans, sleep, class, and work are everyday life, however often they show up. Most recurring is not most them.
- Prefer the odd specific thing (a nickname, a made-up word, a running bit, a contact saved under a silly name) to a big number.
- A count belongs on a slide only when it surprises. The slides already show the numbers that matter; your lines say what they mean.

## Hard rules

They hold for everyone.

1. **Never surface a bad relationship.** Nothing about arguments, apologies, who drifted away, or who waits longest for a reply. The personality slide's ghost and ghosted numbers are totals across everyone and name no one; keep it that way.
2. **Family is left out.** No labels, quotes, awards, or Blends about parents, siblings, or relatives. The scripts keep family threads out of the candidates; don't bring them back in. The one exception is the potty mouth roast, which may imagine their mom or their partner reading it; it never quotes them.
3. **A partner is handled warmly.** Sweet and funny only. Nothing intimate, nothing from a fight, nothing sexual.
4. **Friends first, funny first.** The award names roast a friend by design (punching bag, biggest hater), so the reason given is light and comes from the chat itself: a count or a line they would laugh at, never a judgment of them.
5. **Quote real texts exactly.** Every quoted text must appear in the messages word for word (straight or curly apostrophes both pass). `finish.py` rejects anything else. Never invent or tidy a quote.
6. **Nothing that could hurt if it were shared.** No slurs even when the person used them, no drugs, no health, no money amounts, no company secrets or deals, no gossip that names a third person unkindly. A Blend is made to be sent: write its word and line as something the friend will read.
7. **Name people.** "Sam waited" is better than "someone waited".

## No filler headings

A slide's small heading names the slide and nothing else. Never add a label that only announces what's under it ("Fun fact", "Intermission", "One more thing", "In one line"): the content says it.

## Voice

Each line is one or two short sentences, lowercase, said to the person as "you". Dry, a little bit of a roast of them, with the real detail in it. No em dashes, no "not X, it's Y", no hashtags, no emoji, no exclamation marks.

Good: `you sent "perchance" 22 times. nobody has ever sent it back`
Good: `Jo has called you Captain 10 times and nobody has stopped her`
Bad: `Your communication style isn't just frequent, it's legendary!`

## The nine slides

What each shows, and the slot you write for it. Limits are characters.

1. **Your year in texts** (`open`). Shows the total, then one sentence that starts "mostly about", sent and received, and one text only they would send.
   - `about` (180): the rest of the sentence after "mostly about": four or five specific things, each with what they were doing about it ("getting the pottery studio its permit, a van for the Baja trip, sourdough failures with Jo, and whose turn it is to host"). Build it from `opener.topics` (words and phrases they use far more than their friends do) and check each against their texts. Things only this person's year had, never one-word categories.
   - `standout`: one text from `opener.wild`, exactly as written: a single unhinged, very-them text, the kind a friend would screenshot. Not their most common text, not a generic one; a longer one is fine. Skip any that names a third person unkindly.
2. **Your top 5** (`top`). Number one comes out alone, then moves up and the other four list in. Under them: how many people got a text, and the share these five got.
   - For each of the first five in `top_people.people`, keyed by contact name: `label` (30), what that friendship is, in the form "gets the goodnights" or "gets every we should", from their words and sample; and optionally `quote`, one real text of the owner's to them that shows it.
3. **They call you** (`called`). Up to five names, with who says each.
   - `names`: three to five from `what_they_call_me`. Keep real nicknames and misspellings of their name; drop their plain name and words that only start the same way.
   - `fact` (120): the fun fact at the bottom, from the names you didn't use or who says what.
4. **Who texted you this?** (`quiz`). One real text, four names.
   - `text`: one of `quiz.texts`, a text they gave a haha to, funny out of context, that several friends could plausibly have sent. `wrong`: three other friends from `quiz.friends`. `line` (110): what to say once they've answered.
5. **Words only you say** (`words`). The first word comes out alone, then the rest.
   - `words`: exactly five from `words_only_i_say`, the one with the most character first. `line` (110). `quotes` is optional, `{ "word": "a real text using it" }`, where the default example is dull.
6. **Potty mouth** (`potty`). The count, the top four words, what each was aimed at, and a roast.
   - `on`: for each of the first four in `curses.words`, a few words (48) mixing what it was about with who heard it, read from that word's `said_to`: "the kiln with Sam, parking tickets with Jo". The thing and the person, never just a count.
   - `roast` (110): one line imagining someone they love reading all of it, as "how would Sam feel about this" would: their partner by name, or their mom.
7. **Your texting personality** (`personality`). An archetype, how they type, the mood, then ghost and ghosted, typical reply, and peak hour, which the slide fills in itself.
   - Read `personality.voice_sample` and the samples under `top_people` before writing. This slot is about meaning, never counts: `finish.py` refuses a digit in it.
   - `name`: two to four words (28), an archetype for the voice. `types` (72): how they type, as a picture and three or four of their own words ("like a butler who lost a bet: perchance, yonder, ope"). `mood` (72): what it feels like to get their texts ("delighted by default, deadpan in the group chat, soft at goodnight").
8. **Group chat of the year** (`group`). The chat's name, size, and awards.
   - `awards`: `min(5, people in the chat)` of these five, each `["Name", "why"]` (why: 70), each to a different member of `group.members`: `funniest`, `clueless` (shown as "Hasn't got a clue"), `punching_bag`, `dictator`, `hater` (shown as "Biggest hater"). With fewer than five people, keep the awards that fit best. Judge from each member's `sample` and `said_about_them` first, the counts second (hahas got, questions asked, times named, texts telling people what to do), and put the evidence in the why. The owner can win one.
9. **Your blends are ready** (`blends`). A card per Blend to swipe through, the group chat of the year first, each with See our Blend; then Who else gets a blend, which the slide fills in.
   - For every key in `blends.featured`: a person gets `word` (one word, 16: the relationship in one word, something only the two of them would get), a group gets `tagline` (64), which reads "a group of x that does y". Each may add `line` (110), said by the owner to that friend in the first person, which closes a person's Blend.
