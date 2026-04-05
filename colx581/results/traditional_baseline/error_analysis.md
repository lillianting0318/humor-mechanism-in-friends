# Error Analysis

Source: `results/traditional_baseline/traditional_baseline_final_errors.md`

Total errors: **101**

## Confusion Pairs

| True | Predicted | Count |
|---|---|---|
| none | other | 23 |
| none | teasing/banter | 14 |
| other | none | 10 |
| none | sarcasm/irony | 9 |
| sarcasm/irony | other | 8 |
| none | self-deprecating | 7 |
| none | pun | 5 |
| other | sarcasm/irony | 4 |
| teasing/banter | other | 3 |
| teasing/banter | none | 3 |
| teasing/banter | sarcasm/irony | 3 |
| other | teasing/banter | 2 |
| sarcasm/irony | none | 2 |
| pun | none | 1 |
| self-deprecating | teasing/banter | 1 |
| teasing/banter | self-deprecating | 1 |
| self-deprecating | none | 1 |
| other | pun | 1 |
| sarcasm/irony | teasing/banter | 1 |
| self-deprecating | sarcasm/irony | 1 |
| other | self-deprecating | 1 |

## Over-Prediction vs Under-Prediction

| Label | Missed (FN) | Wrong (FP) | Net |
|---|---|---|---|
| none | 58 | 17 | -41 |
| other | 18 | 34 | +16 |
| pun | 1 | 6 | +5 |
| sarcasm/irony | 11 | 17 | +6 |
| self-deprecating | 3 | 9 | +6 |
| teasing/banter | 10 | 18 | +8 |

## Errors by Speaker

| Speaker | Error Count |
|---|---|
| Chandler | 25 |
| Joey | 24 |
| Monica | 12 |
| Phoebe | 11 |
| Rachel | 11 |
| Ross | 10 |
| Julie | 2 |
| Phoebe Sr. | 2 |
| Guy | 1 |
| Marsha | 1 |
| Bonnie | 1 |
| Carol | 1 |

### Per-Speaker Confusion (Top 6)

| Speaker | Top Confusion Pairs |
|---|---|
| Chandler | none → sarcasm/irony (8), sarcasm/irony → other (5), none → self-deprecating (2) |
| Joey | none → teasing/banter (10), none → other (6), none → self-deprecating (2) |
| Monica | other → none (5), none → pun (2), sarcasm/irony → none (1) |
| Phoebe | none → other (2), other → none (1), teasing/banter → none (1) |
| Rachel | none → other (4), none → pun (2), none → self-deprecating (1) |
| Ross | none → other (3), other → none (3), teasing/banter → other (1) |

## Line Length Analysis

Average words in misclassified lines: **13.6**

| Bucket | Count | % of Errors |
|---|---|---|
| ≤3 words | 20 | 19.8% |
| 4–5 words | 10 | 9.9% |
| 6–10 words | 24 | 23.8% |
| 11–20 words | 26 | 25.7% |
| >20 words | 21 | 20.8% |

## Stage Direction (Parenthetical) Analysis

Lines with stage directions: **29 / 101** (28.7%)

### Examples Where Stage Direction Could Have Helped

- **[Joey]** "(bursts out laughing again) I can't believe you didn't know it was a line!"
  - Cue: ['laughing'], True: teasing/banter, Predicted: other
- **[Chandler]** "(deadpan) Yes, and we're very excited about it."
  - Cue: ['deadpan'], True: sarcasm/irony, Predicted: other
- **[Joey]** "(sarcastically) Good morning."
  - Cue: ['sarcastic', 'sarcastically'], True: none, Predicted: teasing/banter
- **[Ross]** "(scornful) Grab a spoon. Do you know how long it's been since I've grabbed a spoon? Do the words 'Billy, don't be a hero' mean anything to you?"
  - Cue: ['scornful'], True: sarcasm/irony, Predicted: other

## Qualitative Examples by Error Type

### Sarcasm/Irony Missed (11 cases)

- **[Monica]** "You're welcome." → none
- **[Phoebe]** "(to Chandler and Ross) Thank you." → other
- **[Chandler]** "(deadpan) Yes, and we're very excited about it." → other
- **[Joey]** "Yeah, I know, I sleep in the next room." → other
- **[Chandler]** "Uh-huh, first you tell us where you got the prettiest lace in all the land." → other
- **[Rachel]** "Ohh! That’s so great!" → none
- **[Chandler]** "Well, it's not like I went to Spain. I went to the bathroom, you knew I was coming back." → other
- **[Chandler]** "Now, Monica, you know that's not how you look for an engagement ring in a lasagne..." → other
- **[Rachel]** "Oh, oh, and hey-hey-hey, those little spelling tips will come in handy when you’re at home on Saturday nights playing Scrabble with Monica!!" → teasing/banter
- **[Ross]** "(scornful) Grab a spoon. Do you know how long it's been since I've grabbed a spoon? Do the words 'Billy, don't be a hero' mean anything to you?" → other
- **[Chandler]** "And yet you're surprisingly upbeat." → other

### None Misclassified as Humor (58 cases)

