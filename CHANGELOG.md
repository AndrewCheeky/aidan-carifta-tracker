## 2026-12-27 · Rivals are ranked only if they are on the ASAJ master list
- The names in the ASAJ General Rankings (29 Sep 2026) are now the master list of known ASAJ swimmers (data/asaj_master_names.csv, 284 names). Only swimmers on that list are ranked. A person can add confirmed swimmers in data/asaj_master_confirmed.csv.
- Swimmers not on the list are held as unverified. Those who are faster than Aidan in an event are listed in data.json (unverified_faster_than_aidan) so they can be confirmed: Deshong (BSSS) and Ledgister (UNAAS).
- Age grouping still follows the oldest age printed in 2026.
- Effect on Aidan: 50 Fly 1st (Whilby 28.16 is the closest challenger), 100 Fly 2nd, 100 Breast 2nd, 200 IM 3rd, 50 Free 3rd, 200 Fly 3rd, 200 Breast 3rd, 400 IM 3rd. The field sizes shrink because many Jamaican swimmers are not in the top-10 list; none of them is faster than Aidan.

## 2026-12-27 · Non-Jamaican clubs are no longer ranked, and the 2027 group follows each swimmer's oldest 2026 age
- Swimmers from BSSS (not a Jamaican team) are left out of every ranking and rival list. The list is in data/ineligible_clubs.json so more clubs can be added.
- A swimmer who was printed at 13 early in 2026 and 14 later (for example Rochlani) is now treated as a 14, so he moves to 15-17 in 2027 and is not counted.
- Effect on Aidan: 50 Fly 2nd to 1st; 100 Breast 3rd to 2nd; 100 Fly 4th to 3rd; 200 IM 4th to 3rd; 100 Back 5th to 4th; 50 Free 4th to 3rd; 200 Breast 4th to 3rd (0.03s behind Jonas for 2nd). 400 IM, 200 Fly and 800 Free are unchanged.

## 2026-12-27 · Calculated intelligence uses the 2027 group
- Leader, second place and rank in the event cards now compare Aidan with the 2027 13–14 group (swimmers printed at 12 or 13 in 2026). Swimmers printed at 14, such as Rochlani, Sobers, Gordon and French, move up to 15–17 and are no longer counted; Ledgister and Wan (12) are.
- The dated 29 Sep ASAJ ranking snapshot is unchanged, because it is the official 13–14 list as published.

## 2026-12-27 · Official Christmas Open results loaded
- Added the official ASAJ results PDF for the 2026 Christmas Open (17–20 Dec) and loaded every individual boys' and girls' swim (3,289 rows, finals and prelims) plus Aidan's 11 swims. Rows were cross-checked against the raw Hy-Tek export, which also gave the exact race day for each event, so these rows are dated by day instead of as a meet range.
- Rivals ladders now include Kione Deshong, Noah Parker, Keniel Ledgister, William Wan and the rest of the field. Aidan is top two in one event (50 Fly, 0.04s ahead of Ledgister, who moves up from 12) instead of seven; 400 IM, 100 Fly, 200 IM and 200 Fly are now "close" rather than "safe".
- Aidan's exact swim dates and splits are in `data/christmas_open_results/aidan_swims.csv`.
- A meet with several exact race days is no longer reported as a date conflict (a multi-day range still is).

## 2026-12-17 · Margin bars in the Christmas Open panel
- Christmas Open panel: each entered event now shows its Rivals safety-margin (or closeness-to-2nd) bar for quick viewing.

## 2026-12-17 · Rivals: duplicate swimmer fixed, Christmas Open links
- Rivals: a swimmer listed with and without a middle initial in different PDFs (for example "Whilby, Dominic" and "Whilby, Dominic Z") was counted twice in the 100 Fly ladder. Competitors are now matched on last name and first name, so each swimmer appears once. The 100 Fly field goes from 17 to 16.
- Christmas Open panel: each entered event now links to its Rivals card.

## 2026-12-16 · Christmas Open seeds
- Rivals: added a Christmas Open panel (17–20 Dec 2026, National Aquatic Centre) from the posted ASAJ psych sheet. It shows Aidan's six entries, his seed rank among listed 13–14s and in the 2027 group, and who is seeded faster. Seeds are undated, so they are provisional and do not count toward qualifying rankings.
- Not entered: 50 Fly, 100 Back, 100 Free and 200 Breast.
- Kione Deshong (13, Black Sands) is seeded in the top two of several events but has no results in the imported ASAJ data, so he is not in the Rivals ladders yet.

## 2026-12-03 · Rivals use the CARIFTA 2027 age groups
- Rivals: ASAJ and CARIFTA add one year to every swimmer on 1 January, so the rival field now counts swimmers listed as 12 or 13 in 2026 results (they are 13–14 in 2027). Swimmers listed as 14 move up to 15–17 and no longer count. Top-two events go from 5 to 7; the closest chase is the 100 Back (1.66s). September ranking-sheet 2nd/3rd times still include 14-year-olds and remain provisional.

