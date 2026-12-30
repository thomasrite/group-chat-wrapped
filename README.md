# Group Chat Wrapped 2026

Two things for your WhatsApp group: a short, very sweary film and a stats page to argue about. Five awards with an agonising pause before each name, one optional favourite message and a soundtrack. Up to 45 seconds. The samples below are fictional.

<table><tr>
<td valign="top"><img src="https://raw.githubusercontent.com/thomasrite/group-chat-wrapped/preview/demo/wrapped.gif" width="288" alt="Animated sample of the film, with a pause before each winner"></td>
<td valign="top"><img src="examples/stats.png" width="288" alt="A sample stats page: messages per person, swears, laughing emojis and four highlights"></td>
</tr></table>

**[Download the sample film with sound](https://github.com/thomasrite/group-chat-wrapped/raw/preview/demo/wrapped.mp4)** · **[Download the project ZIP](https://github.com/thomasrite/group-chat-wrapped/archive/refs/heads/main.zip)** · **[Copy the prompt](PROMPT.md)**

> **Before you use it:** this is a joke, for adults. The awards are rude and the counts can be wrong, so don't use them as evidence of anything. Get everyone's OK before you use or share a chat. We never receive your chat or your results. If you use an AI, its own privacy rules apply. You're responsible for what you make and share.

**Your chat stays out of GitHub.** Never put messages, real names, screenshots or results in the repository, issues or pull requests. Use a fictional example if reporting a bug. The renderer has no network calls or analytics. If you attach your export to a cloud AI, that provider gets the whole file, even messages outside 2026. Get everyone’s agreement first. Use the local route for sensitive chats.

## Make yours with an assistant

1. Export one group from WhatsApp **without media**. Save its TXT or ZIP outside this repository.
2. Give a code-capable assistant the separate chat export and [this project ZIP](https://github.com/thomasrite/group-chat-wrapped/archive/refs/heads/main.zip). Some assistants can fetch the project from a link, but attaching it is safer. Paste in all of [the prompt](PROMPT.md).
3. You get back a film and a stats page. The assistant picks the awards, highlights and jokes that suit your group. It can't change the numbers. Ask for **Exact** if you want the stock version. Review both before sending them to your mates.

In WhatsApp, send the stats page in HD or as a document so the small text stays sharp.

The model needs Python, Pillow, video encoding and file delivery. A link alone doesn't grant access to WhatsApp or guarantee video support. This project is independent of WhatsApp and the AI providers.

## Run it privately on your computer

Use Python 3.10 or later. In a terminal in the extracted project folder, install the dependencies once. If you have FFmpeg with libx264 on PATH, you can install just Pillow. Use python3 or py in place of python if needed.

```sh
python -m pip install -r requirements.txt
python wrapped.py --demo --out demo.mp4
python wrapped.py --chat "../chat.txt" --order uk --out "../my-wrapped.mp4"
```

Use `--order us` for month-first dates. Year-first dates are also supported. Replace the example filename with the file path, in quotes. A ZIP should contain one text file or a single _chat.txt. The text limit is 50 MiB. The output is 720 × 1280 H.264, 24 fps, AAC audio. Use a fresh output name for each run. The stats page is saved beside it, as `my-wrapped-stats.png` here. Name it yourself with `--stats`, or skip it with `--no-stats`. Add `--mute` to omit music. Preview both before sharing. There is no automatic posting.

## Check it before making a film

```sh
python wrapped.py --chat "../chat.txt" --order uk --inspect
python wrapped.py --chat "../chat.txt" --order uk --preview-only --board "../preview.png"
python wrapped.py --chat "../chat.txt" --order uk --preview-only --stats "../stats.png"
```

Inspect outputs numbered scores without sender names or quotes. Private options below print sensitive data to your terminal. Avoid shared screens, synced folders, logs and public notebooks.

## Names, punchlines and a real favourite

People appear by first name, taken from the export. Two Toms become Tom P and Tom R. Someone who isn't in your contacts may only have a phone number, so shows as Mate 3 or similar until you add their name below. Use `--anonymous` to hide everyone's name. Run with `--private-review` to see the **private** ID key and up to five shortlist entries in the form [people laughing, sender ID, line]. The quote number is its position in the list, starting at 1. Run with `--context` only to review examples for a personalised edit. Run with `--facts` to see the names, every statistic found and the words your group uses most. None of these options sends data elsewhere.

Create a small UTF-8 edit file outside the project. Every field is optional. Only use categories with scores. The example assumes beg and cool qualified.

```json
{
  "names": {"1":"Tom","2":"Maya"},
  "pick": ["beg","cool"],
  "lines": {"beg":"They saw the first one, mate."}
}
```

Add `"quote": 1` inside the object only after checking the first candidate and getting permission. Nicknames up to 18 characters, punchlines up to 66. Stick to Latin text and no emoji in graphic elements. Unsupported glyphs stop the render. The editor can't override scores. Keep the same edit file, date order and export together privately to reproduce a personalised cut.

### Tailor the stats page

Add a `stats` object to the same edit file. Everything in it is optional.

```json
{
  "stats": {
    "title": "The|damage",
    "order": ["swears","board","laughs"],
    "titles": {"swears":"Wash your|mouths out"},
    "notes": {"board":"Someone check on Priya."},
    "picks": [
      {"words":["pint","pints"], "title":"“Quick|pint”", "note":"Not one of them was quick."},
      {"fact":"quiet", "note":"Best week of the year."}
    ]
  }
}
```

A `|` splits a heading into upright and italic. Each half can be 20 characters, notes 64 and highlight notes 48. `picks` takes up to four, each either a `fact` from [the list](AWARDS.md#the-stats-page) or `words` to count, with every spelling you want included. The figures always come from the export.

```sh
python wrapped.py --chat "../chat.txt" --order uk --edit "../edit.json" --board "../stills.png" --out "../final.mp4"
```

## What counts

See [the twelve award rules](AWARDS.md). Only recognised local timestamps from 1 January to 31 December 2026 count. Common English Android and iPhone exports. Awards read the first line of each message. The stats page reads all of it. Duplicate display names, unusual system notices and truncated exports can skew the results. Check the observed dates. They do not prove completeness. A small chat may have fewer awards. For reliable results use an original chronological export.

## Reproduce the design

All rendering uses the same Python code, bundled fonts, shapes, animation timings and original music. Exact mode uses no language model decisions. AI-written jokes may vary. Reuse the same inputs, release, dependencies and encoder for the closest match. Different OS or codec builds can change individual pixels or file bytes.

Run `python -m unittest discover -s tests -v` for the offline tests. The fixture uses made-up lines. The demo uses [fictional data](examples/sample.json). No API keys or installer scripts.

Code and artwork under MIT. Original generated instrumental bundled for the films under the same terms. DM Sans, DM Mono and Fraunces are bundled with their separate SIL Open Font Licences in assets. Made by [@thomasdomais](https://x.com/thomasdomais).