- **[Joey]** "B-bye Janice. So when ya' dumpin' her." → teasing/banter
- **[Joey]** "Morning, Paul." → teasing/banter
- **[Rachel]** "Do we have to tell her?" → other
- **[Guy]** "No, you, you can’t fit in that thing. That’s not deep enough." → other
- **[Phoebe]** "That won't go with this dress though." → other
- **[Rachel]** "You really, really need to get some sleep, honey." → pun
- **[Chandler]** "(following Monica) We were two miles from the house. Scared and alone. We didn’t think we could make it. (He goes to put his hands on Monica’s shoulders but for some reason can quite complete the action and pulls back.)" → self-deprecating
- **[Joey]** "Oh, hey. Come on man, don't look at me like that, she used to drive you nuts before too, remember?" → teasing/banter
- **[Ross]** "Nooo, I had to return it to the costume place." → other
- **[Chandler]** "(looks at him) Nooo." → self-deprecating
- **[Rachel]** "Ok, Paulo, why don't you just go get dressed, and then you be on your way, ok, bye-bye. (Paulo goes into his room.)" → self-deprecating
- **[Rachel]** "(poking her head in from her bedroom) Uh, morning. Do you guys think you could close your eyes for just a sec?" → other
- **[Ross]** "She wants me to take responsibility for everything that went wrong in our relationship. I mean she goes on for five pages about, about how I was unfaithful to her! (Both Joey and Chandler shrug their shoulders as to say ”Well...”) (yelling) WE WERE ON A BREAK!!!!!" → other
- **[Chandler]** "Well, maybe I won't kiss you, and then you'll have to stay." → teasing/banter
- **[Joey]** "That’s right I stepped up! She’s my friend and she needed help! And if I had too, I’d pee on anyone of you! Only, uhh, I couldn’t. I got the stage fright. I wanted to help, but there was too much pressure. So-so I uh, I turned to Chandler." → other

*... and 43 more*

### Humor Misclassified as None (17 cases)

- **[Phoebe]** "Oh, was I doing it again?" (true: other)
- **[Phoebe]** "(interrupting) I’m not asking!" (true: teasing/banter)
- **[Monica]** "You're welcome." (true: sarcasm/irony)
- **[Joey]** "That wasn't a real date?! What the hell do you do on a real date?" (true: other)
- **[Phoebe]** "Hummus. I got the hummus." (true: pun)
- **[Ross]** "Okay, umm. Did you ever see, um,Return Of The Jedi?" (true: other)
- **[Rachel]** "Ohh! That’s so great!" (true: sarcasm/irony)
- **[Monica]** "Do you think breaking up with him was a huge mistake?" (true: other)
- **[Chandler]** "Hey, sweetums." (true: teasing/banter)
- **[Ross]** "(yelling from the bedroom) WE WERE ON A BREAK!!!!!!!" (true: other)
- **[Monica]** "Demi Moore is not a he." (true: other)
- **[Ross]** "I.....got.....dressed. Really, really quickly. Okay, okay. (Rachel starts to follow Monica into her room, but Ross stops her and sends her back to her room.) There we go, there we go." (true: other)
- **[Joey]** "I'm sorry man, I tired, I really did." (true: self-deprecating)
- **[Monica]** "Isn’t he an architect now?" (true: other)
- **[Monica]** "Uh, huh. (to Ross) Or maybe to a galaxy far, far away. (Rachel, Monica, and Phoebe leave)" (true: other)
- **[Monica]** "Wow! A lipper from Chipper." (true: other)
- **[Chandler]** "Hey, mister tux!" (true: teasing/banter)

### Inter-Humor Confusion (26 cases)

- **[Joey]** "(bursts out laughing again) I can't believe you didn't know it was a line!"
  - True: teasing/banter, Predicted: other
- **[Phoebe]** "Monica, she will kill you. She will kill you like a dog in the street."
  - True: other, Predicted: teasing/banter
- **[Phoebe]** "(to Chandler and Ross) Thank you."
  - True: sarcasm/irony, Predicted: other
- **[Chandler]** "(deadpan) Yes, and we're very excited about it."
  - True: sarcasm/irony, Predicted: other
- **[Joey]** "Yeah, I know, I sleep in the next room."
  - True: sarcasm/irony, Predicted: other
- **[Chandler]** "Uh-huh, first you tell us where you got the prettiest lace in all the land."
  - True: sarcasm/irony, Predicted: other
- **[Marsha]** "Speaking of issues, isn't that your ex-wife?"
  - True: teasing/banter, Predicted: sarcasm/irony
- **[Chandler]** "Well, it's not like I went to Spain. I went to the bathroom, you knew I was coming back."
  - True: sarcasm/irony, Predicted: other
- **[Monica]** "I know being spit on is probably not what you need right now. Um... how long?"
  - True: teasing/banter, Predicted: sarcasm/irony
- **[Joey]** "But, hey, look, you know the good thing is, is that we spent the whole day together and I survived, and what's even more amazing, so did she. It was bat day at Shea Stadium."
  - True: self-deprecating, Predicted: teasing/banter
- **[Ross]** "Getting it away from me would be job one."
  - True: teasing/banter, Predicted: other
- **[Chandler]** "I KNEW IT!!!!"
  - True: other, Predicted: sarcasm/irony
- **[Chandler]** "Oh come on! He said he was going to do my inseam, and he ran his hand up my leg, and then, there was definite..."
  - True: other, Predicted: sarcasm/irony
- **[Ross]** "Okay, Mon, I really don't think this is the... Okay, you're dialing, you are dialing."
  - True: teasing/banter, Predicted: self-deprecating
- **[Chandler]** "Now, Monica, you know that's not how you look for an engagement ring in a lasagne..."
  - True: sarcasm/irony, Predicted: other

*... and 11 more*
