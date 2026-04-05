# Error Analysis

Source: `results/distilbert_tag/distilbert_tag_dev_results.md`

Total errors: **60**

## Confusion Pairs

| True | Predicted | Count |
|---|---|---|
| other | none | 19 |
| none | other | 12 |
| teasing/banter | none | 9 |
| sarcasm/irony | none | 8 |
| sarcasm/irony | other | 4 |
| teasing/banter | other | 3 |
| self-deprecating | none | 2 |
| self-deprecating | other | 2 |
| pun | none | 1 |

## Over-Prediction vs Under-Prediction

| Label | Missed (FN) | Wrong (FP) | Net |
|---|---|---|---|
| none | 12 | 39 | +27 |
| other | 19 | 21 | +2 |
| pun | 1 | 0 | -1 |
| sarcasm/irony | 12 | 0 | -12 |
| self-deprecating | 4 | 0 | -4 |
| teasing/banter | 12 | 0 | -12 |

## Errors by Speaker

| Speaker | Error Count |
|---|---|
| Chandler | 16 |
| Joey | 12 |
| Phoebe | 8 |
| Monica | 8 |
| Ross | 7 |
| Rachel | 4 |
| Guy | 1 |
| Phoebe Sr. | 1 |
| Marsha | 1 |
| Julie | 1 |
| Frannie | 1 |

### Per-Speaker Confusion (Top 6)

| Speaker | Top Confusion Pairs |
|---|---|
| Chandler | sarcasm/irony → none (4), other → none (4), teasing/banter → none (3) |
| Joey | none → other (4), other → none (3), self-deprecating → none (2) |
| Phoebe | other → none (3), none → other (2), teasing/banter → none (1) |
| Monica | other → none (4), sarcasm/irony → none (1), teasing/banter → none (1) |
| Ross | other → none (3), teasing/banter → none (2), none → other (1) |
| Rachel | none → other (1), sarcasm/irony → none (1), sarcasm/irony → other (1) |

## Line Length Analysis

Average words in misclassified lines: **15.1**

| Bucket | Count | % of Errors |
|---|---|---|
| ≤3 words | 4 | 6.7% |
| 4–5 words | 7 | 11.7% |
| 6–10 words | 17 | 28.3% |
| 11–20 words | 18 | 30.0% |
| >20 words | 14 | 23.3% |

## Stage Direction (Parenthetical) Analysis

Lines with stage directions: **13 / 60** (21.7%)

### Examples Where Stage Direction Could Have Helped

- **[Joey]** "(bursts out laughing again) I can't believe you didn't know it was a line!"
  - Cue: ['laughing'], True: teasing/banter, Predicted: none
- **[Chandler]** "(deadpan) Yes, and we're very excited about it."
  - Cue: ['deadpan'], True: sarcasm/irony, Predicted: none
- **[Ross]** "(scornful) Grab a spoon. Do you know how long it's been since I've grabbed a spoon? Do the words 'Billy, don't be a hero' mean anything to you?"
  - Cue: ['scornful'], True: sarcasm/irony, Predicted: other

## Qualitative Examples by Error Type

### Sarcasm/Irony Missed (12 cases)

- **[Monica]** "You're welcome." → none
- **[Phoebe]** "(to Chandler and Ross) Thank you." → none
- **[Chandler]** "(deadpan) Yes, and we're very excited about it." → none
- **[Joey]** "Yeah, I know, I sleep in the next room." → none
- **[Chandler]** "Uh-huh, first you tell us where you got the prettiest lace in all the land." → other
- **[Rachel]** "Ohh! That’s so great!" → none
- **[Chandler]** "Well, it's not like I went to Spain. I went to the bathroom, you knew I was coming back." → none
- **[Chandler]** "Now, Monica, you know that's not how you look for an engagement ring in a lasagne..." → none
- **[Rachel]** "Oh, oh, and hey-hey-hey, those little spelling tips will come in handy when you’re at home on Saturday nights playing Scrabble with Monica!!" → other
- **[Chandler]** "Well, maybe it was God, doing me." → none
- **[Ross]** "(scornful) Grab a spoon. Do you know how long it's been since I've grabbed a spoon? Do the words 'Billy, don't be a hero' mean anything to you?" → other
- **[Chandler]** "And yet you're surprisingly upbeat." → other

