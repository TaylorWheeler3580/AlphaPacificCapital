# Alpha Pacific Capital — Media Performance Dashboard

Single-file dashboard for three Las Vegas apartment communities, built from the
pulseMax report covering **19 August – 31 October 2026**.

- **Camino Al Norte** — caminoalnorteapts.com
- **The Onyx** — theonyxapartments.com
- **Elysian at St. Rose** — elysianatstrose.com

Open `index.html` in a browser. No build step, no server, no dependencies.

## Rebuilding

Drop the new files in `source-reports/` and run one thing:

```bash
python3 update.py        # installs deps if needed, then runs all four parsers
```

Or double-click `Update dashboard.bat` (Windows) / `Update dashboard.command`
(macOS). That is the path written up for Bree-Anna at Alpha Pacific.

The steps underneath, if one needs running alone:

```bash
python3 scripts/parse.py           # deck -> data/model.json
python3 scripts/parse_keywords.py  # Google Ads exports -> data/keywords.json
python3 scripts/parse_leads.py     # Meta lead workbook -> data/leads.json
python3 scripts/build.py           # template + data -> index.html
python3 scripts/build.py --public  # same page, roster removed -> index-public.html
```

Edit `scripts/template.html`, never `index.html` — the latter is generated.

### Nothing is date-coded any more

The flight range used to be hardcoded in two places — `period`/`period_end` in
`parse.py` and a `PERIODS` array in `template.html`, with a hand-counted day
total per month. Both are now derived: `parse.py` finds the `08/19/2026-10/21/2026`
range printed on nearly every slide, takes the most frequent one, and emits the
month tabs (label, span, day count, clamped to the flight at both ends) into
`model.json`. The template reads `D.periods`. A November report grows a November
tab on its own; a flight crossing New Year is handled too.

Both parsers also take the **newest** matching file in `source-reports/`
regardless of name, so the deck and the lead export can be saved under whatever
the platforms call them.

## How properties are separated

The report is organised by channel, not by property. Property names appear inside
campaign, ad-group and creative strings, so attribution matches on those:

| Tactic | Attribution source |
|---|---|
| Display (geofencing) | campaign name — `..._The Onyx Apartments_GFT` |
| Display creative | file name — `The Onyx CR31328.gif` |
| Social (Meta) | campaign name — Onyx only; the other two aren't running Meta |
| SEM | campaign name — `..._Elysian at St. Rose_SEM-SEARCH` |

Anything without a property in its name stays at account level and is labelled as
such, rather than split by guesswork.

## Two builds, and why

`index.html` carries the Meta lead roster: 152 names, email addresses and phone
numbers belonging to people who enquired about an apartment. It is the working
copy for the leasing team.

`scripts/build.py --public` writes `index-public.html`, identical but with every lead
row dropped — the Leads panel keeps its counts and says the roster was held back.
Use that for anything shared outside the leasing team, and for GitHub Pages.

Two further things are stripped from **both** builds by `build.py`:

- the CallRail log — caller names, phone numbers and recording URLs, parsed into
  `data/model.json` but never inlined, since the call panel was removed
- nothing else; everything else on the page is aggregate

`data/model.json` and `data/leads.json` are both gitignored. If the repository is
public, only `index-public.html` belongs in it.

## The lead workbook has four different column layouts

`scripts/parse_leads.py` reads columns A–E across three sheets. The layout varies
both between sheets and within one sheet:

The October export is uniform — `Date / First / Last / Email / Phone` on all
three sheets. The September one was not, and the parser is built for that:

| Sheet | Layout | Rows |
|---|---|---|
| Onyx (Sep export) | Date / First / Last / Email / Phone | 36 |
| Onyx (Sep export) | Date / fb\|ig / First / Last / Email / Phone | 107 |
| Camino (Sep export) | Date / fb\|ig / First / Last / Email — **no phone column** | 3 |

Reading by position puts `fb` in the first-name column, and on the Camino form
that has no phone column it prints "Just me" as a phone number. So the parser
finds the email cell, reads the names back from it, and accepts the following
cell as a phone only if it parses as one. One Onyx number was stored by Excel as
a float (`7024703217.0`), where a naive digit strip turns the trailing `.0` into
an eleventh digit — numeric cells are coerced to int first.

Sheet names are matched by regex, not exact title: "Camino" became "Camino Al
Norte" between exports.

A shape check prints on every run — malformed rows must be zero.

The platform column is captured where present (74 Facebook, 36 Instagram) but not
displayed, since only A–E were asked for.

