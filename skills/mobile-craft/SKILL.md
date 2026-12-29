---
name: mobile-craft
description: >-
  Build and polish Android and iOS apps the user's way: usability first, then beauty. Things unfold
  from what was touched, nothing jumps, the keyboard never moves a page twice, haptics have meaning,
  the battery lasts, and every moving change is filmed frame by frame before it is reported. Covers
  choosing a stack, screen and gesture design, springs and transitions, Nielsen's heuristics for
  phones, onboarding, notifications, background work and trying builds on a real phone. Use when
  planning, designing, building, animating, reviewing, optimizing or fixing any mobile app or home
  screen widget (Jetpack Compose, Compose Multiplatform, SwiftUI, React Native, Flutter), and when
  something in one feels jumpy, ugly, bloated, slow, too dramatic or drains the battery.
---

# Mobile craft

How the user wants phone apps built. The bar is an app they prefer over the market leader after a week:
quick with one thumb, calm, and with animations that explain what happened. Usability comes first, looks
right after it, and neither is a later phase. The project's own guides win where they disagree.

The numbers here come from an Android app in Compose, tuned on a real phone. Notes on iOS come from Apple's
platform rules and were not tried in a project yet. Check them there, and correct this file when they are wrong.

## The rules

1. **Nothing jumps.** What appears, leaves or changes size animates, and its neighbors move along. No layout
   changes at the end of an animation, no blank frame, no content that shifts because a line above it came or
   went.
2. **Things come out of what was touched.** A panel grows from its title, a card becomes its page, a question
   opens below its button, and each goes back the same way. Avoid stock bottom sheets, dialogs and menus: they
   appear far from the finger and look like another app.
3. **One look, one motion, one feel.** Colors, icons, shapes, springs and haptics come from one shared place.
   A screen names none of its own. When one thing changes, look for its siblings in the whole app.
4. **No bloat.** Each button, label, setting and tab earns its place. Remove what repeats: an icon for what its
   whole row does, a second way to the same thing on one screen, a button that has nothing to show here.
5. **Quiet by default.** An offline server or a retry is normal, not an alarm. Say what the person can do, in
   their words. The app does nothing by itself that they would have to undo.
6. **What someone wrote is never lost.** It survives a call, a rotation, a dead process and a lost connection.
   A message whose fate is unknown comes back to them. It is never sent twice.
7. **The phone can sleep.** No timer, animation or connection runs for nobody.
8. **Build the finished thing.** No MVP, no stub, no "later". Leave out whole features instead of halves.

## Before building

- **Ask what annoys them in the apps they use now.** That list beats any feature list. Then read real complaints
  about the best competitors (store reviews, forums, issue trackers) and design against both.
- **Try the riskiest part on the phone first**, before the screens: typing, camera, a radio, a long list. Give
  the user numbered things to try, and take their numbered answers as the specification.
- **Stack.** Kotlin with Compose Multiplatform when Android comes first and iOS should stay open: native
  speed, and one set of screens. SwiftUI when it is only for iOS. Put protocol, parsing or heavy logic in a core
  without UI (shared Kotlin, or Rust through UniFFI) so tests reach it. Keep platform APIs out of shared code by
  compiling the iOS target in every check, which needs no Mac. Look up current versions before choosing.
- **Repository:** the `project-kickoff` skill. Add a script that captures and films the app in the first week.

## Design a screen

- Name the one thing the person came for. It is reachable with a thumb, visible without scrolling, and done in
  one tap where possible. What they need rarely unfolds from it.
- Draw the hard states with the easy one: empty, loading, offline, very long text, one item, a hundred items,
  keyboard open, large text, light theme, narrow phone.
- Show what is known at once, then update it. Load what the next tap needs before it comes. A spinner is for
  what truly cannot be known yet, in the place where the answer will stand.
- Gestures speed up what a visible control also does. Hint at them where they apply. A held finger shows what
  it is about to do, above the finger, with its progress. Letting go early does nothing.
- Align edges, centers and gaps, and measure them in a capture. Uneven gaps between three icons are the kind of
  thing this user sees at once.
- Check the screen against [the ten heuristics](references/heuristics.md) before you call it done.

## Make it move

Read [motion.md](references/motion.md) before writing an animation, gesture or haptic. It has the springs, page
turns and touch effects that worked, and why others looked wrong. In short: springs for what a finger moves or what
lands, no swing for text and for what closes, one haptic per gesture at the moment it takes effect.

**Haptics are part of the first version**, not of the polish. Menus, tabs, pages that open and close, switches and choices
all have one. Take them from the table in motion.md, and check each control with `scripts/phone feel`.

Everyday moves are quick and subtle. Save spectacle for one or two moments, such as unlocking. Here the user likes
to iterate: offer a few different ideas in words, build one, and take a rejected one out fully before the next.

**Delight** is small and never in the way: a mark that springs when its state changes, a row that follows its
neighbor, an app icon in the theme's colors. An easter egg may hide in the logo, with real physics and depth, no
cost in battery, and no mention in the docs.

## Work with the user

1. **Take feedback as a class.** "Opening panes has no haptic" means: go through every gesture. "This text jumps"
   means: find why, and fix every place with that cause.
2. **Find the cause of a visual bug in its frames.** Film it, read the frames in between, and explain which state is
   wrong. Do not tune durations until it seems gone. If the user still sees it, believe them and look elsewhere.
3. **Try it in the running release build**, see [Verify](#verify).
4. **Bring each finished step to their phone** and say what to try, in a short numbered list. Say what only a real
   phone shows: haptics, speech, camera, real keyboards, deep sleep, battery.
5. **Commit each green step** with its user docs, as the project's rules allow.
6. **Ask before removing something visible**, even for performance. Measure first what it costs.
7. **Have opinions.** Asked "should we?", give a verdict and the reason, also when it is no. When a design stays
   wrong after two rounds, compare several real captures, or get second opinions on them if the user wants that.
8. **Report lightly**: what changed, what was tried, what was not. No drama.

Follow behavior across a day, not just a screen: what happens if they start something, leave the phone on the table,
come back on another network, or do it on the computer instead?

## Verify

`scripts/phone` drives an Android emulator: it lists what is on the screen, taps by name, captures, films as a sheet
of the frames that differ, and counts drawn frames. Run it without arguments for its commands. It refuses a real
phone unless you allow it. For iOS it needs a Mac:
`xcrun simctl io booted screenshot a.png` and `xcrun simctl io booted recordVideo a.mov`.

- **Look at every capture yourself.** For motion, each frame in between has to look intended, both ways, also when
  interrupted halfway and with the keyboard open.
- **Hit every surface:** keyboard closed, open and moving. App resting, killed and restarted. Link lost in the
  middle. Old and new servers. Light theme, large text, TalkBack or VoiceOver names, animations off.
- **Test rules without UI.** Put what decides (when to notify, how far a pinch holds, what a gesture means) in plain
  types with unit tests. Screens only draw them.
- **A screen on which nothing moves draws no frames.** Count them, and know what draws the rest. Then measure the battery with the screen off.
- **Do not overload the computer.** An emulator beside a build can fill its memory. Run one at a time, with a limit,
  and take the emulator down when you have looked.

Traps that cost hours are in [pitfalls.md](references/pitfalls.md). Read its section before you touch the keyboard,
lists that animate, notifications, background work, haptics or a release build.
