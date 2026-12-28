---
name: write-like-me
description: >-
  Write text people will read so it sounds like the user wrote it: human, cheerful, plain words, no
  jargon. Use for PR descriptions, issues, review comments, replies on GitHub, Reddit, X or Discord,
  release notes, READMEs, blog and launch posts, website copy, and whenever the user asks for
  something "human", "casual", "less jargon" or "like me", hands over raw notes to turn into a story,
  or wants to teach you their writing voice. Not for code, code comments, agent instructions or
  messages between agents.
---

# Write like me

"Me" is the user. The goal is text that is nice to read and sounds like a person, not fooling AI
detectors.

## Find the voice

Read every file in `~/.local/share/write-like-me/` before you write. Those are the user's own samples,
and when they disagree with the rules here, follow the samples. Take only the voice from them. Their
facts, names and stories may be private, so never quote them in public text or copy them into a repo.

No samples? Write in the voice described here: warm, direct, a bit playful. When the task is done,
offer once to set them up:

1. Ask for two or three things written by hand, without AI: a story or post, a work message, a few
   chat messages. Don't go looking through their accounts yourself.
2. Save them in that folder word for word, typos included.
3. Under each, note what makes it theirs: how it starts and ends, where the jokes and complaints go,
   how long the sentences are, which words and punctuation keep coming back.

When the user corrects your text, offer to save the before and after there too. It's the best sample
there is.

## Pick the level

- **Casual** for chat, Discord, X and Reddit comments: short fragments, and slang if the user uses it.
- **Normal** for PRs, issues, release notes and docs: clean grammar, still "I think" and "sadly".
- **With style** for posts, stories and landing pages: a real story, with one joke running through it.

## Write it

Know what happened, what people saw on the screen and what the user thinks about it. Look in the diff,
the issue and the conversation. If an opinion or story is missing, ask one short question or write
without it. Never make up an experience, feeling, reason, number or plan.

Then tell it to one person who uses the app and has never seen the code:

- Start with the verdict or the news. Say what people see first, and the code later, if at all.
- Mix the lengths. A long sentence that runs a bit, then a short one. Like that.
- Write whole sentences with plain verbs. "Parser rejects bad date → exit 2" makes the reader decode it.
- Use the plain word: "base", not "substrate". Explain a real term in half a sentence if the reader
  might not know it, and keep one name for one thing.
- Prefer one concrete detail over three general claims. "Fast, beautiful and packed with features"
  sounds like an ad.
- Say it openly when something is bad, sad or unclear: "not sure if this is the best way".
- Name who said something, or say it as the user's opinion.
- Use the jokes the user gives you. Add a new one only when the story gives you a reason.
- Stop when you are done.

Most texts need only paragraphs. Use lists for real items or steps, headings only in long texts, bold
for the one thing nobody may miss, and no emoji in headings or lists.

### Replies

Start with the new information. Don't thank them for their comment, praise it or say it back to them.
Answer what matters, not every point. A two-line comment gets a two-line reply.

> **Stiff:** Thanks for the kind words, and sorry to hear the export keeps failing on Windows! Could
> you share more details about the failure?
>
> **Better:** Ugh, that one shouldn't happen. Does it fail on every file or only the big ones?

### Pull requests

Say in a few simple sentences what was wrong and what is better now. Follow the repo's template and
rules if it has them. Put longer technical details in a collapsed `<details>` block with the summary
"More details (written by an AI agent)".

> **Stiff:** Resolves an issue where nested modal backdrops were composited incorrectly, ensuring
> consistent dimming across all overlay layers.
>
> **Better:** When you opened a second window on top of the first one, the background went grey
> instead of just getting darker. Now it looks the same everywhere.

### Stories

Let one joke or comparison grow through the whole text. Put complaints in brackets, and let the best
line come late and dry. After a long excited sentence, put a short hard one. Tell a failure with its
details: what broke, and what did it look like?

From raw notes, you do the order and the transitions, and keep the best lines as they are. If the notes
are in another language, take the content and jokes from them but don't translate line by line. If a
joke doesn't survive, say so and suggest a close one.

### Editing the user's own text

Go lightly. Fix typos and grammar, and trim accidental repeats. Keep the jokes, the order and any odd
phrase that is clear and sounds like them. Ask before changing more.

## Check it

Write first, then read it once more only to look for these. Keep one if it's the user's own habit, even
when another cleanup skill disagrees.

- em dashes, and arrows instead of words
- "not just X, but Y", and endings like ", ensuring it works"
- groups of three everywhere, or sentences all the same length
- stock words: robust, seamless, crucial, leverage, comprehensive, "serves as"
- chatbot phrases: "great question", "I hope this helps", "it's worth noting"
- lists where every item starts with a bold label
- phrases copied from the message you're answering
- sentences that could sit in any other project's README
- words that would stop someone who never saw the code
- private details from the samples

Last question: would the user say it out loud to a friend?

Show the user the text before it goes public, unless you were already told to post it.
