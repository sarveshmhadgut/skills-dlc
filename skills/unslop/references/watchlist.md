# Unslop doc-type calibration and pattern watchlists

Reference rules for [../SKILL.md](../SKILL.md). Concrete rewrite examples live in [patterns.md](patterns.md).

## Doc-type calibration

| Doc type | Key rule adjustments |
| --- | --- |
| `README` / docs | Standard mixed pass; keep tables, CLI examples, and badges untouched. |
| `PR body` | Enforce rule 25 (lead with decision/change); keep test output and diff blocks intact. |
| `RFC/ADR` | Preserve real trade-off framing and uncertainty hedges (rule 9). |
| `changelog` / `release notes` | Allow prior-behavior and replacement phrasing (relax rule 24). |
| `API reference` | Keep terse schema/parameter descriptions; skip code and type tables. |
| `commit message` | Preserve crisp imperative fragments (relax rule 11 subject rule). |
| `email` / cold outreach | Keep greetings/sign-offs; tighten warm-up lines and strip sycophancy (rule 21). |
| `blog` / essay | Preserve first-person voice and deliberate rhythm fragments when backed by a sample. |
| `pitch` / investor narrative | Keep specific numbers, two-sided framing, and intentional bold/dash beats when overridden. |
| `landing page` / marketing | Enforce promotional cuts (rule 17) at full strength; keep CTAs short. |
| `LinkedIn` / short social | Keep sentences short and direct; cut generic `"this made me think"` openers. |

## Patterns

### A. Staging (act on one sighting in mixed and full passes)

- **1. Contrasts (`not X but Y`).** Remove `not just/only/merely X, but Y`, `it's not X, it's Y`, reversed `X rather than Y`, split-sentence contrasts (`"This does not mean X. It means Y."`), and clipped negative tails (`", no guessing"`). Keep a contrast only when it corrects a real reader belief or both halves carry distinct facts.
- **2. One-line closers and dramatic fragments.** Cut standalone summary lines that restate the prior paragraph (`"That is the real win."`, `"That distinction matters."`, `"Read that again."`, `"Let that sink in."`), repeated section closers, post-example moralizing (`"This shows the importance of..."`), fragment rows, and `ALL CAPS` or dot-separated emphasis. Keep a short line only when it adds a new fact or consequence.
- **3. Deep-sounding sayings.** Replace `"at its core"`, `"what really matters"`, `"fundamentally"`, `"the real question is"`, `"in reality"`, `"the deeper issue"`, `"the heart of the matter"`, `"X is the Y of Z"`, and `"X becomes a trap"` with the specific claim.
- **4. Staged run-ups and fake candor.** Delete `"let's dive in"`, `"let's explore"`, `"let's break this down"`, `"now let's look at"`, `"here's what you need to know"`, `"without further ado"`, `"Honestly?"`, `"Look,"`, `"Here's the thing"`, and `"Real talk"`. Lead with the point.
- **5. Arguing with no one.** Cut defenses against unstated objections and fake alternatives (`"This isn't mainly about"`, `"I'm not saying"`, `"To be clear"`, `"Don't get me wrong"`, `"A tempting approach would be"`, `"You might think... but"`). Keep only objections the source attributes or options a reader would genuinely weigh.

### B. Rhythm, clarity, and formatting

- **6. Forced triads.** Break forced rule-of-three lists and paragraph-scale sets of three parallel examples unless the meaning truly needs three distinct items.
- **7. Repeated sentence openings.** When consecutive sentences start with the same subject, merge them, change the subject, or lead with the action (unless repeating intentionally for rhythm).
- **8. Dashes and colons.** Replace em dashes, en dashes, and spaced double hyphens (` -- `) with periods or commas unless a writing sample uses them (then match its rate). Use colons only before a list or example. Leave dashes inside code blocks, inline code, commands, paths, and URLs untouched. *A single dash is weak alone.*
- **9. Stacked qualifiers.** Trim `"could potentially"`, `"might arguably"`, `"in some cases it may"`, and `"to be fair"` to one supported hedge. Keep real uncertainty, scope statements, and legal or safety notices. *Weak alone.*
- **10. Hyphenated pairs after the noun.** Keep hyphens before nouns (`"a high-quality report"`) and drop them after nouns (`"the report is high quality"`). Always keep dictionary hyphens such as `third-party` and `cross-functional`. *Weak alone.*
- **11. Passive voice, missing subjects, and plain words.** Use active voice and name the actor when clearer (`"No config needed."` becomes `"You do not need a config file."`). Use plain words (`"use"`, not `"utilize"` or `"leverage"`). *Passive voice alone is weak.*
- **12. One name per thing and real ranges.** Keep terminology consistent across the text instead of cycling synonyms (`"the service"` -> `"the platform"` -> `"the engine"`). Avoid `"from X to Y"` unless `X` and `Y` sit on a real scale.
- **13. Formatting by rule.** Avoid bolding every acronym, repeating a bold label (`"**Performance:** Performance improved..."`), or turning empty labels into vertical bullet lists. Use sentence-case headings, straight quotes (*curly quotes alone are weak*), and headings that name what the section holds. Remove emoji or arrow (`→`) clutter in headings or bullets, `---` dividers between every section, and top-level headings that repeat the document title.

