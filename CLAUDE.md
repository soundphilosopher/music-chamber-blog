# Release review rulebook

This repo is Carsten's blog. He scaffolds each weekly `docs/posts/YYYY/MM/DD/releases.md`
himself — artist/title headings, a literal `tbd` body, a bare `::genre::` line per release.
The review job is filling both in. Reviews are written in German (the blog is for his
German-speaking friends); repo, code and album titles stay English.

Work in **chunks of 20 entries** per pass — commit/report at each chunk boundary rather than
attempting a whole week in one go.

## Week structure

A release week runs **Saturday → Friday**. The page is dated on its Friday.

- `## Friday` — released on the Friday the page is dated.
- `## Earlier the week` — released Saturday through Thursday before it.

Two listings of the same release are always an error, never a deliberate re-run:

- **Same page, both sections** → keep the `Earlier the week` entry, delete the `Friday` one.
  Move the written review over if only one copy has it.
- **Different weekly pages** → look up the real release date, keep the copy whose Sa–Fr week
  actually contains it. Bandcamp's date is the authority over Apple Music, aggregators, or a
  label page. Ask search questions neutrally — don't lead with a suspected answer.
- **Out of this week, fits the previous one** → if the verified date falls in the *immediately
  preceding* Sa–Fr week and the release isn't already listed on that week's page, move it there
  (into `Friday` or `Earlier the week` by its date, sorted by artist, review and `::genre::`
  carried over) instead of deleting it. If that page already lists it, delete this copy. Recheck
  the `<!-- more -->` marker on both pages. Dates further out than one week are still removed.

**Right week, wrong section** (not a duplicate): a release whose verified date is Saturday
through Thursday but that is listed under `Friday` moves to `Earlier the week`, sorted by
artist, review and `::genre::` carried over. The reverse (a Friday release under
`Earlier the week`) moves to `Friday`. Recheck `<!-- more -->` if the top three Friday entries change.

Each section sorts by **artist only**, case-insensitively. Accent/non-Latin ordering is
genuinely inconsistent in the existing data (sometimes codepoint order, sometimes accent-
stripped) — never mass re-sort a file to "fix" it; flag a violation only if it holds under
both conventions, and ask before touching accent-based ordering.

`<!-- more -->` always sits right after the **third entry** of the `Friday` section, after
its `::genre::` line. It moves whenever the top three Friday entries change — recheck and
reposition it after any add/delete/reorder near the top.

## Verification — do this for every entry, every pass

**Look every release up before writing or re-writing it.** One search per entry: band, album
title, year. Bandcamp's own tag list beats a review outlet's paraphrase when both exist.
Inferring genre from the artist/title name alone is wrong most of the time — a name that
reads as one genre is often another entirely.

**Verification isn't one-and-done.** Re-check entries you've already reviewed when you pass
back through a week, not just new ones — the goal is the list getting more correct over
time, not just staying correct once. A single flagged entry has previously led to a full
re-audit that found several wrong facts, so treat "already reviewed" as a starting point,
not a guarantee.

**Look for reviews, too.** Besides the Bandcamp lookup and the release search, run a search
for reviews of the release (`"artist" "title" review`) for every entry whose genre, format
(EP/LP), date, label or credits are thin or uncertain — that is the step Carsten does by hand
on the "please check" items. Read the actual review pages (WebFetch) rather than snippets and
use them for genre, line-up, producers, per-track facts and release-date/format confirmation.
Don't skip his manual check because of it; it just shrinks the "please check" list.

When a source genuinely can't be found (roughly 1 entry in 9), atmosphere-only writing is
the fallback — but say so explicitly and list those entries; the tags there are guesses.