**The export and the report do not cover the same window**, and the gap differs
by property:

| | Export | Meta reports | |
|---|---|---|---|
| The Onyx | 143 (Aug 25 – Sep 30) | 155 | 12 missing |
| Camino Al Norte | 13 (Oct 8 – 21) | 12 | 1 extra |
| Elysian at St. Rose | 9 (Oct 8 – 20) | 17 | 8 missing |

The export refreshed on 21 October now covers the same window as the report, and
the layout is uniform across all three sheets — the platform column that shifted
107 Onyx rows is gone, so every row is `Date / First / Last / Email / Phone`. The
parser still locates fields by the email cell rather than by position, because
the layout has changed twice already.

A gap remains, and it is a real one rather than a window mismatch:

| | Export | Meta reports | Missing |
|---|---|---|---|
| The Onyx | 150 | 162 | 12 |
| Elysian at St. Rose | 9 | 17 | 8 |
| Camino Al Norte | 13 | 12 | −1 (one extra) |
| **Total** | **172** | **191** | **19** |

Spread evenly across months (4 in August, 9 in September, 7 in October), which
points to submissions that never reach the CRM rather than a cut-off date. Worth
asking the Meta side. Nine Onyx rows repeat an email address, so 172 submissions
are 163 distinct people. The
Leads panel shows both figures side by side wherever the deck reports at that
scope, and offers no comparison for a single property in a single month, because
the deck does not report that. Seven Onyx rows repeat an email address, so 152
submissions are 145 distinct people.

## Data notes

**"Search & Intent Media" is skipped.** It repeats the SEM section verbatim —
identical impressions, clicks and conversions — so counting it would double SEM.

## Periods

The deck carries a **Monthly Performance** table for each tactic, and those tables
are the only month split in the report. They are account level: no tactic breaks a
month out by property. They reconcile exactly to the flight totals —
Display 40,911 + 120,533 + 41,770 = 203,214; Social 10,736 + 34,135 + 31,782 = 76,653;
SEM 8,926 + 20,378 + 5,285 = 34,589. The parser asserts this every run.

So on **All three** the period pills are exact, and on a property tab they are not:
Delivery and Tactics fall back to the full flight and the page says so. The one
exception is the Leads panel, where dates come from the Meta export and the month
really is that property's.

**Meta used to be the exception and no longer is.** Until 5 October it ran a single
campaign, for The Onyx, so its monthly figures were that property's in full. Camino
Al Norte launched 5 October and Elysian 6 October, so the monthly Social table now
mixes all three and that shortcut has been removed from the template.

The months are 13, 30 and 21 days long, so the totals are not comparable on their
own. The impressions tile shows a per-day rate and a per-day change against the
month before.

**September was restated.** The previous deck, cut at 29 September, reported
116,509 Display and 33,292 Social impressions for the month; this one reports
120,533 and 34,135. One extra day plus pulseMax finalising the numbers.

Everything below Tactics — campaigns, creative, ad groups, keywords, fences, zips,
geography — is flight level in the source and carries a **Full flight** chip when a
month is selected.

## October pacing

Every tactic fell sharply in the first eight days of October, on a per-day basis:

| Tactic | Sep / day | Oct / day | Change |
|---|---|---|---|
| Display | 4,018 | 1,045 | −74% |
| Social | 1,138 | 580 | −49% |
| SEM | 679 | 144 | −79% |

Search also recorded no conversions at all in October, against 13 in September.
Eight days is a short window and the last days of a pulseMax pull can still be
settling, so this is flagged in the dashboard rather than interpreted. Worth
checking budget pacing before reading it as a performance drop.

## SEM is attributed at campaign level

Earlier builds summed the deck's **Ad Group Performance** table. That table prints
only the top five ad groups — 27,044 of 29,046 impressions — and understated every
property, Elysian worst of all (1 conversion instead of 5). The **Campaign
Performance** table has one campaign per property and reconciles exactly
(14,081 + 8,111 + 6,854 = 29,046; conversions 3 + 2 + 5 = 10), so that is the
attribution source. Ad groups are still parsed and shown as detail.

**Keywords come from Google Ads exports, not the deck.** `scripts/parse_keywords.py`
reads the three tab-separated exports in `source-reports/keyword-exports/` and attributes
every keyword by its ad group name, which carries the property. Column sets differ between
files (the Onyx export has an extra Currency code column), so fields are looked up by
header name rather than position.

