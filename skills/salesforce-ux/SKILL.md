---
name: salesforce-ux
description: "House UX rules for what users see in Salesforce: screen flows, quick actions, LWC screens, pickers, maps, labels and right-to-left (RTL) languages. TRIGGER when you design, build or review a screen flow, a flow screen component, an LWC a user sees, a quick action, a lookup or pick list, a map, or user-visible text; when you write a solution design for a ticket with UI; or when you check a screen in a live review. Use alongside salesforce-implementer: that skill says how to build the metadata, this one says what the user must experience. Each rule has an ID (UX-n) for review comments: \"fails UX-7\"."
---

# Salesforce UX: house rules

Every rule is a pass/fail check with an example of the kind of failure it came from. When a screen fails a rule, write the rule ID in the review ("fails UX-12"). When a check shows a usability gap the ticket didn't ask about, raise it yourself with a small concrete fix (example: a lookup that showed only an auto-number such as "CP-0000017"; the fix was the search layout).

**Where the "how" lives:** component catalog, Flow vs Apex, translation files, fault-path XML and deploys are in `salesforce-implementer`. This skill points there instead of repeating them. Project facts (catalog components, languages, map provider) go in the project profile.

## A. Before you design

**UX-1 Reuse before you build.** Pass: the screen uses the catalog component where one exists (record combobox, place picker, type icon, map components), extended with a generic input if needed, never copied. Example: one place picker for every flow that picks a place, instead of one address screen per flow.

**UX-2 Standard UI first, then LWC, Visualforce last.** Pass: the design says which standard options (list views, reports, dashboards incl. dynamic, Dynamic Forms/Actions, component visibility) were ruled out and why, before any custom UI; new custom UI is LWC. Rules and reasons: `salesforce-implementer` §1.

**UX-3 Test where users launch it.** Pass: every screen was run from its real entry point (quick action window on the record page, home page component, utility bar, CTI pop), not only the flow's direct URL; nothing is cut off, the window grows or scrolls. Example: a search field list that reached testing empty, and a list cut off inside the quick action window.

## B. Flow shape: order, screens, progress

**UX-4 Check blocks before the first screen.** Pass: cheap blocking checks (record state, eligibility, permissions) run in a Decision before the first input screen; if blocked, the first screen shows the reason (Custom Label) with no Next. Apex checks get a check-only mode called up front, and stay on save as a safety net. Example: a split flow that showed its input screen and only after Next said the record was already split.

**UX-5 Order steps so checks come as early as their inputs allow.** Pass: each check that can stop or redirect the work (duplicates, "this subject needs a location", eligibility) runs on the first screen after the facts it needs are known, and the questions that feed it are asked first. Example: a case-opening flow whose screens were added ticket by ticket, so a subject that needed a location was blocked only after Next, and duplicates appeared only after place and subject. The fix reordered it: caller → subject → place → duplicates → description.

**UX-6 Skip screens that hold no decision.** Pass: a screen with a single possible option picks it and moves on; a screen with no fields to fill is skipped; the decision uses the same source the screen would use. Example: a mode screen with one radio button; an "additional details" screen opened even when the subject had no dynamic fields.

**UX-7 React on the same screen, not after Next.** Pass: a choice that changes what else is asked shows or hides the dependent inputs on the same screen (component visibility, reactive screen components); Next is for finishing a step, not for revealing the next question. Fields that don't apply are hidden, not left optional. Example: a place-mode radio that needed Next before the search, map or address list appeared; fixed with one place screen with the picker inline.

**UX-8 Show progress in long flows.** Pass: a flow whose main path has 4 or more screens shows where the user is, with the built-in screen-flow progress path (Flow stages, no LWC) and translated stage names. How: flow `customProperties` `ScreenProgressIndicator` = `{"location":"top","type":"path"}`, each screen's `stageReference`, `$Flow.ActiveStages` with `Add` / `RemoveAll`, translated stage labels via Translations `flowDefinitions/flows/stages`. In a narrow home-page column the path shows dots without labels.

## C. Inputs and choices

**UX-9 Ask each fact once; derive the rest; give defaults.** Pass: no two inputs for values that one input plus a rule gives; every input with a typical value has it as a changeable default. Example: a visit form asked start date, start time, end date and end time; now it is one date-time plus a duration (default 30 minutes), end = start + duration.