### None Misclassified as Humor (12 cases)

- **[Guy]** "No, you, you can’t fit in that thing. That’s not deep enough." → other
- **[Phoebe]** "That won't go with this dress though." → other
- **[Joey]** "Oh, hey. Come on man, don't look at me like that, she used to drive you nuts before too, remember?" → other
- **[Rachel]** "I'm just serving it." → other
- **[Joey]** "That’s right I stepped up! She’s my friend and she needed help! And if I had too, I’d pee on anyone of you! Only, uhh, I couldn’t. I got the stage fright. I wanted to help, but there was too much pressure. So-so I uh, I turned to Chandler." → other
- **[Julie]** "We're on this bus, that's easily 200 years old..." → other
- **[Ross]** "Wait a minute! I saw that! On The Discovery Channel , yeah! About jellyfish and how if you... (stops suddenly and turns to look at Monica) Ewwww!! You peed on yourself?!" → other
- **[Monica]** "(interrupting) All right!! All right. (walks slowly into the living room) I got stung. Stung bad. I couldn’t stand. I-I couldn’t walk." → other
- **[Joey]** "No man, that's huge! Now, I know I can stand to be around her, which means I get to hang out with you, which is kinda the whole point, anyway." → other
- **[Joey]** "All right they got water, orange juice, and what looks like cider. (takes a glass from the fridge.)" → other
- **[Phoebe]** "Okay, well umm, I know that we haven’t talked in a long time, but umm okay, our Mom is not our birth Mom. This-this other lady is our birth Mom." → other
- **[Chandler]** "Ooh, that girl that I hate, eww, drives me crazy, eww, eww, oh!" → other

### Humor Misclassified as None (39 cases)

