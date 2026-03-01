\# Humor Classification in \*Friends\* Dialogues

\#\# Annotation Guidelines v1.0

\---

\#\# Task Overview

Your task is to classify utterances from the TV series \*Friends\* by the type of humor they contain (if any). Each annotation unit is a single utterance.

\*\*Your job:\*\* For each utterance, select one label from the drop-down menu in the annotation tool. You may optionally add a note to explain your reasoning, especially for borderline cases.

Each utterance receives \*\*exactly one label\*\*. Choose the most dominant humor type.

\---

\#\# How to Use the Annotation Tool

The tool loads a JSON file containing utterances to annotate. For each utterance, you will see:

| Field | Description |

|-------|-------------|

| \`prev\_speaker\` | The person who spoke just before — for context only |

| \`speaker\` | The person who said the target utterance |

| \`line\` | The utterance you need to label \*(this is what you are annotating)\* |

| \`next\_speaker\` | The person who speaks right after — for context only |

Use the \*\*drop-down menu\*\* to select a label (\`annotation\_tag\`). Optionally fill in the \*\*notes field\*\* (\`annotation\_note\`) for edge cases or uncertainty. The tool exports your completed annotations as a JSON file in the same format.

\---

\#\# Labels

\#\#\# 1\. \`sarcasm/irony\`

The speaker says the \*opposite\* of what they mean to express mockery, frustration, or irony. The literal meaning clearly contradicts the intended meaning.

\> "Julie\! Julie, isn't that great? I mean, isn't that just kick-you-in-the-crotch, spit-on-your-neck fantastic?" — \*Rachel\*

→ The exaggerated praise is clearly intended as bitter sarcasm, not genuine excitement.

❌ Do NOT confuse with \`teasing/banter\` — \`sarcasm/irony\` is about ironic inversion, not necessarily targeting another person.

\---

\#\#\# 2\. \`pun\`

Humor based on \*wordplay\*, double meaning, lexical ambiguity, or phonological similarity.

\> "I need to get some Richard." — \*Monica\*

→ "Richard" functions as a wordplay / double entendre in context.

❌ Do NOT label as \`pun\` if the ambiguity appears unintentional or produces no clear humorous effect.

\---

\#\#\# 3\. \`teasing/banter\`

Humor \*directed at another character\* through mockery, playful insult, or exaggerated criticism. The target is someone other than the speaker.

\> "(voice-over) Oh, and then Monica joked that she wouldn't go out with a guy like Chandler..." — \*Joey\*

→ Monica is playfully mocking Chandler by suggesting he is not dateable.

❌ If the speaker targets themselves → use \`self-deprecating\` instead.

\---

\#\#\# 4\. \`self-deprecating\`

The speaker makes fun of \*themselves\* — turning their own flaws, failures, or embarrassing experiences into humor.

\> "Yeah. Let's see, my Mom had killed herself, and my Dad had run off, and I was living in a Gremlin with a guy named Cindy who talked to his hand." — \*Phoebe\*

→ Phoebe recounts her tragic past in a deadpan, humorous way that invites the audience to laugh at her own misfortune.

❌ Do NOT label if the self-criticism appears sincere or emotionally distressed rather than humorous.

\---

\#\#\# 5\. \`other\`

Humor is clearly present but does \*not\* fit any of the four specific categories above. Includes: situational humor, observational humor, absurdity, incongruity, deadpan, exaggeration, character-based humor.

\> "Look who I found standing outside of the Szechwan Dragon staring at a parking meter." — \*Ross\* \*(observational humor)\*

→ The image of someone staring at a parking meter is inherently funny without targeting anyone or relying on wordplay.

\> "Because I don't work at the Szechwan Dragon." — \*Monica\* \*(incongruity)\*

→ The reply is technically logical but absurdly literal, creating humor through unexpected reasoning.

\> "Does it have to be a whole day?" — \*Joey\* \*(deadpan)\*

→ The understated delivery of an absurd question creates humor without irony or a specific target.

✅ Use this label only after ruling out \`sarcasm/irony\`, \`pun\`, \`teasing/banter\`, and \`self-deprecating\`.

\---

\#\#\# 6\. \`none\`

The utterance contains \*no humor\*. It is purely informational, functional, or emotional.

\> "Did not, she did not wink at you..." — \*All\*

→ A straightforward denial with no comedic intent detected in the text.

❌ If humor depends entirely on physical gestures or visual gags not reflected in the text, label as \`none\` and add a note.

\---

\#\# Decision Rules

\- Assign \*\*exactly one label\*\* per utterance.

\- If multiple humor types seem present, assign the \*\*most dominant\*\* mechanism.

\- Use \`prev\_speaker\` and \`next\_speaker\` only as context — your label applies to the \*\*target utterance only\*\*.

\- If humor is present but the mechanism is unclear → \`other\`.

\- If humor relies entirely on physical action not described in the text → \`none\` \+ note.

\- If you are unsure, use the \`annotation\_note\` field to explain.

\---

\#\# Quick Reference

| Situation | Label |

|-----------|-------|

| Says the opposite of what they mean | \`sarcasm/irony\` |

| Wordplay or double meaning | \`pun\` |

| Mocking or joking at someone else's expense | \`teasing/banter\` |

| Making fun of themselves | \`self-deprecating\` |

| Funny but doesn't fit above categories | \`other\` |

| No humor detected | \`none\` |

| Pun embedded in a tease → primary mechanism | \`teasing/banter\` |

| Humor depends on physical action not in text | \`none\` \+ note |