**UX-10 Default to the linked record.** Pass: every input whose value is known from context is prefilled: the record the action runs on, its parents, the running user and the records linked to them; the user can change it. Example: an "employee caller" field that started empty although the running user's own employee record was known.

**UX-11 Pick from a list, not from memory.** Pass for every search-and-pick field:
- A click shows what the user may pick, before any typing; typing narrows by the start of any word and by the obvious second key (address for a place, number for an employee); no minimum length; typed letters bold.
- Fields that depend on the first pick (entrance/letter after street + number) show or enable only when the data has values for them.
- No free-text field the user fills from memory and then "searches" (street names, house numbers, codes).
- The result is recognisable: never only an auto-number or Id (search layout or second line).
- A standard lookup only if it meets all of this; otherwise the catalog's record combobox.

**UX-12 Offer only choices that can succeed.** Pass: no list, picklist, radio or lookup offers a value that a later step rejects; the rejecting rule becomes the list's filter. Example: an anonymous-card lookup that accepted any account and then rejected a non-anonymous one; a topic list that offered a value and then refused it.

**UX-13 A filter that can empty a list is tested on real users.** Pass: run it against the real users in the sandbox, not only persona test users, and the design says what an empty result means (show all, or a clear message). Example: an employee filter ("can be a caller") that hid two thirds of the active employees because their contact data was not linked yet.

**UX-14 Validate on the screen, with clear messages.** Pass: input errors show on the screen (input validation, Custom Label message), not as a failed save; pick lists keep three separate messages: no match for "X", nothing available to you, load error. A failed query never looks like an empty list.

**UX-15 Hint at features the user can't see yet.** Pass: when something appears only after an action (suggestions after typing, a map after choosing a mode), the screen says so in a placeholder or a one-line hint (Custom Label). Example: knowledge articles that appear only after the rep types a description, with nothing on the screen saying so.

## D. Language, direction, maps

**UX-16 One language per user.** Pass: a user of each language sees only that language: masters in English, other languages from translations, flow texts via Custom Labels; checked with one user of each language. Mechanics: `salesforce-implementer` §2. Exception: metadata that cannot be translated (list view labels): the project profile names one language for them. A label that still displays wrong after a correct translation is a note for QA in the ticket; don't spend development rounds on it.

**UX-17 RTL works without hard-coding.** Pass:
- Components follow the page direction; no `dir="rtl"` hard-coded in markup (that breaks users of left-to-right languages).
- CSS uses logical properties (`margin-inline-start`, `padding-inline-end`, `text-align: start`), not left/right.
- Anything with a direction (arrows, chevrons, sliding or scrolling animation) is mirrored for RTL.
- Checked as a user of an RTL language and as a user of an LTR language.

**UX-18 One approved map provider.** Pass: the map uses only the provider the project profile names (for example a national government map), never a default base map "as a quick option"; map UI extends the project's existing map components or the map tab of the place picker.

## E. When it fails

**UX-19 The user never sees "An unhandled fault has occurred".** Pass: every failure point leads to the fault screen (intro label, the message, flow name, record Id), so a screenshot alone explains it; predicted problems show a plain Custom Label message. Pattern and XML: `salesforce-implementer` §4.

## Review checklist

Copy into the ticket handoff; write "n/a" with a reason where a rule doesn't apply.

- [ ] UX-1 Catalog component used / extended, nothing copied
- [ ] UX-2 Standard options ruled out in writing before custom UI; new UI is LWC
- [ ] UX-3 Run from the real entry point; nothing cut off
- [ ] UX-4 Blocking checks before the first screen; block shown with no Next
- [ ] UX-5 Each stopping check (duplicates etc.) runs as soon as its inputs are known
- [ ] UX-6 No single-option or empty screens
- [ ] UX-7 Dependent inputs react on the same screen
- [ ] UX-8 4+ screens → progress shown
- [ ] UX-9 Each fact asked once; defaults set
- [ ] UX-10 Context and linked records prefilled
- [ ] UX-11 Pick-from-list fields meet the list; results recognisable
- [ ] UX-12 Every offered choice can succeed
- [ ] UX-13 List filters run on real sandbox users; empty result defined
- [ ] UX-14 On-screen validation; three separate list messages
- [ ] UX-15 Hidden features hinted
- [ ] UX-16 Checked as a user of each language; no mixed language
- [ ] UX-17 RTL: no hard-coded `dir`, logical CSS, mirrored direction
- [ ] UX-18 Only the approved map provider
- [ ] UX-19 No path to "unhandled fault"