- **[Phoebe]** "Oh, was I doing it again?" (true: other)
- **[Joey]** "(bursts out laughing again) I can't believe you didn't know it was a line!" (true: teasing/banter)
- **[Phoebe]** "(interrupting) I’m not asking!" (true: teasing/banter)
- **[Phoebe]** "Monica, she will kill you. She will kill you like a dog in the street." (true: other)
- **[Monica]** "You're welcome." (true: sarcasm/irony)
- **[Phoebe]** "(to Chandler and Ross) Thank you." (true: sarcasm/irony)
- **[Chandler]** "(deadpan) Yes, and we're very excited about it." (true: sarcasm/irony)
- **[Joey]** "Yeah, I know, I sleep in the next room." (true: sarcasm/irony)
- **[Joey]** "That wasn't a real date?! What the hell do you do on a real date?" (true: other)
- **[Phoebe Sr.]** "You do?! Wait, I like umm, the Beetles." (true: other)
- **[Phoebe]** "Hummus. I got the hummus." (true: pun)
- **[Ross]** "Okay, umm. Did you ever see, um,Return Of The Jedi?" (true: other)
- **[Rachel]** "Ohh! That’s so great!" (true: sarcasm/irony)
- **[Chandler]** "Look, Ross, you gotta understand, between us we haven't had a relationship that has lasted longer than a Mento. You , however have had the love of a woman for four years.   Four years of closeness and sharing at the end of which she ripped your heart out, and that is why we don't do it!  I don't think that was my point!" (true: other)
- **[Marsha]** "Speaking of issues, isn't that your ex-wife?" (true: teasing/banter)
- **[Monica]** "Do you think breaking up with him was a huge mistake?" (true: other)
- **[Chandler]** "(looks him in the eye) I'm not breaking up with her! (they stare at each other for a while, then Joey blows in his face)" (true: other)
- **[Phoebe]** "So great. Oh, we took a nap today and my Mom fell asleep on my tummy and purred." (true: other)
- **[Chandler]** "Well, it's not like I went to Spain. I went to the bathroom, you knew I was coming back." (true: sarcasm/irony)
- **[Chandler]** "Hey, sweetums." (true: teasing/banter)
- **[Monica]** "I know being spit on is probably not what you need right now. Um... how long?" (true: teasing/banter)
- **[Joey]** "But, hey, look, you know the good thing is, is that we spent the whole day together and I survived, and what's even more amazing, so did she. It was bat day at Shea Stadium." (true: self-deprecating)
- **[Ross]** "Getting it away from me would be job one." (true: teasing/banter)
- **[Ross]** "(yelling from the bedroom) WE WERE ON A BREAK!!!!!!!" (true: other)
- **[Monica]** "Demi Moore is not a he." (true: other)
- **[Chandler]** "I KNEW IT!!!!" (true: other)
- **[Chandler]** "Oh come on! He said he was going to do my inseam, and he ran his hand up my leg, and then, there was definite..." (true: other)
- **[Ross]** "I.....got.....dressed. Really, really quickly. Okay, okay. (Rachel starts to follow Monica into her room, but Ross stops her and sends her back to her room.) There we go, there we go." (true: other)
- **[Ross]** "Okay, Mon, I really don't think this is the... Okay, you're dialing, you are dialing." (true: teasing/banter)
- **[Chandler]** "Now, Monica, you know that's not how you look for an engagement ring in a lasagne..." (true: sarcasm/irony)
- **[Joey]** "I'm sorry man, I tired, I really did." (true: self-deprecating)
- **[Monica]** "Isn’t he an architect now?" (true: other)
- **[Monica]** "Uh, huh. (to Ross) Or maybe to a galaxy far, far away. (Rachel, Monica, and Phoebe leave)" (true: other)
- **[Joey]** "That’s so sweet. (pause) I’m gonna get some coffee. (gets up and leaves)" (true: other)
- **[Chandler]** "Hey, mister tux!" (true: teasing/banter)
- **[Chandler]** "Oh my God! If you say that one more time, I’m gonna break up with you!" (true: teasing/banter)
- **[Chandler]** "Well, maybe it was God, doing me." (true: sarcasm/irony)
- **[Rachel]** "Oh wow. Are you in trouble." (true: other)
- **[Joey]** "Yeah, sorry, the swallowing slowed me down." (true: other)

### Inter-Humor Confusion (9 cases)

- **[Chandler]** "Uh-huh, first you tell us where you got the prettiest lace in all the land."
  - True: sarcasm/irony, Predicted: other
- **[Joey]** "Here's a little tip, she really likes it when you rub her neck in the same spot over and over and over again until it starts to get a little red."
  - True: teasing/banter, Predicted: other
- **[Frannie]** "You had sex, didn't you?"
  - True: teasing/banter, Predicted: other
- **[Rachel]** "Oh, oh, and hey-hey-hey, those little spelling tips will come in handy when you’re at home on Saturday nights playing Scrabble with Monica!!"
  - True: sarcasm/irony, Predicted: other
- **[Chandler]** "Okay.  You have to stop the Q-tip when there's resistance!"
  - True: teasing/banter, Predicted: other
- **[Chandler]** "I can not believe that I am going out with someone that is getting divorced. I'm such a grown up."
  - True: self-deprecating, Predicted: other
- **[Monica]** "Is it me? Is it like I have some sort of beacon that only dogs and men with severe emotional problems can hear?"
  - True: self-deprecating, Predicted: other
- **[Ross]** "(scornful) Grab a spoon. Do you know how long it's been since I've grabbed a spoon? Do the words 'Billy, don't be a hero' mean anything to you?"
  - True: sarcasm/irony, Predicted: other
- **[Chandler]** "And yet you're surprisingly upbeat."
  - True: sarcasm/irony, Predicted: other