**The keyword export is older than the deck.** The exports on file cover the opening
flight and account for 15,935 of the 29,046 search impressions in this report — about
55%. The Search panel's four headline figures come from the deck, and a banner states
the coverage. The banner is computed from the ratio, so it disappears on its own once a
refreshed export lands above 90%. No date is printed: the export window starts before
launch and printing it would imply a discrepancy that doesn't exist.

**Quality Score is parsed but not shown.** Too many keywords have none for the column to
be worth its width.

**Cost is parsed but not displayed**, matching the Platte Valley dashboard. Restoring it
is a template change only.

**Zip-code performance is new in this deck** and account level, like the rest of
geography. Only the top five zips are printed.

**Geography and target fences are account level.** The report doesn't break them out
by property, so those panels show the same figures on every tab and say so.

**Call tracking is parsed but not displayed.** `scripts/parse.py` still extracts the call
log, recordings and platform summaries into `data/model.json`; the panel was removed at
the client's request. Restoring it is a template change only, no re-parse needed.

**Foot traffic has started registering.** Six visits are now matched to the property
addresses — 3 Onyx, 2 Camino Al Norte, 1 Elysian — all view-through rather than
click-through, and all in September. Attribution lags delivery, so the figure keeps
moving after a report is cut.

**Every search conversion so far is a phone call.** The deck's conversion-action table
splits the ten into First Time Phone Call (6), Calls from ads (5) and Repeat Phone Call
(4); those overlap, which is why they sum past ten. No form fills or site actions have
been tracked against search.

**Age breakdown is deliberately excluded.** Housing is a Fair Housing sensitive
category, so the Meta age table is parsed out rather than displayed. Gender is still
shown — say the word if that should come out too.

**Meta is Onyx only.** The other two properties show no Social row because none ran,
not because data is missing.

## The keyword panel was silently empty

`parse_keywords.py` pointed at `build/csv`, a folder from an earlier layout that
no longer exists, and globbed `alpha_*_kws.tsv` while Google Ads saves the search
keyword report as `.txt` in UTF-16. Two misses in the same line, so it wrote an
empty `{}` without complaining and the keyword panel rendered blank. It now reads
`source-reports/keyword-exports/`, accepts `.tsv`/`.txt`/`.csv`, and tries
UTF-16 then UTF-8 before giving up with the file name in the message.

The exports on hand cover **13 August – 9 September 2026**, not the flight, which
is why the panel carries no period label.

## The lead export is cut at the report's end date

The Meta export runs to whenever it was downloaded; the media report ends earlier.
Left alone, the roster covers a longer stretch than every other number on the page.

`parse_leads.py` now reads `periodEnd` out of `data/model.json` (so `parse.py` must
run first, which `update.py` does) and drops rows dated after it, carrying the count
through as `heldBack` per property. The Leads panel shows it as a "Held back" tile
beside the export count, naming the cut-off date, so the page does not look short
against the raw spreadsheet.

The 9 November export held back 19 rows: Onyx 4, Camino 10, Elysian 5.

### Reconciliation, 19 Aug – 31 Oct

Monthly tables sum to the flight total on all three channels, and the per-property
attribution sums to the same figures:

| Channel | Aug | Sep | Oct | Sum | Flight total |
|---|---|---|---|---|---|
| Social | 10,736 | 34,135 | 52,813 | 97,684 | 97,684 |
| Display | 40,911 | 120,533 | 72,392 | 233,836 | 233,836 |
| SEM | 8,926 | 20,378 | 8,982 | 38,286 | 38,286 |

October also cross-checks against the October-only deck Lumina produced separately
(kept at `source-reports/_other-periods/`), which reports exactly 52,813 / 72,392 /
8,982 for the month. Two independently generated decks agreeing to the impression is
the strongest check available here.

Leads: 209 in the export against 229 Meta reports, a gap of 20 that is now purely a
delivery gap rather than a date mismatch, since both cover 19 Aug – 31 Oct. Elysian
is worst at 8 of 33 missing, Onyx 12 of 173, Camino matched.

## Audience panel (gender)

Meta reports gender for the buy as a whole, for the whole flight — not per
property, not per month — so the panel always shows flight figures and labels
itself that way. It sits as its own section rather than inside the Social
drawer, where it was previously two clicks deep and effectively invisible.