**"Nothing found" needs more than a search-engine summary before it justifies removal.**
General web search summaries miss real Bandcamp releases surprisingly often — a full re-audit
once found 9 entries wrongly removed as "unverifiable" in a single week, all of them real
releases that a direct Bandcamp fetch caught immediately. Before cutting an entry under
deletion criterion 2 below, try the artist's own Bandcamp handle directly
(`artistname.bandcamp.com/music`, then the specific album page) rather than trusting a search
summary alone. The bare name is often the wrong act or empty: real handles frequently carry a
suffix (`kanaanband`, `humantargethc`, `hexiconmetal`, `fugitofficial`), so search
"artist title bandcamp" for the actual handle instead of only guessing. If any source names a
label, check the **label's** Bandcamp page too — small releases (hardcore demos especially) are
often uploaded only there, under titles like `DBNO-30: Artist - Demo`. For metal-genre-sounding
names, also check Metal Archives (`site:metal-archives.com` in search — direct fetches of that
domain get blocked).

## What belongs on the list

Only **new EPs and LPs**. Singles, reissues and compilations don't belong here. **Demos count
as EPs** (`Demo`, `Demo 2026` and the like are listed routinely in earlier weeks) —
don't remove one for being a demo.

- Remove an entry only when you're **certain** it's a single — confirm via Bandcamp/label
  format info, don't guess from track count alone (a 2-track release can still be an EP).
- When genuinely unsure, leave it and flag it rather than removing it.
- **Only new music.** Reissues, remasters, anniversary editions, deluxe/extended/expanded editions of known EPs/LPs,
  and compilations/collections of already-released material (e.g. two old EPs bundled onto one release) are removed like
  singles. A new vinyl/CD edition of a record that is already out digitally is a reissue.
  The same goes for revised, re-arranged, re-recorded or re-orchestrated versions of known
  material ("revised" is the tell): different instrumentation or presentation, but old music.
- **Live albums:** a live recording of already-known songs is a reissue in disguise and is
  treated as one. But much improvised material (prog, jazz fusion, jazz) is played live —
  in a studio or in front of an audience — and is genuinely new. So when it isn't clear
  whether a "live" release is a live take on known songs or new/improvised music, **don't
  decide yourself**: keep it, and list all such entries together at the end of the batch
  report for Carsten to decide.

Combined with the existing deletion rules, an entry gets removed (no need to ask) when any
of these hold:

1. Verified date falls outside the page's Sa–Fr window (and can't be moved to the previous
   week under the rule in *Week structure*).
2. Nothing can be found about it at all.
3. No source states a genre for it.
4. It's clearly a single, not an EP/LP.
5. It's clearly a reissue or compilation of already-released material.

Deleting inside the first three Friday entries moves the excerpt marker — recheck it.
Deleting the only entry using a genre token also removes that token from `genres/index.html`
— expected, verify with a build rather than assuming.

**Exception:** bare `::genre::` placeholders on an *unreviewed* page are Carsten's own
scaffolding, not reviewed entries — never sweep those up under these rules.

## Genre tags

`::genre::` takes lowercase, comma-separated shorthand (`osdm`, `atmo black metal`, `prog`,
`melo`, `d&b`); `scripts/utils/genres.py` expands and capitalises it.

- Reuse a token already used in earlier weeks over inventing a new one.
- No bare umbrella terms — `jazz`, `pop`, `folk`, `rock`, `metal`, `experimental`,
  `singer-songwriter`, `acoustic`, `dance`, `fusion`, `hardcore`, `crossover` don't exist as
  standalone tags; use the specific member (`chamber jazz`, `hardcore punk`, `jazz fusion`).
  `ambient`, `blues`, `noise`, `soul`, `funk`, `drone`, `house`, `techno`, `instrumental`,
  `improvisation` are real tags and stay as-is.
- Before merging a rare tag into a bigger one, check the German prose directly above it —
  if the prose names the specific genre, the tag stays. Rare is not removable on its own;
  a handful of real canonical genres (`ska`, `flamenco`, `ethio jazz`, `rock in opposition`,
  `rabm`) are permanently rare.
