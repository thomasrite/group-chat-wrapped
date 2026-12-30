# A roast with receipts

Only recognised messages in 2026 count. Order follows the export. Skip a category with no hits. A tie goes to the first of those people to appear in the year. The first five qualifying rows make the standard cut. These are patterns in a chat, not findings about a person.

| Edit key | Award | What counts |
| --- | --- | --- |
| beg | Biggest beg | One run of at least three consecutive messages from one person within ten minutes. A change of sender or gap above ten minutes resets the run. |
| cool | Most nonchalant prick | An immediate short reply like “fair” or “mad” to someone else's 40+ word message within ten minutes. See SMALL in score.py. |
| aired | Most aired | A question mark at the end of a message followed by at least six hours until the next counted message. The last message can't qualify. |
| night | Go the fuck to bed | Messages from 02:00 up to but excluding 05:00 in the export. |
| late | On my way, my arse | Messages containing “on my way”, “otw”, “just leaving” or “5 mins away” variants. Doesn't measure lateness. |
| planner | The group’s unpaid PA | Planning phrases such as “who’s free?” or “shall I book?” |
| solo | Talking to yourself | Sending another message within five minutes of your own question. |
| book | Weapon of mass discussion | Messages with at least 80 words on their first line. |
| revive | The grave digger | Sending the next message after two or more days of silence. |
| cash | The Monzo mafia | Phrases about repayment and bank details. |
| caps | Biggest bitch fit | Three or more words, 12+ letters, all cased letters uppercase. |
| mouth | Professional gobshite | Total recognised messages including media placeholders. |

## Let the model edit the jokes

In TAILORED mode `--context` prints up to three examples per winner with the last few messages, capped at 240 characters per message. IDs replace sender labels. The text itself is sensitive. The examples are partial and can be misleading. Don't show them in the film. Skip emergencies, health, bereavement, finances and sensitive exchanges. Omit a weak award, never quietly move it to another winner. Avoid generic insults. Target the behaviour. Prefer an understated observation someone would actually say in the pub. No hashtags, extra numbers, unapproved quotes or personal details. Use plain Latin text without emoji. If nothing is suitable, ask before continuing.

## The stats page

These counts read every line of a message, so they are separate from the awards above. Counts are per use, not per message: “fuck fuck fuck” is three.

| Part | What counts |
| --- | --- |
| Who never shuts up | Every recognised message, media included, for each sender. Someone who never posted isn't in the export, so can't appear as the quietest. |
| The swear jar | The words in SWEARS in stats.py, grouped by root, so “fucking” counts as fuck. Slurs are not listed or counted. Tame second meanings (a bloody mary) do count. |
| Actual laughs | Every 😂 and 🤣 in a message. “lol” and reaction taps don't count. |
| Highlights | Up to four, from the facts found or from words the model asks to have counted. |

The facts available, when the chat has them: duo, peak_hour, essay, quick, slow, streak, peak_day, peak_weekday, quiet, daily, morning, last, night, questions, sorry, deleted, links and media. Reply times are medians, ignore gaps over six hours and need 20 replies. A day starts at 5am for morning and last. A tie goes to whoever appeared first in the year.

The model picks what goes on the page and writes the words around it. It cannot change a figure. An unknown fact, or a word nobody said, stops the render.

## Message of the year

The optional shortlist counts distinct other senders posting laughter markers in an unbroken run within five minutes. It does not measure reaction taps. A non-laughing reply ends the run. The shortlist only considers 4–118 character first lines and excludes some common sensitive patterns. The filter will miss things. Review privately, check the original message in context and ask its author before including it. Ties keep the earlier line. A selected quote is taken from the export, never invented.
