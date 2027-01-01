---
description: "How a big release is told on its page: the order of the text, with a template"
type: playbook
status: draft
updated: "2027-01-01"
tags: [building, release]
---

# How a big release is told

**Big:** two or more new things to try. A preview, a fix or a test is not: its one line in `tools/NEXT.md` is enough, and nothing below concerns it. One exception: a small version may carry the text of a big one that went out untold.

Two people's work goes out in one release, and every commit has the same author. So the text says whose each thing is.

**The order:** what it is, the big things, the small ones, the technical part. Up to "Smaller things" at most 200 words: it is read on a phone in under a minute. Headings and short lists, no tables. A pull request is described in the same order.

**Where it goes:** into `tools/NEXT.md`, the changelog line above the `---`, the rest below. `raise_version.py` puts the line into `CHANGELOG.md` and the rest into `tools/ANNOUNCEMENT.md` under its number; `release.py` makes it the text of the page and adds how to install. To read it before the push: `python3 tools/release.py notes` writes only `dist/notes.md`.

```markdown
The changelog line: what changed, in one paragraph. Untested in game.
---
**The release in one sentence.** One or two more: what it feels like, and what nobody has tried yet.

## The big things
- **Name** · whose. What the player notices. *Try:* where, by the names in the menu.

## Smaller things
- **Name** · whose. One line.

## Good to know
- What looks like a fault and is not; what an old world does not get.

## Technical details
**Tested, and how**
- Mock tests, official server, in the game: three different things, each with its figure. "Nothing" is an answer.

**If you work on the pack, you may run into this**
- Shared files that changed, a step that is new, a test that fails for a known reason.
```

Something newer than the last release, in a text that also tells older things: its own heading, "New since X.Y.Z", before the big things.
