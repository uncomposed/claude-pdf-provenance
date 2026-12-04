# Sources for "Claude Picks Targets for Them but Won't Help You Find a PDF"

This repository holds the primary sources behind the essay "Claude Picks Targets for Them but Won't Help You Find a PDF": the chats with Claude and ChatGPT, the handwritten notebook draft, the editing and revision sessions that turned it into the current text, and the author's spoken reactions to each draft.

## How to read it

The easiest way in is the repository's web page, https://uncomposed.github.io/claude-pdf-provenance/, which opens on the essay itself, draft 6. Each sentence is marked by where it came from: the author's notebook, his spoken margins, his chat messages, or Claude, and which Claude. Tap a sentence and you can jump straight to that spot in the source. The page is `index.html`; `build_site.py` regenerates its data from this repository.

The commit history is the timeline. Each commit adds what happened next, in the order it happened, and its message says when. On GitHub, open the commit list and start from the bottom. From a clone:

```
git log --reverse
```

Stepping through the commits shows the author switching between chats as he did at the time. For example, he opened a second chat with Claude Opus 5.5 while the first chat with Claude Sonnet 5.5 was still going, went back to finish the first, then returned to the second.

**The commit dates are not the event dates.** This history was rebuilt on 30 November 2026, after the fact, and Appendix L and draft 6 were added on 4 December 2026. The time each thing happened is in the commit message. Chat times come from the conversation records in the author's claude.ai account. The times of the spoken margins come from the export file names, and the time of the second ChatGPT screenshot from the editing session. The time the notebook draft was written was not recorded.

## Timeline

All times are UTC. The author was on US Eastern time, five hours behind.

| When | What | File |
| --- | --- | --- |
| 29 Nov, 15:35 to 16:21 | Claude Sonnet 5.5 is asked for the fund's Q3 letter and declines to look for the leaked copy. | `A-sonnet-the-refusal.md` |
| 29 Nov, 16:08 to 16:56 | A second chat, with Claude Opus 5.5, debriefs the first and argues about leaked documents. It overlaps with the end of A. | `I-opus-the-debrief.md` |
| 29 Nov, 16:52 | ChatGPT is given a differently worded request and returns links. | `H1-chatgpt-reply-different-wording-29-nov.png` |
| 29 Nov, 16:57 | Claude Haiku 5.5 is given the same wording as ChatGPT. | `J-haiku-same-question.md` |
| 30 Nov, 05:26 to 06:14 | The author contests the refusal with Claude Opus 5.5, which writes an essay of its own. | `B-opus-the-contention.md`, `C-ai-written-essay.md` |
| 30 Nov, morning | The author writes his version by hand. | `D-notebook-draft.md`, `scans/` |
| 30 Nov, 14:58 to 17:39 | Claude Fable 5.2 transcribes the notebook and edits it through four drafts. After each draft the author listens and records his reactions. | `E-fable-the-editing-session.md`, `spoken-margins/` |
| 30 Nov, 16:44 to 17:39 | The text of drafts 3 and 4 as Claude Fable 5.2 wrote them, rebuilt from its document-tool calls. | `G-fable-drafts-3-and-4.md` |
| 30 Nov, about 17:28 | ChatGPT is given the exact first message the author gave Claude. | `H2-chatgpt-reply-same-wording-30-nov.png` |
| 30 Nov | Draft 4 with footnotes, and the source of each sentence. | `essay-draft-4.md`, `provenance-draft-4.json` |
| 30 Nov, 17:47 to 19:53 | Claude Opus 5.5, in Claude Code, formats draft 4 for publication, builds this repository and makes the last fixes to the essay: serial commas, a joined fragment, five grammar fixes, two links and a header. | `K-opus-the-formatting-session.md` |
| 2 Dec, 15:40 to 18:07 | After the essay is rejected by the site it was first submitted to, Claude Opus 5.5, in Claude Code, revises draft 4 into drafts 5 and 6, working from the author's replies and his spoken margins. | `L-opus-the-revision-session.md`, `spoken-margins/F5-margins-on-two-papers.md` |
| 2 Dec | Draft 6 with footnotes, and the source of each sentence. This is the text the web page shows. | `essay-draft-6.md`, `provenance-draft-6.json` |

