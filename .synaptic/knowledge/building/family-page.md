---
description: "How to turn a finished mob or family design into a page people enjoy, light enough to live in the brain"
type: playbook
status: draft
updated: "2026-12-28"
tags: [building, mobs, docs]
---

# Family page

For a design that is already decided. Still choosing: [mob recipe](mob-recipe.md). Example to copy: [megafauna](megafauna-family.md).

## Two versions, one truth

| | The card | The showpiece |
|---|---|---|
| What | one Markdown note with diagrams | one HTML file with pictures and motion |
| For | every chat, and reading on GitHub | showing people |
| Weight | a few KB | megabytes |
| Lives | here, linked from the [index](_index.md) | **outside the repository**, sent as a file |
| When | always | only if he asks |

**The card is the truth.** If the two disagree, the card wins and the showpiece is built again. Never read a showpiece to learn a rule: it is nearly all picture data.

Why the showpiece stays out: GitHub accepts the size (it warns at 50 MiB and blocks at 100), but shows an HTML file as code, not as a page, and every rebuild stays in the history for ever.

## The card, in this order

1. **State**, one line: idea, tested with boxes, or in the game. Never let a plan read like a feature.
2. **One table:** each animal, its trait, and how you meet it wild, taming, riding and young. An empty cell is a hole in the design, not in the page.
3. **One diagram per cycle.** Copy the block from the example and change the words. Top to bottom (`TB`): sideways, the words are too small on a phone. At most six boxes, two to four words each, and the last arrow goes back to the first box. It does not close: it is not a cycle, write a sentence.
4. **Signals:** what each one leaves and reads, in the words of [mob families](mob-families.md).
5. **What is not known**, and links to the science sheets. Do not copy facts from them.

Under 900 words. Longer: a detail belongs in the note of its animal.

## The showpiece, if he asks

1. Write the card first. Take every rule from it; invent none.
2. Open with the animals, then the cycles, then folded details.
3. Everything inside the one file, so it opens without internet. Per animal: one still, one short loop. WebP, about 100 KB each; the whole page under 5 MB.
4. Say which pictures are models and which are the game.

## Before handing over

- [ ] Every link in the card opens, and it is in the index.
- [ ] Every diagram draws: look at the note on GitHub after the push.
- [ ] No names, chats or paths of anybody's computer. The repository is public.
- [ ] Showpiece only: opened at phone width, nothing sticks out sideways, and it works with the network off.
