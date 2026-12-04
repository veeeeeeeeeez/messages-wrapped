# Writing the cards

`cards.json` is what you write; `finish.py` checks it and builds the app's data from it.

```json
{
  "owner": "Alex",
  "year": 2026,
  "people": { "Sam": "Sam Rivera", "Jo": "Jo Park" },
  "moods": { "hyped": 7.2, "sweet": 5.0 },
  "cards": [ ... ],
  "pairs": [ ... ]
}
```

`people` maps the short name you use on cards to the contact's name exactly as the analysis has it. Use first names on cards.

## Hard rules

They hold for everyone.

1. **Never surface a bad relationship.** Nothing about arguments, apologies, being ignored, who drifted away, who they text less than they used to, or who waits longest for a reply. If a stat only lands because it makes a friendship look strained, drop it.
2. **Family is left out.** No cards, quotes, tags, or buttons about parents, siblings, or relatives. The scripts already keep family threads out of the candidates; don't bring them back in.
3. **A partner is handled warmly.** Sweet and funny only. Nothing intimate, nothing from a fight, nothing sexual. If their biggest burst of the year is with their partner, you may say how many texts it was; don't quote it.
4. **Friends first, funny first.** Most cards should be about friends and group chats. Prefer the odd specific thing (a nickname, a word, a contact saved under a silly name) to a big number.
5. **Quote real texts exactly.** Every quoted text must appear in the messages word for word (straight or curly apostrophes both pass). `finish.py` rejects anything else. Never invent or tidy a quote.
6. **Read before you describe.** For a "remember when", read the excerpt and say only what it shows. If you can't tell what was going on, pick another moment.
7. **Nothing that could hurt if it were shared.** No slurs even when the person used them, no drugs, no health, no money amounts, no company secrets or deals, no gossip that names a third person unkindly.
8. **Name people.** "Sam waited" is better than "someone waited".
9. **Spread across the year.** "Remember when" moments come from different months and different people, not the most recent weeks.
10. **No "top text".** It's always yes, no, yeah. Skip it.

## Voice

Each `line` is one or two short sentences, lowercase, said to the person as "you". Dry, a little bit of a roast of them (never of the friend), with the real number in it. No em dashes, no "not X, it's Y", no hashtags, no emoji, no exclamation marks. Under 120 characters where you can.

Good: `you typed "howdy" 48 times and nobody said it back`
Good: `Jo has called you Captain 10 times and nobody has stopped her`
Bad: `Your communication style isn't just frequent, it's legendary!`

## Cards

Every card has a `kicker` (its small heading). Give it `"keep": true` to appear in every cut, or a group name `"g"` to be dealt in some cuts; cards that belong together (a quiz and the card it leads into) share one `g`. Use `g` names starting `when-` for "remember when" cards (two at most are dealt per cut). Colours are added for you.

Parts a card can use, top to bottom:

| Part | Shape | Shows |
| --- | --- | --- |
| `big`, `sub` | number or word; small line under it | A huge number that counts up, or a word with `"word": true`. Add `"small": true` for two names. |
| `rows` | `[["label", value, "tag"], ...]` | A ranked list. `"plain": true` makes it an unranked two-column list. Five rows at most. |
| `bars` | `[["label", percent, "quoted text"], ...]` | Bars with a quote under each. Six at most. |
| `bubbles` | `[["me" or "them" or "cap", "text"], ...]` | A short run of texts in order; `cap` is a time or "29 more". Five or six at most. |
| `quotes` | `[["text", "caption"], ...]` | Separate quoted texts; tapping one opens the texts around it. Three at most. Add a third item `"fact"` for a bubble that isn't a text (a contact's name). |
| `vs` | `[[n, "label"], [n, "label"]]` | Two numbers side by side. |
| `line`, `foot` | text | The line you write; a small note on where a number came from. |
| `said`, `guess` | `["me" or "them", "text"]`, `[["A","B","C","D"], indexOfAnswer]` | A quiz: with `big` as the answer's name and `"word": true`. |
| `actions` | `[["Button", ["Name"], "draft"], ...]` | Opens Messages to those people with the draft typed. Two at most. |
| `share` | `[["Name"], "draft"]` | "Share with Name": copies the card's picture and opens their thread. |
| `score` | `true` | On the personality card: how many quizzes they got. |

A card must fit a phone screen. As a guide: a `big` with a `line` and three bubbles fits; five rows with tags plus three quotes does not.

## The deck

Aim for about 26 cards: these kept in every cut, in this order, then 18 or more groups.

1. **Opener** (`keep`): `big` texts sent, `sub` "texts sent, to N people", one `quotes` text of theirs that makes the fun fact land, and a `line` turning their word count into a book they'd recognise from their own texts (look for a book, author, or show they mention; a 49,000-word novel is about 49,000 words). If nothing in their texts suggests one, compare to something universal and say the count.
2. **Your top people** (`keep`): `rows` of five with a tag for what each gets from them ("gets the hype", "strictly business"), from the moods and the one-word-per-friend words. Tags are fond.
3. **What they call you** (`keep`): from `what_they_call_me`. Keep real nicknames and misspellings; drop words that only happen to start the same way.
4. **Words only you say** (`keep`): from `words_only_i_say`, as "sent / received", with example quotes. Pick words with character.
5. **One word per friend** (`keep`): from `one_word_per_friend`, one word each for five friends, `"plain": true`.
6. **Your texting personality** (`keep`, `score: true`, near the end): a two or three word title as `big`, and `rows` of four traits drawn from cards they've just seen.

Groups to draw from, as the analysis supports them. Skip any that would be thin or would break a rule.

- **Moods**: `bars` from `moods.json`, upbeat moods only (never `upset`), each with one example text.
- **Potty mouth**: `rows` from `curses`, with who gets them, and two quotes that are funny, not angry.
- **"Coming"**: how long until "here", from `coming`; and a second card telling the longest wait as `bubbles`, only if its thread really is one long wait (read it).
- **Remember when**: one card per moment from `remember_when`, four to six of them across the year, each `big` texts in an hour, three or four `bubbles` from the excerpt, a `line` saying what was going on, and `share` when it was one or two friends.
- **Quizzes** (four or five): "Who texted you this?" from `hahas_given.texts`, and "Who did this text go to?" from a text only that friend would get. Wrong options are other friends. Put each before a card it relates to when you can.
- **Group chats, by name**: `rows` of the best-named ones, with their share of the talking.
- **Saved as**: from `contact_prefixes`, when a lot of contacts share a funny prefix.
- **You text these two the same way**: from `same_way`, with one text to each, and an action to put them in one chat.
- **These two should text**: a card `{"kicker": "These two should text", "pairs": true}` plus the top-level `pairs` list, four to six of `{ "names": ["A","B"], "why": "...", "said": ["text to A", "text to B"], "draft": "..." }`, from `pairs` (people who share no group chat). `why` finishes the sentence "..., and they share no group chat with you".
- **Double-text record**: from `double_text_record`, as `bubbles`, only if it's funny rather than needy.
- **Themes**: beer, coffee, the gym, "we should", from `themes`, when one has a good count and a good first text.
- **New this year**: from `new_this_year`, with each thread's first text.

Drafts in `actions`, `share`, and `pairs` are in the person's own texting voice: look at how their quoted texts read (capitals, length, slang) and match it. Short. No emoji unless they use them.