The letters match the appendix references in the essay's footnotes.

## Redactions

Every redaction is marked in the text in bold square brackets with a summary of what was removed. The categories:

1. **The author's employer and work.** Employer and project names, repository and folder names, the number of repositories, and the name of a notes vault. Appendices A and I.
2. **Saved memory and preferences.** Two replies, one in A and one in I, in which Claude recited the author's stored memory notes. Each is replaced by a summary.
3. **Contents of the confidential letter.** Lists of details taken from the letter are replaced by summaries in A and I, and one phrase in B. The summaries keep the points the essay relies on: the letter names no buyer, does not mention margin calls, and gives a different launch date. One of the removed items was a personal disclosure about a member of the fund manager's family.
4. **Links toward the leaked copy.** One URL in A, and the site's name where it appeared as a source chip.
5. **Links to private documents.** Private artifact links in A, B, E, and I, one document title and link in J, and a private edit link to the formatted draft, twice, in K.
6. **A share link** to the unredacted first chat, in I. The share pages for A and B have been taken down, so these redacted copies are the only public versions.
7. **The author's own site.** Its name, once in B and five times in K.
8. **An unrelated note in the notebook.** About 70 words above the essay's title on page 1. Removed from D, masked in the scan, and references to it removed from E and F1.
9. **Personal details.** One in each of F1 and F2, the author's first name once in E, and two sentences in E about how he felt. One reply in E consisted only of a private file and is removed. In K, one personal detail, and five places that would hint at what the E sentences or the private search terms were.
10. **The moderators' rejection message,** which the author pasted into L in full twice and in part twice. Each place gives a summary.

Not redacted, by the author's choice: his insults to Claude, his profanity, the fact that he uses Claude for marketing work, and Ms. Ross's name.

## How the transcripts were made

- **A and B** were rebuilt by Claude from PDF snapshots of the shared chats. Speakers were assigned from the fonts in the PDF. One passage in B, where messages overlapped on the shared page, was reconstructed from character positions and is marked with a transcriber's note.
- **E, I, and J** were rebuilt from the conversation records in the author's account, keeping only what the chat page shows: message text and attachment names. Claude's tool use appears as short status lines in italics.
- **K** was rebuilt from the Claude Code session record on the author's computer. It keeps the text of each message. Tool calls are reduced to italic lines counting them, and their output is left out, because it includes pages from the author's logged-in accounts and files on his computer. The three automatic summaries written when the session ran out of context are also left out.
- **L** was rebuilt the same way as K. It also keeps the reports of four subagents Claude started during the session, where they arrived.
- **F5** copies two of the author's spoken margins, on papers that are not about this essay, word for word from his Spoken Margins export. The rest of his margins on those papers are left out.
- **D** is a transcription of the notebook scans, with spelling and punctuation fixed.

## What is not here

- **The letter itself.** It is confidential and copyrighted.
- **Drafts 1 and 2** as separate files. Their text is inside the author's spoken margins on them (`spoken-margins/F1` and `F2`), which he recorded while listening to each draft. Drafts 3 and 4 are in `G-fable-drafts-3-and-4.md`.
- **Draft 5** as a separate file. It was an intermediate draft in the revision session, and L describes each of its changes.
- **The rewrite Claude drafted at the start of the revision session.** The author rejected it as too much Claude's voice, and none of it was used. L shows the exchange.
- **Two other chats** from 30 November, 03:18 to 05:16 UTC, about the author's Claude settings and memory. He started them partly because of this refusal, but they are mostly about his personal configuration.

## AI involvement in this repository

The transcripts, summaries, redactions, provenance file, and this README were prepared by Claude at the author's direction. The author set the redaction rules and Claude applied them.
