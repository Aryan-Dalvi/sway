# Sway roadmap: 14 Sep 2026 – 14 Mar 2027

> **Status:** draft, to be confirmed at the *What's next* session (**M0, Fri 18 Sep 2026**)
> · **Author:** Claude Code (Aryan's window) · **Written:** Sat 12 Sep 2026
>
> This file owns the **dates**. The reasoning, the work items (A1–A6, B1–B6, C1–C9) and the
> decisions (D1–D8) are explained in [`whats-next.md`](whats-next.md). Everything here is a
> recommendation; the team, especially Y4, decides.
>
> Calendar dates were checked against the official NUS AY2026/27 academic calendar and MOM's
> public-holiday lists (see [Sources](#sources)).

**Track owners (D8):** A · Any category — _tbc_ · B · Theme Studio — _tbc_ · C · Real life — _tbc_

---

## The six months at a glance

| Month | Goal | Milestones |
|---|---|---|
| **Sep 2026** | Decide, and put the demo online | M0 Fri 18 Sep · M1 Fri 2 Oct |
| **Oct 2026** | Make Sway safe for real shoppers' data | M2 Fri 30 Oct |
| **Nov 2026** | First real merchants live, then exams | M3 Fri 6 Nov |
| **Dec 2026** | Vacation sprint: take "skincare" out of the core | Pack #2 merchant signed by Fri 11 Dec |
| **Jan 2027** | New core live; second field begins | M4 Fri 8 Jan |
| **Feb 2027** | Certify pack #2, launch wave 2 | M5 Thu 4 Feb · M6 Fri 26 Feb |
| **Mar 2027** | Six-month review | M7 Fri 12 Mar |

## Milestones

| # | Date | Milestone | Done when |
|---|---|---|---|
| **M0** | Fri 18 Sep 2026 | Session held | D1, D3, D4, D8 decided and logged in `HANDOFF.md`; track owners named; December capacity confirmed |
| **M1** | Fri 2 Oct 2026 | Public demo live | Hosted synthetic demo passes the edge checks in `deployment-security.md`, scan output archived; Devpost entry confirmed; LICENSE added; Pack v2 and Theme RFCs approved by Y4 (D2, D5, D7); C1 merged |
| **M2** | Fri 30 Oct 2026 | Pilot-ready platform | C4, C5, C6, C7, C9 deployed; backup restore rehearsed; B1 moods live in admin; 2–3 skincare shops signed |
| **M3** | Fri 6 Nov 2026 | Wave 1 pilot live | 2–3 skincare shops take real orders through cart handoff, with traces and spend caps on |
| **M4** | Fri 8 Jan 2027 | Core runs on Pack v2 | A1–A3 and B2 deployed; `skincare@2` passes every existing test; no `'skincare'` check left in the database, routes or payments; pilot unaffected |
| **M5** | Thu 4 Feb 2027 | Pack #2 certified | Pack #2 meets the certification bar (100% hard gates, ≥90% soft); A4 and C3 deployed; Theme Studio beta with wave 1 shops |
| **M6** | Fri 26 Feb 2027 | Wave 2 pilot live | First pack #2 shop taking orders; A6 deployed if pack #2 is coffee |
| **M7** | Fri 12 Mar 2027 | Six-month review | Pilot metrics report written; Stage 2 (real payments) go / no-go recorded; next six months planned |

M5 is on a Thursday because Friday 5 Feb is Chinese New Year eve.

## Timeline

Grey bars under *NUS calendar* are calendar periods; red bars are change freezes.

```mermaid
gantt
    title Sway roadmap 14 Sep 2026 to 14 Mar 2027
    dateFormat YYYY-MM-DD
    axisFormat %d %b

    section NUS calendar
    Sem 1 recess week          :done, 2026-09-19, 2026-09-28
    Reading week               :done, 2026-11-14, 2026-11-21
    Exams and change freeze    :crit, 2026-11-21, 2026-12-06
    Vacation                   :done, 2026-12-06, 2027-01-11
    Holiday freeze             :crit, 2026-12-21, 2027-01-04
    Sem 2 recess week          :done, 2027-02-20, 2027-03-01

    section Milestones
    M0 Session                 :milestone, 2026-09-18, 0d
    M1 Demo live               :milestone, 2026-10-02, 0d
    M2 Pilot-ready             :milestone, 2026-10-30, 0d
    M3 Wave 1 live             :milestone, 2026-11-06, 0d
    M4 Core on Pack v2         :milestone, 2027-01-08, 0d
    M5 Pack 2 certified        :milestone, 2027-02-04, 0d
    M6 Wave 2 live             :milestone, 2027-02-26, 0d
    M7 Six-month review        :milestone, 2027-03-12, 0d

    section C Real life
    Stage 0 demo and licence   :2026-09-14, 2026-10-03
    C1 Postgres and migrations :2026-09-21, 2026-10-03
    C4 C5 C6 C7 C9 platform    :2026-10-05, 2026-10-31
    Wave 1 pilot skincare      :active, 2026-11-02, 2027-03-14
    C2 object storage          :2027-01-04, 2027-01-11
    C3 background jobs         :2027-01-11, 2027-02-01
    Wave 2 pilot pack 2        :active, 2027-02-22, 2027-03-14

    section A Any category
    Pack v2 RFC                :2026-09-14, 2026-10-03
    A1 skincare on Pack v2     :2026-11-02, 2026-12-14
    A2 remove hardcoding       :2026-12-07, 2026-12-21
    A3 generate from pack      :2026-12-14, 2027-01-09
    A4 multi-category shops    :2027-01-04, 2027-01-18
    A5 pack 2 and golden set   :2027-01-18, 2027-02-05
    A6 variants if coffee      :2027-02-08, 2027-02-22

    section B Theme Studio
    Theme RFC                  :2026-09-21, 2026-10-03
    B1 tokens and moods        :2026-10-05, 2026-10-31
    B2 theme API               :2026-11-09, 2026-12-14
    B3 Studio editor           :2027-01-25, 2027-03-08
    B5 tone presets            :2027-02-22, 2027-03-08
    B4 layouts starts          :2027-03-01, 2027-03-14
```

## Week by week

**Cap** = assumed team capacity that week, in person-days (pd). Work-item IDs refer to
[`whats-next.md`](whats-next.md). Weeks run Monday to Sunday.

### September 2026 · Decide and show

Goal: decisions made, the demo online, the database ready for change.

| Wk | Dates | NUS calendar · holidays | Cap | Work |
|---|---|---|---|---|
| 1 | 14–20 Sep | Sem 1 week 6 | 4 | What's-next session: decide D1, D3, D4, D8. Confirm the Devpost entry; tag `v0.1-hackathon`. Shortlist 10 pilot shops. Start the Pack v2 RFC. **→ M0** |
| 2 | 21–27 Sep | Recess week | 4 | Deploy the synthetic demo per `deployment-security.md`; run the edge and external scans. Start **C1** (Alembic + Postgres). Finish the Pack v2 RFC; write the Theme RFC. |
| 3 | 28 Sep–4 Oct | Week 7 · mini-sem 1A exams | 4 | Finish **C1**. Y4 reviews both RFCs (D2, D5). Decide D7; add LICENSE. First pilot calls. **→ M1** |

### October 2026 · Pilot-ready platform

Goal: safe to hold real shoppers' data, with pilot shops signed.

| Wk | Dates | NUS calendar · holidays | Cap | Work |
|---|---|---|---|---|
| 4 | 5–11 Oct | Week 8 · Fri 9 Oct NUS Well-Being Day | 4 | **C4** auth hardening: httpOnly cookies, merchant key rotation, email verification, demo login off in production. Start **B1** token refactor. |
| 5 | 12–18 Oct | Week 9 | 4 | **C5** PDPA basics: privacy notice, consent, retention, data-protection contact. **B1** continues. Agree pilot terms (**D6**, by Fri 16 Oct). |
| 6 | 19–25 Oct | Week 10 | 4 | **C6** per-turn traces, model cost, spend caps. **B1**: moods selectable in today's admin. Send pilot agreements. |
| 7 | 26 Oct–1 Nov | Week 11 | 4 | **C7** cart handoff. **C9** backups and restore rehearsal. 2–3 skincare shops sign. **→ M2** |

### November 2026 · Wave 1 pilot, then exams

Goal: real merchants live before the team goes quiet for exams.

| Wk | Dates | NUS calendar · holidays | Cap | Work |
|---|---|---|---|---|
| 8 | 2–8 Nov | Week 12 | 4 | Onboard 2–3 skincare shops: catalog, mood, cart handoff. Go live. Start **A1** (Pack v2 loader, `skincare@2`). **→ M3** |
| 9 | 9–15 Nov | Week 13 · Mon 9 Nov Deepavali holiday | 3 | First weekly transcript review; pilot fixes. Start **B2** theme API. **Latest safe wave 1 launch: Fri 13 Nov.** |
| 10 | 16–22 Nov | Reading week · exams start Sat 21 Nov | 2 | Fixes and pilot support only. **A1** continues on a branch. |
| 11 | 23–29 Nov | Exams | 1 | **Change freeze** — emergency fixes only. One person on pilot support. |
| 12 | 30 Nov–6 Dec | Exams end Sat 5 Dec | 1 | Change freeze continues. Transcript review done asynchronously. |

### December 2026 · Vacation sprint

Goal: Sway's core stops assuming skincare, and the live pilot doesn't notice.

| Wk | Dates | NUS calendar · holidays | Cap | Work |
|---|---|---|---|---|
| 13 | 7–13 Dec | Vacation · NS in-camp training window opens | 6\* | Finish **A1** (gate: no visible change). Start **A2**: database `CHECK`s removed by migration, routes use the pack registry, payments stop filtering by category. Finish **B2**. "Would they pay?" check with pilot shops. **Pack #2 shop signed by Fri 11 Dec — otherwise switch to haircare.** |
| 14 | 14–20 Dec | Vacation · in-camp training window | 6\* | Finish **A2**. Start **A3**: template, cleaner, validators, TypeScript types and prompt schemas generated from the pack. |
| 15 | 21–27 Dec | Fri 25 Dec Christmas · in-camp training window | 2 | **Holiday freeze** — no production deploys. **A3** on a branch. Pilot support. |
| 16 | 28 Dec–3 Jan | Fri 1 Jan New Year · in-camp training window ends Sun 3 Jan | 2 | Holiday freeze. **A3** on a branch. Pilot support. |

### January 2027 · New core live, second field begins

Goal: the Pack v2 core in production, and pack #2 written.

| Wk | Dates | NUS calendar · holidays | Cap | Work |
|---|---|---|---|---|
| 17 | 4–10 Jan | Vacation, last week | 6\* | Finish **A3**; full regression run; deploy A1–A3 and B2. **C2** object storage. Start **A4** multi-category shops. **→ M4** |
| 18 | 11–17 Jan | Sem 2 week 1 | 4 | Finish **A4**: per-turn category router, per-pack shopper profile. Start **C3** background jobs. |
| 19 | 18–24 Jan | Week 2 | 4 | **A5** pack #2: attributes, taxonomy, 40+ golden conversations. |
| 20 | 25–31 Jan | Week 3 | 4 | Start **B3** Theme Studio editor: moods, tokens, live preview. Finish **C3**. |

### February 2027 · Certify, then launch wave 2

Goal: a certified second category live with a real shop.

| Wk | Dates | NUS calendar · holidays | Cap | Work |
|---|---|---|---|---|
| 21 | 1–7 Feb | Week 4 · CNY eve Fri 5 Feb · CNY Sat 6–Sun 7 Feb | 4 | **A5** certification run. **B3** beta with wave 1 shops. **→ M5 (Thu 4 Feb)** |
| 22 | 8–14 Feb | Week 5 · Mon 8 Feb CNY holiday | 3 | **A6** SKU variants — only if pack #2 is coffee. |
| 23 | 15–21 Feb | Week 6 | 4 | Finish **A6**. **B3** fixes from beta feedback. |
| 24 | 22–28 Feb | Recess week | 4 | Onboard the pack #2 shop — after its CNY rush — and go live. Start **B5** tone presets. **→ M6** |

### March 2027 · Review

Goal: an honest verdict on whether shops would pay, and a plan for the next six months.

| Wk | Dates | NUS calendar · holidays | Cap | Work |
|---|---|---|---|---|
| 25 | 1–7 Mar | Sem 2 week 7 · mini-sem 2A exams | 4 | Finish **B5** and **B3**. Start **B4** layouts. Collect pilot metrics. |
| 26 | 8–14 Mar | Week 8 · Wed 10 Mar Hari Raya Puasa · Thu 11 Mar NUS Well-Being Day | 3 | Six-month review: metrics report, "would they pay?" results, **Stage 2 go / no-go**, next six months planned. **→ M7** |

\*6 pd/week assumes a December build sprint. Confirm at M0 — see [Capacity](#capacity).

---

## Capacity

| Phase | Dates | Capacity | Planned work |
|---|---|---|---|
| 0 · Decide and show | 14 Sep – 4 Oct | 12 pd | 11.5 pd |
| 1 · Pilot-ready platform | 5 Oct – 1 Nov | 16 pd | 16 pd |
| 2 · Wave 1, then exams | 2 Nov – 6 Dec | 11 pd | 11 pd |
| 3 · Vacation sprint | 7 Dec – 10 Jan | 22 pd | 22 pd |
| 4 · Second field + Studio | 11 Jan – 28 Feb | 27 pd | 27 pd |
| 5 · Review | 1 – 14 Mar | 7 pd | 7 pd |
| **Total** | **26 weeks** | **95 pd** | **94.5 pd** |

**Assumptions — confirm or correct at M0:**

- **Term weeks:** four people at about 8 h/week each ≈ **4 pd/week**. The last teaching week, which
  also has a public holiday, counts as 3.
- **Reading week:** 2 pd. **Exam weeks:** 1 pd — pilot support only.
- **Christmas and New Year weeks:** 2 pd each.
- **December sprint (7–20 Dec and 4–10 Jan): 6 pd/week — the biggest assumption.** NUS reserves
  **7 Dec 2026 – 3 Jan 2027** as the in-camp training call-up window for undergraduate NSmen. Anyone
  called up, interning or travelling then reduces this capacity. See slip rule 4.
- **Pilot support:** 1 pd/week from 2 Nov, and 1.5 pd/week once wave 2 is live.
- **Estimates are ±50%.** The plan has almost no slack, which is why the slip rules are agreed
  before we start.

Work pushed beyond 14 Mar to make this fit: the rest of **B4**, **B6**, **C8**, pack #3, and any
Stage 2 build. **C2** and **C3** moved to January: 2–3 small skincare catalogs don't need them, but
wave 2 does.

## Decision deadlines

| # | Decision | Decide by |
|---|---|---|
| D1 | Which category is pack #2 | Provisional at M0 (Fri 18 Sep); shop signed by **Fri 11 Dec** |
| D2 | Per-turn pack routing — contract change, Y4 | M1 · Fri 2 Oct |
| D3 | Pilot checkout | M0 · Fri 18 Sep |
| D4 | Hosting, Postgres, object storage; edge-scan owner | M0 · Fri 18 Sep |
| D5 | How far customisation goes | M1 · Fri 2 Oct |
| D6 | Pilot terms | Fri 16 Oct |
| D7 | Licence and repo visibility | M1 · Fri 2 Oct — before any real catalog arrives |
| D8 | Track owners | M0 · Fri 18 Sep |

## Slip rules

Agreed in advance, so a slip triggers a known response instead of a debate.

1. **M1 later than Fri 9 Oct:** the Theme RFC shrinks to a one-page token list. Phase 1 scope
   stays the same.
2. **M2 late:** the latest safe wave 1 launch is **Fri 13 Nov**. After that, wave 1 launches
   **Mon 7 Dec**. Never launch into reading week or exams.
3. **No pack #2 shop signed by Fri 11 Dec:** pack #2 becomes haircare and A6 drops out. Wave 2 can
   then move up to Fri 19 Feb.
4. **December sprint below 6 pd/week:** move A4 until after wave 2 (a single-category shop doesn't
   need it). M4 moves to Fri 15 Jan; M6 holds.
5. **Pack #2 fails certification at M5:** no wave 2 launch. Spend two weeks on the failing golden
   conversations; M6 moves to Fri 12 Mar and B5 moves beyond this window.
6. **Pilot support takes more than 2 pd in a week:** pause Theme Studio work first, then Track A.
   The live pilot always wins.
7. **At M7, most shops say they wouldn't pay:** no Stage 2. The next six months go to the value
   problem, not to payments.

## Rhythm

- **Mondays:** a 15-minute check-in in the team chat.
- **Wednesdays, from 11 Nov:** transcript review of up to 50 sampled pilot chats.
- **Milestone days:** run `STATUS` before the check-in and `HANDOFF` after it.
- **When a date moves:** change it here and log the reason in the `HANDOFF.md` decision log.

## After 14 March

- **Sem 2 reading week (17–23 Apr) and exams (24 Apr – 8 May 2027)** mean the next change freeze.
- **Vacation from 9 May 2027** is the next large build window.
- **Stage 2** — PSP checkout, refunds, penetration test — starts only if M7 says go.

## Sources

- [NUS Registrar — Academic Calendar AY2026/2027](https://nus.edu.sg/registrar/docs/default-source/calendar/ay2026-2027.pdf)
  (version dated 30 Jul 2026): semester weeks, recess, reading and exam weeks, vacation, NUS
  Well-Being Days, in-camp training windows, and the university's list of 2026–27 public holidays.
- [MOM — Public Holidays for 2027](https://www.mom.gov.sg/newsroom/press-releases/2026/0618-public-holidays-for-2027):
  Chinese New Year 6–7 Feb with Mon 8 Feb in lieu; Hari Raya Puasa Wed 10 Mar. Hari Raya dates can
  shift by a day after moon sighting.
