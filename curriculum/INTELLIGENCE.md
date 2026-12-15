# Goji intelligence — skills evidence, anchor book, parent report

Status: **proposal for Patrick, 2026-12-15.** Nothing here is built. Nothing here is in v1.
Lands after the image freeze. Any wire change is written in `goji_cloud/SYNC_API.md` first.

This file joins four docs that already exist and adds the one thing they all lack, a place on the
device where evidence about a skill is kept.

| Already decided elsewhere | Where |
|---|---|
| One book drives reading, typing, vocabulary, writing and research | [INTEGRATION.md](./INTEGRATION.md) |
| The parent report is skills plus evidence, no score out of 100 | [PARENT_STANDING.md](./PARENT_STANDING.md) |
| A skill row is keyed by its Virginia code; standing has three states | [paths/MODEL.md](./paths/MODEL.md) |
| The Virginia list, 673 skills with coverage | [skills/](./skills/) and the "Goji School" sheet built from it |

## Patrick's answers this proposal is built on (2026-12-11 and 2026-12-15)

1. Parents read the report in the parent app first, not on the device.
2. Anything the child does may move between the computer and the parent app. Data that goes to a
   database must be anonymized.
3. Writing is judged by a parent checklist for now. The app shows the skill and the child's writing,
   helps the parent grade, and makes it easy.
4. First slice is reading and writing only.
5. The skills basis is the "Goji School" sheet. No first book and no first tester grade yet.

## Unsure — needs Patrick

These are the places where an answer above can be read two ways, or runs into something that exists.

| # | What is unclear | Why it matters | ASSUMED until told otherwise |
|---|---|---|---|
| U1 | "Anonymized" and the family cloud. Sync goes through a database (Supabase). Today it stores the child's display name and full journal text (`SYNC_API.md`, children-pull and journal-upload). A child's writing cannot be made anonymous and still be graded by the parent. | Decides whether the writing review in answer 3 can sync at all. | The rule means: rows only that family's parents can read may hold real content. Anything Narrow Road can read across families holds no child id, no name and no text. |
| U2 | The report is in the parent app, and the parent app is not in v1 (`GTM_PLAN.md` D1, roadmap U3). | The parent sees nothing from this work until the app ships. | The device starts keeping evidence first, so the report has history on the app's first day. |
| U3 | Sheet or repo as master. The sheet was generated from `skills/` on 2026-08-18. The device cannot read a Google Sheet. | Two masters drift. | `skills/` stays the authored source. The sheet is the reading view and is regenerated from it. The device ships a catalog file generated from the same source. |
| U4 | Looked-up words. The contract says count only, never the words (`SYNC_API.md`, "Explicitly out of this contract"). Answer 2 allows the words to sync. | It reverses a written privacy rule. | Store the words on the device in slice 1. Syncing them is a contract change in slice 2, made on purpose. |
| U5 | Coverage is thin. 25 of 673 skills are covered. For grade 5 reading and writing, 2 of 20. | The first report will mostly say "not yet covered by Goji". | That line is shown plainly. Content, not code, moves it. |
| U6 | First book and first grade are undecided. | The engine does not need them. The first content pack does. | Build the engine with a test pack. Pick the book before authoring. |
| U7 | Wikipedia coverage. The baked-in snapshot is the "mini" one. Not checked against any book's topics. | A topic list may point at thin or missing articles. | Every topic in a pack is checked against the shipped snapshot before the pack is signed. |

## (a) Skills model and evidence store on the device

### Catalog

A read-only file on the device, generated from `skills/` and the `OBJECTIVES.md` files. One row per
skill, same shape as `paths/MODEL.md`, plus what the device needs to judge evidence.

| Field | Meaning |
|---|---|
| `id` | Virginia code, for example `5.RV.1`. Never renamed. |
| `pillar`, `grade` | `reading` or `writing` in the first slice. |
| `plain` | One parent-facing sentence. "Works out new words from Greek and Latin roots." |
| `obj_id` | The `obj.*` id, or null while the skill is a gap. |
| `judge` | `auto` (right/wrong items) or `parent` (checklist). |
| `gate` | The objective's own mastery rule. Null when `obj_id` is null. |

The child's local profile gains two fields: `grade` and `anchor_book_id`. Both are parent-set. The
cloud already has both columns (`children.grade`, `children.current_book_id`); the device does not
receive them yet.

### Evidence

One new append-only table. One row is one thing the child did that bears on one skill.

| Field | Meaning |
|---|---|
| `user_id` | Local child. |
| `skill_id` | Catalog id. A row with no catalog skill is not written. |
| `source` | `quiz`, `flashcard`, `lookup`, `writing`, `lesson`. |
| `outcome` | `correct`, `incorrect`, `submitted`, `meets`, `not_yet`. |
| `item_ref` | Which item: question id, card id, assignment id. |
| `book_id`, `chapter` | Set when the item came from the anchor book. |
| `occurred_at` | When. |

Two more small tables hold what is thrown away today.

- **Words.** Each word the child looks up, with book and chapter, and each flashcard result
  (knew it / again). Today the word is never stored and card results live in memory only.
- **Writing assignments.** A Writing document can carry an assignment id, its prompt, its skills,
  and later the parent's checklist result. Journal stays free and ungraded.

### Rules that keep it honest