**Age is deliberately not parsed and not shown.** Housing is a Fair Housing
sensitive category; an age table on a client-facing dashboard invites exactly
the targeting decision that is prohibited. Gender is shown because the client
asked for it, with an on-page note that it describes delivery rather than a
targeting setting — Meta's Special Ad Category removes age, gender and ZIP-code
targeting for US housing, so the split is an auction outcome, not a lever.

Colours are `#0893A8` teal and `#7E3F8F` plum, chosen to clear the palette
checks (lightness band, chroma floor, CVD separation, normal-vision floor,
contrast) against the white panel surface, and to avoid two traps: pink/blue
gender coding, and the hues this page already spends on tactics.

Reading, 19 Aug – 31 Oct: women take 53.8% of delivery and click more often
(2.55% vs 2.00%); men who click submit the form more often (11.7% vs 9.0%).
Net lead rate is 2.30 per thousand impressions for women against 2.34 for men —
the same number for practical purposes.

## Two bugs fixed in this pass

- **"10-2026" in the Social "By month" table.** The month label was a chain of
  `.replace("08-","Aug ")` calls with one entry per month anyone had got round
  to adding, so any newer month printed its raw key. Replaced with a formatter
  that works for any month.
- **The page scrolled sideways on a phone.** Wide data tables pushed the whole
  document instead of scrolling inside their panel. `tbl()` now wraps each table
  in a `.dt-wrap` scroll container. Verified no horizontal page overflow at 390,
  768 and 1440px.

## Single-month decks: per-property month detail

The flight deck's Monthly Performance tables are **account level** — no tactic in
a pulseMax/Lumina deck breaks a month out by property. When Lumina also produces
a deck for one month on its own, that deck's flight-level figures *are* that
month's figures, per property.

`scripts/merge_months.py` runs the same parser over every extra deck in
`source-reports/` (plus `_other-periods/` and `_month-decks/`), and for any deck
covering exactly one calendar month inside the flight, attaches the result as
`properties[X].months[<key>]`. `update.py` runs it between `parse.py` and
`build.py`.

**It refuses a deck that disagrees.** A month deck is attached only if its
account totals match the flight deck's monthly row for that month, to the
impression. Two decks that disagree mean one is wrong, and silently showing
either would be worse than showing neither — the mismatch is printed and the
deck is skipped. Verified by deliberately perturbing a monthly figure: the merge
correctly refused with `Social 52,813 vs 99,999`.

On the page, `PP(pk)` returns the flight record or that month's stand-in, so
channels, campaigns, creative, ad groups and keywords all follow the selected
month. `monthScope()` reports `detail:true` and the amber "account level only"
banner is replaced by a green one naming the property. Months with no such deck
behave exactly as before.

October, folded in from the October-only deck: Camino 47,158 impressions, Onyx
45,068, Elysian 41,961 — summing to 134,187, which is the account monthly total
to the impression.

To add a month: drop the single-month deck in `source-reports/` beside the
flight deck. Nothing else.

## Aug 19 – Nov 30 build (2 Dec 2026)

Four month tabs plus full flight. October and November both carry per-property
detail from single-month decks; August and September remain account level.

Reconciliation — monthly tables sum to the flight total on every channel, and
each folded-in month's per-property figures sum to the account monthly row:

| Channel | Aug | Sep | Oct | Nov | Sum | Flight |
|---|---|---|---|---|---|---|
| Social | 10,736 | 34,135 | 52,813 | 51,698 | 149,382 | 149,382 |
| Display | 40,911 | 120,533 | 72,392 | 83,418 | 317,254 | 317,254 |
| SEM | 8,926 | 20,378 | 8,982 | 10,498 | 48,784 | 48,784 |

Leads: 276 in the export (Onyx 179, Camino 43, Elysian 54) against 297 Meta
reports. 5 December rows held back by the Nov 30 cut-off.

### Three more bugs fixed

- **`deck_file()` picked the newest .pptx.** With a flight deck and a
  single-month deck both in `source-reports/`, the month deck is usually newer,
  so the whole dashboard would have silently collapsed to that one month. It now
  picks the deck with the **widest** date range and prints which one it chose.
  `read_slides(f)` was split out of `slides()` so any deck can be measured.
- **The per-day change compared different scopes.** `t` is a single property's
  month when a month deck is folded in, but the previous month always came from
  `monthChan()`, which is account level. Elysian's November read
  "▼ 63% a day vs Oct" when delivery had actually risen 18%. A property is now
  compared only against its own previous month, and where that month has no
  per-property detail no comparison is shown rather than a wrong one.
- **The green banner crashed on "All three"**, assuming a single property name.