## 2026-11-27 · Walter Lowi meet date corrected
- Meets: 2026 ASAJ Walter Lowi Memorial Sprint Classic moved from 14-15 Nov to Sat 28 Nov 2026 (ASAJ homepage and event page); link now points at the meet's own ASAJ page. Fixes the "Next meet" panel, which was skipping a meet happening the next day.

## 2026-12-02
- Added the official 2026 Walter Lowi Memorial Sprint Classic results (28 Nov 2026, ASAJ results PDF): Aidan's 50 Fly 28.01 (2nd), 100 Fly 1:04.23 (2nd), 100 Breast 1:16.86 (4th) and 50 Free 27.32 (4th), plus the Boys 13-14 and other gendered rival results from the same PDF. The PDF layout is two-column, so rows were read by page and checked against the finisher counts; the extract scripts now keep rows from PDFs that are in docs/asaj-pdfs but not in sources/.
- Profile: 100 Fly best 1:04.23 (progression -8.19s) and 2026 50 Free 27.32 (-32.37s since 2017).

## 2026-11-29
- Profile: added club coach Wendy Lee (Tornadoes) and school coach Gillian Millwood (Campion College) to the Connect section.

## 2026-11-29
- Profile: added the 2025 Goodwill boys 11-12 free relay bronze (1:54.77 SCM, Meet Mobile, not ASAJ-verified); 2023 Goodwill (Jamaica, boys 9-10) relays from Meet Mobile: gold 200 free relay, silver 400 medley relay, bronze 400 free relay. Goodwill medals now 7 (2 gold, 1 silver, 4 bronze); not ASAJ-verified.

## 2026-11-29
- Aidan's profile is now the site's home page. The tracker moved to `tracker.html`; old tracker links with a tab or `?admin` forward there, and `profile.html` redirects home.

## 2026-11-17 · "In His Own Words" section
- Profile page: new "In His Own Words" section with Aidan's answers on how he started, the hardest part of swimming, and life outside the pool (lightly tidied for spelling). The school/training and representing-Jamaica cards are parked in an HTML comment until he answers; the test now fails if any unfilled placeholder is visible.

## 2026-11-17 · Profile lists shortened
- Profile page: performance table now shows his top three events (100 Fly, 200 Fly, 200 IM); the 50 Free progression shows 2017, 2022 and 2026 (full history remains on SwimCloud).

## 2026-11-17 · Profile typeface restored, Campion College
- Profile page: restored the original Big Shoulders Display headings and JetBrains Mono numerals (Poppins reverted); black/green/gold palette, flag bar and section lines kept.
- Profile hero line now reads "Team Jamaica | Tornadoes Swim Club | Campion College".

## 2026-11-17 · Profile typeface
- Profile page: headings switched from Big Shoulders Display (condensed, all caps) to Poppins in sentence case for a modern, polished look; sizes and line heights retuned. Body (Inter) and numerals (JetBrains Mono) unchanged.
- Profile page: recoloured from navy/teal to the Jamaican flag palette (black backgrounds, green accents, gold highlights); top flag bar reordered to black, green, gold with a thin matching line between sections; numerals and labels now use Poppins (JetBrains Mono removed).

## 2026-11-17 · Profile 50 Free history complete
- Profile "Since 2017": added 2021-2024 season bests (39.73, 36.27, 32.54, 30.88) from SwimCloud meet lists; chart now covers every season 2017-2026. SwimCloud-sourced, not ASAJ-verified.

## 2026-11-17 · Profile history from SwimCloud
- Profile page: added a "Since 2017" section (50 Free long-course progression 2017-2026 and Tornadoes age-group ranking by year), sourced from SwimCloud and labelled not ASAJ-verified.
- Profile page: corrected 100 Fly (1:05.00) and 200 IM (2:31.06) to the tracker's ASAJ-verified times; added 100 Free, 200 Breast, 200 Fly and 400 IM; 100 Fly progression is now long course to long course; Goodwill 2025 medal times labelled SCM.
- Profile nav: added "Since 2017"; menu collapses below 1000px.

## 2026-11-17 · Profile page
- Added profile.html (profile and achievements showcase) and images/profile/ photos; "Profile & achievements" link added to the tracker dropdown menu as a normal link, not a tab.
- build.py now publishes profile.html and images/profile/ into docs/ (GitHub Pages serves only docs/).
- Removed leftover data/coach_notes.json, docs/coach_notes.json and docs/legacy.html so the existing "no notes or public legacy page" test passes.
- Added tests/test_profile_page.py.

