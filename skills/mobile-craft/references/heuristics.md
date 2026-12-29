# Nielsen's ten heuristics on a phone

Walk through the main task on the running app once per heuristic, and write down what fails with a severity: 0 no
problem, 1 cosmetic, 2 minor, 3 major, 4 must be fixed before anyone uses it. Fix 3 and 4 at once. In this
user's apps 1 counts too: small flaws are what they notice.

| Heuristic | Ask on a phone | Typical failure |
| --- | --- | --- |
| **1. Visibility of system status** | Did every touch answer within 100 ms? Can I see what is running, sent, waiting, or old? | A button that does nothing while the model loads. Text that is swapped in place without showing that it was written |
| **2. Match with the real world** | Would the person use these words? Does a thing move the way it would if it were real? | `No route to host (os error 113)` instead of "Off or out of reach". A tab named after the protocol |
| **3. User control and freedom** | Is there a way back from everything, by the system's back gesture too? Can I stop it, close it, undo it? | An app in the background without a way to stop it. A dictation without cancel |
| **4. Consistency and standards** | Same thing, same look, place, motion and haptic? Does the platform's habit still work? | One dialog that slides from the bottom while all else unfolds. Two buttons for one action on a page |
| **5. Error prevention** | Can a slip do harm? Is what cannot work shown as such before the tap? | A keyboard that corrects `htop` to `stop`. A session offered that cannot be opened |
| **6. Recognition rather than recall** | Is what I need on the screen: last used, suggestions, names instead of ids? | A command written yesterday that has to be typed again |
| **7. Flexibility and efficiency** | Is there a quick way for the hundredth time, found without a manual? Does it remember my choice? | The mode of typing that resets each time. Three taps for the daily action |
| **8. Aesthetic and minimalist design** | What can go? Does each line help now? | A settings page filled by a list of themes. An icon on a title that is a button itself |
| **9. Help people recover from errors** | Does it say what happened, whose turn it is and offer the next step in place? | "Couldn't do it" without a reason. An error that takes what was written with it |
| **10. Help and documentation** | Is a hidden gesture hinted at once, where it applies? | A long press that nobody finds. A tour before the first use |

## Beyond the ten

- **One thumb.** Frequent actions sit in the lower half. The top may name things, but what is there can also be reached
  by a pull or swipe.
- **Interruptions are normal.** A call, a lock, a tunnel, a dead battery. Coming back shows the same place, with news
  marked as such.
- **State the difference between unseen and seen.** Something finished stays marked until someone looked at it, on any
  device.
- **Asking.** Request a permission when it is first needed, next to the reason. Never at the start.
- **The first minute.** The first screen offers the one step that makes the app useful, without an account if possible.
  Scanning a code beats copying a key.
- **Settings.** A setting is for a real difference between people. Before you add one, look for a behavior that fits
  both, or remember what they last did. Long choices unfold.
- **Lists that people scan.** Group by what they act on (needs me, done, running, idle), latest first, and offer a filter
  only where there is more than one screen of it.

## Accessibility is part of done

Name every icon button by what it does. Give custom drawings roles, states and actions, and hide decoration. Gestures
need another way in. Text stays readable at 200 %, contrast is at least 4.5:1 in every theme, and color never carries a
meaning alone. A thing that the emulator script cannot find by name has none for a screen reader either.