- Every `*tronica` genre stands on its own — never fold into a neighbour.
- `instrumental` means **no voice anywhere on the album**: main vocals, guest vocals and spoken
  word (its own genre, `spoken words`) all rule it out. Interludes and purely synthesised or
  sampled voices don't count as vocals. Add it only when a source confirms it (track credits,
  Bandcamp tags, a review) — never infer it from a genre or an artist's other records.
  Append it last, and name it in bold in the prose like any other genre.
  **Exception:** if the release is purely `electronica` or an `*electronica` sub-genre, leave it
  off — that family is instrumental by default, so the tag adds nothing.
- `improvisation` only when a source describes the music itself as improvised (free
  improvisation, improvised live set, recorded in real time). "Improvisational moments" in a
  composed record, or a studio-constructed piece, don't qualify. Same placement as above.
- Batch-check new tokens through `normalize_genre_names` (`scripts/utils/genres.py`) before
  finishing a pass — plain `.capitalize()` mangles acronyms and hyphenated names.

Trailing `*`/`**` on a heading marks a top pick for the monthly recap — preserve exactly.

## Style

Genre names in **bold** inside prose, referenced artists in *italics*. Match the voice of
neighbouring weeks rather than inventing one.

**Tone (from 2026-10-09 on): fun to read, not a spec sheet.** Write reviews loose and
playful, lead with the most interesting fact or twist instead of a fixed "Das Album der
Band aus X, erschienen bei Y" opener, and let the voice vary from entry to entry. Short
jokes and a closing one-liner are welcome. **Nothing factual may be lost for it:** label,
genre names, track titles, guests, producers, dates and anything else the older formal
reviews carried still go in. Colour is style only — never invent a fact, image or anecdote
to be funny. Keep it tactful on loss, illness and death: on heavy themes (grief, loss,
illness, trauma) keep the facts the artist or press have stated, leave out the jokes, let
the closing line be calm and let any lightness come from the music, not from the subject.

**More organic still (from 2026-10-30 batch 3 on):** leave out the release formats
(vinyl, CD, cassette, digipak, colour editions) and don't name Bandcamp, Metal Kingdom,
review sites or blogs in the prose ("laut …", "Bandcamp führt außerdem … als Tags") —
fold the information in as plain fact instead. Thin-source caveats (press-only, no
tracklist, guessed tag, unclear EP/LP) belong in the chat report only. Labels, studios and
the artists' own words stay.

**No gaps in the prose (from 2026-11-14 on):** never mention missing information in a
review — no "mehr lag mir nicht vor", "die Besetzung lag mir nicht vor", "Credits sind
nicht bekannt" or similar. It breaks the reading flow; a short review simply ends with what
is known. Gaps and thin sources go into the batch report as before. When a release is thin,
also search for interviews with the band/artist — they often carry the background a short
review needs.

## Sketchy check (from 2026-11-27 on)

While verifying each release, also check for **sketchy** connections: any indication or
tolerance of nationalism, racism, antisemitism, traditionalism, conservatism, misogyny or
right-wing ideology — in lyrics and track titles, band statements, labels, distributors, and
members (including their other bands). Look hardest at **black metal, streetpunk/Oi,
country/folk, neofolk and folk metal**, but no genre is exempt.

- Report hits in every chunk report under a **Sketchy** heading: what was found, where, and
  how strong it is (concrete statement/association vs. "unclear, worth a look").
- Also name what was checked and came up clean, briefly, so Carsten sees the check happened.
- Don't remove or rewrite an entry over it — the call is Carsten's. Keep it out of the
  review prose.
- Non-ideological baggage that surfaces along the way (e.g. criminal convictions) may be
  mentioned in the report, clearly marked as not ideology.

## Working alongside Carsten

He keeps the current `releases.md` open and trims entries live while a session runs — a
shrinking entry count mid-task is him curating, not data loss or a script bug. Don't
enumerate his deletions back to him, don't ask if one was intentional, don't restore
anything he removed. Re-read the file before each new chunk rather than trusting an earlier
count.

## Build & commit

Verify with `uv run properdocs` (bandcamp:false first) before committing anything that
touches genre tokens or file structure.

Commit and push straight to `main` — no feature branches, this is a single-author repo.
Only commit when asked. Short, lowercase commit subjects, detail in the body.
