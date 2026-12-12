---
name: web-craft
description: >-
  Build and polish websites, landing pages, and docs sites the user's way: one visual system with
  nothing foreign, layouts that never move under the reader, one motion vocabulary reused
  everywhere, honest copy and numbers, small flashes of delight and easter eggs that stay out of
  the way, and every change verified in a headless browser with screenshots and a page-shift
  audit before it is reported. Use when designing, building, restyling, animating, or reviewing
  any web page, section, tab row, gallery, hero, download/install box, landing page, marketing
  site, or docs theme (VitePress, Astro, Next, plain HTML), and when asked to make a page "feel
  better", "more polished", "consistent", or "fun".
---

# Web craft

How the user wants web pages built. The bar is a page that feels made by one careful hand: every
widget looks and moves like its siblings, nothing jumps, and the delight is real but never in the
way. When a project's own docs or design system disagree with this file, the project wins.

## The non-negotiables

1. **Nothing moves the page.** Switching a tab, toggling a mode, loading a font, or playing a clip
   never changes the height of a section or shifts anything below it. Stack every alternative in
   one grid cell (`display: grid` on the parent, `grid-area: 1 / 1` on each child) so the tallest
   reserves the space, and show only the active one. Measure it (`scripts/shift-audit.mjs`): the
   answer must be 0px, during the switch and after it.
2. **One visual system.** Before styling anything, read the site's tokens and existing
   components and reuse them: the selected-tab look, the radius, the accent gradient, the glow,
   the code-panel style. A new widget that looks imported is wrong even if it is pretty. When one
   tab row on the site has the accent strip under the selected tab, every tab row has it.
3. **One motion vocabulary.** Pick a small set of moves and reuse them everywhere: the same
   easing, the same slide distance, the same duration for every tab switch, gallery, and swap.
   Directional where there is a direction (content slides in from the side the reader moved
   toward). Springy easing (`cubic-bezier(0.3, 1.25, 0.45, 1)`) for things that land, ease-out
   for things that leave.
4. **Simple beats clever.** For routine transitions (tabs, galleries, swaps) a short slide with a
   slight blur and fade is the answer. Sweeps, wipes, tile cascades, and scanlines read as
   overkill on everyday widgets; save the spectacle for one or two moments that earn it.
5. **Honest content.** Numbers on the page are measured, with the method written down next to
   them (a footnote, and a comment by the data). Never put a percentage on a count ("2 reads → 1"
   is not "−50%"). No invented statistics, no artificial-sounding specifics. Copy is short and in
   the product's voice.
6. **Verify before reporting.** Every visible change gets screenshots at desktop and phone widths,
   a page-shift audit, a hit-test of the controls it touched, and a production build. Report
   what was checked and where the screenshots are.

## UX rules

- **Name things the way users think of them.** Tabs are named by what the reader is (`macos`,
  `windows`, `linux`), not by the tool behind it (`curl`, `powershell`).
- **Preselect for the visitor.** Detect the OS and architecture after hydration (`onMounted`, never
  during prerender) and select the right tab, marked with a small "yours" dot; the reader can
  still pick another.
- **Calls to action go somewhere useful.** A "Download" or "Install" button elsewhere on the page
  scrolls to the one install box and switches it to the matching mode and tab, with a brief
  flash on arrival. One source of truth for install instructions, not copies.
- **Fetch live data, degrade gracefully.** Release assets and versions come from the API at
  runtime (cached in `sessionStorage`); when it fails, link to the release page instead.
- **Hidden alternatives are inert.** A stacked, invisible tab panel must not catch clicks or focus:
  `inert` on it, plus `pointer-events: none` on non-active items. Test a copy button after
  switching tabs: a hidden panel underneath can silently take the click.
- **Keep commands whole.** Long commands never break mid-token: wrap each word in a
  `white-space: nowrap` span so lines break only between words.
- **No dead gaps, aligned edges.** Paired columns share baselines and divider lines; equal-height
  boxes stretch their own content rather than leaving a hole. Check centring on phones.
- **Fit the first screen.** The hero and its primary action fit above the fold at 1440×900; drop
  redundant buttons before shrinking things.
- **Accessibility is part of done.** `prefers-reduced-motion` turns every animation off (or into
  an instant swap). Escape exits any takeover. Tabs have roles, `aria-selected`, and keyboard
  arrows. Decorations are `aria-hidden` and never take focus.

## Delight, done right

The user likes pages with personality: small, occasional, surprising.

- **Flashes of brilliance.** A rare glint sweeping across the option you want to promote (every
  8 to 12 s, each element on its own period and delay so they never fire together), never a
  constant loop. Promote the more interesting choice subtly; don't decorate everything.
- **Living decoration in the gutters.** Wide screens have empty margins: fill them with faint
  brand marks that drift on slow, non-repeating paths (a sum of sines at unrelated frequencies),
  shy away from the pointer on a spring, glow as it nears, and react to a click (a breath, a
  spin and a dash off, or a pop into sparks, chosen at random). Rules: only where the margin can
  hold them (a min-width media query, size capped to the margin); measured so they never overlap
  the content column, a hero image that breaks out, or other background art; never pause or
  jerk under the pointer; return with a soft fade, never a flash.
- **Physics over keyframes** for anything thrown, dropped, or knocked over: velocity, gravity,
  bounce, a ceiling and walls. Cap how far something can leave the screen (a height limit), not
  how fast it can be thrown.
- **Easter eggs that escalate.** Repeated clicks on the logo build up (harder bounce, brighter
  glow, rings, sparks, a shake), then something big happens. A good big moment has a story:
  the page goes dark, a narrator with a dry, slightly mean voice comments on what the visitor
  did and reacts to every action, and the visitor restores the page with a satisfying
  interaction (drag the logo back, a magnet pulls it home, the page lights up again). The script
  changes on repeat visits. Always escapable with Esc. The narrator's lines sound natural, never
  counting clicks or other mechanical tells.
- **Endings land.** The last line calmly fades, a beat of silence, then a sting snaps in and
  leaves the way the effect lives (a glitchy narrator glitches out rather than fading).

## How to work

1. Read the existing theme, tokens, and the components nearest to what you are building. Reuse
   before writing.
2. Build it, then look at it: screenshots at 1440 and 390 wide (1920 for gutter work), frames
   frozen mid-animation (pause Web Animations and set `currentTime`), and real input events for
   anything interactive (CDP `Input.dispatchMouseEvent`, not `element.click()`, when hit-testing
   matters). `scripts/cdp.mjs` is the harness.
3. Run `scripts/shift-audit.mjs` at both widths and the production build. Fix anything above 0px.
4. When the user rejects an approach, revert it cleanly (`git checkout` the files) and build the
   next idea from a clean base, rather than patching the rejected one.
5. Report: what changed, the numbers you measured, screenshot paths, and what is not committed.
   Keep the report short and concrete.
6. Deploy by the project's rules (a site may deploy from a release branch, not `master`); check
   the live page afterwards, and remember the HTML may be cached while assets have moved on.

The traps that cost time before are in `references/pitfalls.md`; skim it before animation,
blending, or layering work.