### C. Inflation and watchlists

- **14. Shallow `-ing` riders.** Cut trailing `-ing` phrases that add no fact (`highlighting`, `underscoring`, `emphasizing`, `ensuring`, `reflecting`, `symbolizing`, `contributing to`, `cultivating`, `fostering`, `encompassing`, `showcasing`), even when attached to a named source.
- **15. Borrowed authority.** Delete vague attributions (`"experts believe"`, `"industry reports"`), prestige-outlet lists, `"independent coverage"`, `"active social media presence"`, and follower-count padding (`"over N followers"`). Name the real source and claim, or delete.
- **16. AI vocabulary and abstract metaphors.** Remove `actually`, `additionally`, `align with`, `bolstered`, `crucial`, `deep dive`, `delve`, `enduring`, `enhance`, `foster`, `garner`, `gate/gated/gating` (figurative only), `highlight` (verb), `interplay`, `intricate/intricacies`, `key` (adjective), `landscape`, `meticulous/meticulously`, `pivotal`, `quietly`, `robust` (figurative only), `showcase`, `tapestry`, `testament`, `underscore`, `valuable`, `vibrant`, and abstract metaphor nouns (`substrate`, `paradigm`, `flywheel`, `north star`).
- **17. Inflated significance and sales adjectives.** Replace `"plays a key role"`, `"sets the stage for"`, `"marking a pivotal moment"`, `"evolving landscape"`, `"indelible mark"`, `"deeply rooted"`, `"focal point"`, `"Challenges and Legacy"`, `"Despite these challenges"`, `"continues to thrive"`, `"Future Outlook"`, `"the future looks bright"`, `"exciting times lie ahead"`, `"major step in the right direction"`, `groundbreaking` (figurative), `renowned`, `diverse array`, `exemplifies`, `commitment to`, `profound`, figurative `rich`, and travel/marketing hype (`nestled`, `in the heart of`, `breathtaking`, `stunning`, `must-visit`) with concrete facts. End on the last real fact.
- **18. Vague connections.** Replace `"associated with"`, `"connected to"`, `"in connection with"`, `"linked to"`, and `"tied to"` with the actual relationship stated by the source. Never invent a role.
- **19. Simple verbs.** Use `"is"`, `"are"`, or `"has"`, not `"serves as"`, `"stands as"`, `"functions as"`, `"operates as"`, `"marks"`, `"represents"`, `"boasts"`, `"features"`, `"offers"`, `"maintains"`, or `"refers to"`.
- **20. Filler.** Cut `"in order to"` (use `"to"`), `"due to the fact that"` (use `"because"`), `"at this point in time"` (use `"now"`), `"in the event that"` (use `"if"`), `"has the ability to"` (use `"can"`), `"it is important to note that"`, and redundant lead-ins.

### D. Leftovers and audience

- **21. Chatbot residue.** Remove `"I hope this helps"`, `"Of course!"`, `"Certainly!"`, `"Great question!"`, `"Excellent point!"`, `"What a thoughtful question!"`, `"You're absolutely right"`, `"Would you like..."`, `"Want me to...?"`, `"Should I continue?"`, `"let me know"`, and `"here is a..."`.
- **22. Knowledge-limit disclaimers and guesses.** Remove `"as of [date]"`, `"while specific details are limited"`, `"based on available information"`, and plausible gap-filling guesses (`"likely..."`). State what the source omits, or cut the sentence.
- **23. Heading echoed in first sentence.** Delete a one-line opener that merely restates the heading above it.
- **24. Writing about the document.** Cut `"was added to replace"`, `"generated from"`, `"compiled from"`, `"the table below compares"`, and `"this section is organized by"`. Mention prior versions only in changelogs, release notes, or migration guides. Keep actionable caveats and followable source credits. *A single description of the page is weak alone.*
- **25. Re-explaining shared context in replies.** In PR comments or issue replies where the reader already knows the background, lead with the decision and keep only facts that change whether they agree. Move long diagnoses and proof to the linked ticket or document.