## Achievements update (5 November 2026)
- Added Today achievements: verified PB milestones, qualifying CARIFTA B milestones, calculated top-two milestones, and a source-linked timeline.
- Added copyable milestone summaries without user-entered text.
- Added a brief one-time notice for newly imported achievements after the first visit; respects reduced-motion settings.
- Updated existing Today diagram test to account for the new achievements panel inserted before it.

## 2026-11-05 · Classification summary
- Added separate USA Swimming motivational-level and CARIFTA eligible-standard totals to Today → Secured. Counts are derived from verified LCM results and linked to their evidence.
- CARIFTA A/B totals use eligible-period swims, not all-date PBs; USA counts reflect highest achieved level per event.

## Round 2 · 2026-11-05
- Removed Meet Plan, editable coach notes, print sheet and public legacy analytics.
- Added qualifying-period calculated ranking and separate eligible vs overall PB.
- Added Secured, Needs a fresh swim, Focus, Season progress and meet targets on Today.
- Added mobile event filters and collapsed evidence per card.
- Shortened public rival names to first name and last initial.
- Generated unresolved ASAJ date-conflict report; no source dates were modified.

# Changelog

## 2026-11-05
- New five-page mobile-first tracker and verified gap comparisons.
- Coach notes import/export, evidence grouping and print view.
- Canonical root UI, split competitor payload and public privacy note.
- Prior deployed application archived as `legacy-app.js` for reference.

## 2026-11-05 · Calculated competition intelligence
- Build derives per-event fastest documented ASAJ LCM swims, first/second competitors, imported-result rank and source PDF/page evidence.
- Event tiles show current verified PB, calculated rank alongside 29 Sep official rank, B gap and calculated second-place gap.
- Rival cards show leading swimmers, their best times and separately dated earliest-to-latest performance changes.
- Focus and coach sheet use current imported-result comparisons.
- Recorded age is age at meet; no claim of official live ASAJ ranking or CARIFTA eligibility.

## 2026-11-05 · Final competition intelligence integration
- Restored a five-discipline (Free, Back, Breast, Fly, IM) competitive strength diagram on Today, calculated from imported ASAJ LCM ranks, with missing-data handling and a documented percentile method.
- Added source-linked event-level competition opportunity comparisons directly to Events, alongside existing PB, dual ranking, and dual-gap cards.
- Added verified multi-snapshot gap trend processing for optional `data/rankings_YYYY-MM-DD.csv` files; missing second snapshot displays no inferred trend. Only rows with explicit source/page references qualify.
- Improved coach sheet source attribution for B standards and second-place comparisons.
- Added tests for the diagram, analytics, snapshot safeguards, print evidence, and root/docs consistency.
- No verified source rows changed; existing competitor calculations and privacy disclosure retained.
- Browser visual checks could not be completed in the build environment; review on a 360px phone before production promotion.

## 2026-11-05 · Rivals profile and Swim Intelligence
- Label achieved CARIFTA B times explicitly on event cards, retaining separate eligibility checks.
- Add Rivals five-discipline comparison selector for historical Boys 13–14, Boys 12 and combined Boys 12–14 ASAJ LCM cohorts. Unique swimmers' best evidenced times per event drive ranking-percentile scores; no missing data is estimated.
- Restore Swim Intelligence as a navigation page with separate ASAJ and supplemental race-history views by event and course, charted from documented times with source links.
- Preserve the five-discipline profile on Today.

## Achievement celebration redesign (5 November 2026)
- Added source-linked verified milestone hero, four distinct achievement badge categories, ASAJ LCM journey sparkline and locked next milestones.
- Added local PNG export showing only Aidan S., sourced event/time and badge, and one-time confetti for newly imported achievements.
- Reduced-motion preference disables celebration motion; decorative count-up never changes race times.
- Added four automated tests documenting the evidence, hero, journey, milestone and privacy rules.

## Rivals qualifying-period redesign and Swimaz date confirmation (2026-11-05)
- Confirmed the single-day Swimaz meet date as 20 June 2026 from the results PDF heading; preserved original source CSV dates for audit and added canonical dates to the generated records. Swimaz is excluded as pre-cutoff. All 13 existing qualifying intelligence event objects remain identical to the pre-change build.
- Added Python-derived `rivals_view` with source-backed eligible ladders, top-two safety margins, second-place chase gaps, missing-swim targets, qualifying watchlist, and cutoff-straddling date conflict notices. Public Rivals JSON uses abbreviated names only.
- Replaced Rivals radar, comparison selector, and per-event charts with mobile-first event groups, textual status chips, accessible comparison meters, ASAJ PDF evidence links, and a collapsed Boys 12 watchlist.
- Updated obsolete achievement regression test (the separate journey panel was removed in an earlier release); added nine Rivals fixture and integrity tests.