- Only a tagged item makes evidence. Minutes in an app never move a skill.
- Standing is worked out from the evidence, not stored: `not_started`, `in_progress`, `mastered`,
  by the rules in `paths/MODEL.md`. One more display state for parent-judged skills: waiting for review.
- A gap skill (`obj_id` null) reads "not yet covered by Goji" and can never read mastered.
- Typing speed and reading minutes stay supporting facts on the report. They are not skill evidence.

### Where data lives

| Data | Device | May sync (after `SYNC_API.md` says so) |
|---|---|---|
| Catalog, anchor pack | Yes | Comes down. Same bytes for every family. |
| Evidence rows | Yes | Up. |
| Looked-up words, card results | Yes | Up, see U4. |
| Assigned writing text | Yes | Up, to the family's parents only, see U1. |
| Parent checklist result | Yes, as evidence | Down. |
| Notebook notes, free Writing documents, keystrokes | Yes | No. Not proposed. |

## (b) One anchor book drives the apps

The engine is one data pack per book. The apps do not change per book.

A pack holds, per chapter:

| Part | Used by | Skill tag |
|---|---|---|
| Vocabulary words with definitions | Flashcards (a deck per chapter, plus the child's own lookups) | Vocabulary skills |
| Typing passages, quoted from the chapter | Typing | None (supporting) |
| Example sentences for one grammar point | Lessons and quiz items | Grammar and mechanics skills |
| Comprehension questions | Quiz | Reading skills |
| Journal prompts | Journal | None (journal is ungraded) |
| Writing assignments, each with its skill and its parent checklist | Writing | Writing skills |
| Wikipedia topics, as exact article titles | Research | None |

How it reaches the child:

- The parent sets the anchor book for a child. Every app above reads the pack for that book.
- With no anchor set, every app behaves as it does today.
- Research gets a scope setting: open, anchor topics first, or anchor topics only. "Only" is the
  narrowed Wikipedia Patrick asked for. It is a new setting on the wire, so it goes in `SYNC_API.md` first.
- "Highlight three words you don't know" is a task that counts the child's lookups in the chapter.

How a pack is made:

- Written off the device. AI may draft it. A person approves it. The device never generates anything.
- Shipped as a signed content pack through the update channel the image already has. The device
  fetches nothing from a third party.
- Black Beauty is a worked example in `INTEGRATION.md`, not the chosen first book.

Math is not part of a pack. Its evidence already exists and joins the report later.

## (c) The parent report

In the parent app. Built from templates, no AI.

Per child, per pillar, four short lists:

| List | Rule | Example line |
|---|---|---|
| Strengths | Skill is mastered | "Works out new words from Greek and Latin roots." |
| Needs practice | In progress, and recent results are under the skill's gate | "Summarizing a chapter with its theme. 3 of 8 right this week." |
| Waiting for you | Assigned writing not yet reviewed | "One paragraph on chapter 4. Tap to review." |
| Not yet covered by Goji | Gap skills in the child's grade | "13 grade 5 skills have no Goji lessons yet." |

Rules:

- Under five items of evidence, the line says "not enough yet". No verdict.
- Every line can be opened to show what the child actually did.
- The parent can act from a line: assign more practice, which uses the path model that exists.

### What the comparison honestly is

There is no peer data, so the report never says "relative to peers" or "for their age".

It says: **against the Virginia standards for grade N.** For example, "Grade 5 reading and
writing: 4 skills shown, 3 in progress, 13 not yet covered by Goji." The parent picks the grade and
can change it. A child working above their grade reads as ahead.

### Writing review

One screen per assignment:

1. The skill, in one plain sentence.
2. The child's writing.
3. Two to four yes / not yet questions. "Does every sentence start with a capital?" "Is there a
   sentence joined with *because*, *although* or *when*?"
4. One short example that meets the skill and one that does not, so the parent knows what to look for.
5. One tap to finish: meets, or not yet. That becomes an evidence row.

The questions and examples are written once per skill and ship in the catalog. The device may show
simple facts beside the writing (word count, sentence count, target words used). It never grades.

## (d) Smallest first slice after the freeze

Two steps, because the report needs the parent app and the app comes later (U2).

### Step 1 — device only, no new wire

Ships as an update to v1 units. No child data leaves the device.

- Catalog file for reading and writing, one grade band.
- `grade` and `anchor_book_id` on the local profile, set behind the parent PIN.
- Evidence table. Words table. Flashcard results saved.
- One anchor pack with vocabulary, typing passages and tagged comprehension questions for the first
  chapters of one book.
- Flashcards offer the chapter deck and the child's own looked-up words. Typing uses the anchor's passages.

What the child gets: the book, the cards and the typing are the same story.
What the parent gets: nothing visible yet. Evidence builds up for step 2.

**Done means:** on a test profile with an anchor set, looking up a word, grading a card and answering
a tagged question each write the expected row; with no anchor set, every app behaves as before.

### Step 2 — with the parent app

- `SYNC_API.md` first: evidence up, assigned writing up, grade and anchor and research scope down,
  checklist result down. Resolve U1 and U4 before this.
- The report and the writing review screen in the parent app.
- Writing assignments in the pack.

### Not in the first slice

Math on the report. Auto-graded writing. Cloud-side AI feedback. A report on the device. More than
one book. A lesson player.
