# Evaluation Results

**Macro F1: 0.197**

**Weighted F1: 0.629**

## Classification Report

```text
                  precision    recall  f1-score   support

            none      0.758     0.910     0.827       134
           other      0.344     0.367     0.355        30
             pun      0.000     0.000     0.000         1
   sarcasm/irony      0.000     0.000     0.000        12
self-deprecating      0.000     0.000     0.000         4
  teasing/banter      0.000     0.000     0.000        12

        accuracy                          0.689       193
       macro avg      0.184     0.213     0.197       193
    weighted avg      0.580     0.689     0.629       193
```

## Confusion Matrix

Labels: ['none', 'other', 'pun', 'sarcasm/irony', 'self-deprecating', 'teasing/banter']

```text
[[122  12   0   0   0   0]
 [ 19  11   0   0   0   0]
 [  1   0   0   0   0   0]
 [  8   4   0   0   0   0]
 [  2   2   0   0   0   0]
 [  9   3   0   0   0   0]]
```

## Error Analysis

Total errors: 60 / 193

### Most Common Confusion Pairs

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

### Misclassified Examples

Speaker: Phoebe

Line: Oh, was I doing it again?

True label: other

Predicted: none

--------------------------------------------------

Speaker: Joey

Line: (bursts out laughing again) I can't believe you didn't know it was a line!

True label: teasing/banter

Predicted: none

--------------------------------------------------

Speaker: Phoebe

Line: (interrupting) I’m not asking!

True label: teasing/banter

Predicted: none

--------------------------------------------------

Speaker: Phoebe

Line: Monica, she will kill you. She will kill you like a dog in the street.

True label: other

Predicted: none

--------------------------------------------------

Speaker: Monica

Line: You're welcome.

True label: sarcasm/irony

Predicted: none

--------------------------------------------------

Speaker: Phoebe

Line: (to Chandler and Ross) Thank you.

True label: sarcasm/irony

Predicted: none

--------------------------------------------------

Speaker: Chandler

Line: (deadpan) Yes, and we're very excited about it.

True label: sarcasm/irony

Predicted: none

--------------------------------------------------

Speaker: Guy

Line: No, you, you can’t fit in that thing. That’s not deep enough.

True label: none

Predicted: other

--------------------------------------------------

Speaker: Joey

Line: Yeah, I know, I sleep in the next room.

True label: sarcasm/irony

Predicted: none

--------------------------------------------------

Speaker: Joey

Line: That wasn't a real date?! What the hell do you do on a real date?

True label: other

Predicted: none

--------------------------------------------------

Speaker: Phoebe

Line: That won't go with this dress though.

True label: none

Predicted: other

--------------------------------------------------

Speaker: Chandler

Line: Uh-huh, first you tell us where you got the prettiest lace in all the land.

True label: sarcasm/irony

Predicted: other

--------------------------------------------------

Speaker: Joey

Line: Oh, hey. Come on man, don't look at me like that, she used to drive you nuts before too, remember?

True label: none

Predicted: other

--------------------------------------------------

Speaker: Rachel

Line: I'm just serving it.

True label: none

Predicted: other

--------------------------------------------------

Speaker: Phoebe Sr.

Line: You do?! Wait, I like umm, the Beetles.

True label: other

Predicted: none

--------------------------------------------------

Speaker: Phoebe

Line: Hummus. I got the hummus.

True label: pun

Predicted: none

--------------------------------------------------

Speaker: Ross

Line: Okay, umm. Did you ever see, um,Return Of The Jedi?

True label: other

Predicted: none

--------------------------------------------------

Speaker: Rachel

Line: Ohh! That’s so great!

True label: sarcasm/irony

Predicted: none

--------------------------------------------------

Speaker: Chandler

Line: Look, Ross, you gotta understand, between us we haven't had a relationship that has lasted longer than a Mento. You , however have had the love of a woman for four years.   Four years of closeness and sharing at the end of which she ripped your heart out, and that is why we don't do it!  I don't think that was my point!

True label: other

Predicted: none

--------------------------------------------------

Speaker: Joey

Line: That’s right I stepped up! She’s my friend and she needed help! And if I had too, I’d pee on anyone of you! Only, uhh, I couldn’t. I got the stage fright. I wanted to help, but there was too much pressure. So-so I uh, I turned to Chandler.

True label: none

Predicted: other

--------------------------------------------------

Speaker: Marsha

Line: Speaking of issues, isn't that your ex-wife?

True label: teasing/banter

Predicted: none

--------------------------------------------------

Speaker: Monica

Line: Do you think breaking up with him was a huge mistake?

True label: other

Predicted: none

--------------------------------------------------

Speaker: Joey

Line: Here's a little tip, she really likes it when you rub her neck in the same spot over and over and over again until it starts to get a little red.

True label: teasing/banter

Predicted: other

--------------------------------------------------

Speaker: Chandler

Line: (looks him in the eye) I'm not breaking up with her! (they stare at each other for a while, then Joey blows in his face)

True label: other

Predicted: none

--------------------------------------------------

Speaker: Phoebe

Line: So great. Oh, we took a nap today and my Mom fell asleep on my tummy and purred.

True label: other

Predicted: none

--------------------------------------------------

Speaker: Chandler

Line: Well, it's not like I went to Spain. I went to the bathroom, you knew I was coming back.

True label: sarcasm/irony

Predicted: none

--------------------------------------------------

Speaker: Chandler

Line: Hey, sweetums.

True label: teasing/banter

Predicted: none

--------------------------------------------------

Speaker: Julie

Line: We're on this bus, that's easily 200 years old...

True label: none

Predicted: other

--------------------------------------------------

Speaker: Monica

Line: I know being spit on is probably not what you need right now. Um... how long?

True label: teasing/banter

Predicted: none

--------------------------------------------------

Speaker: Ross

Line: Wait a minute! I saw that! On The Discovery Channel , yeah! About jellyfish and how if you... (stops suddenly and turns to look at Monica) Ewwww!! You peed on yourself?!

True label: none

Predicted: other

--------------------------------------------------

Speaker: Joey

Line: But, hey, look, you know the good thing is, is that we spent the whole day together and I survived, and what's even more amazing, so did she. It was bat day at Shea Stadium.

True label: self-deprecating

Predicted: none

--------------------------------------------------

Speaker: Ross

Line: Getting it away from me would be job one.

True label: teasing/banter

Predicted: none

--------------------------------------------------

Speaker: Ross

Line: (yelling from the bedroom) WE WERE ON A BREAK!!!!!!!

True label: other

Predicted: none

--------------------------------------------------

Speaker: Monica

Line: Demi Moore is not a he.

True label: other

Predicted: none

--------------------------------------------------

Speaker: Chandler

Line: I KNEW IT!!!!

True label: other

Predicted: none

--------------------------------------------------

Speaker: Chandler

Line: Oh come on! He said he was going to do my inseam, and he ran his hand up my leg, and then, there was definite...

True label: other

Predicted: none

--------------------------------------------------

Speaker: Ross

Line: I.....got.....dressed. Really, really quickly. Okay, okay. (Rachel starts to follow Monica into her room, but Ross stops her and sends her back to her room.) There we go, there we go.

True label: other

Predicted: none

--------------------------------------------------

Speaker: Ross

Line: Okay, Mon, I really don't think this is the... Okay, you're dialing, you are dialing.

True label: teasing/banter

Predicted: none

--------------------------------------------------

Speaker: Frannie

Line: You had sex, didn't you?

True label: teasing/banter

Predicted: other

--------------------------------------------------

Speaker: Chandler

Line: Now, Monica, you know that's not how you look for an engagement ring in a lasagne...

True label: sarcasm/irony

Predicted: none

--------------------------------------------------

Speaker: Joey

Line: I'm sorry man, I tired, I really did.

True label: self-deprecating

Predicted: none

--------------------------------------------------

Speaker: Monica

Line: Isn’t he an architect now?

True label: other

Predicted: none

--------------------------------------------------

Speaker: Monica

Line: Uh, huh. (to Ross) Or maybe to a galaxy far, far away. (Rachel, Monica, and Phoebe leave)

True label: other

Predicted: none

--------------------------------------------------

Speaker: Monica

Line: (interrupting) All right!! All right. (walks slowly into the living room) I got stung. Stung bad. I couldn’t stand. I-I couldn’t walk.

True label: none

Predicted: other

--------------------------------------------------

Speaker: Joey

Line: That’s so sweet. (pause) I’m gonna get some coffee. (gets up and leaves)

True label: other

Predicted: none

--------------------------------------------------

Speaker: Joey

Line: No man, that's huge! Now, I know I can stand to be around her, which means I get to hang out with you, which is kinda the whole point, anyway.

True label: none

Predicted: other

--------------------------------------------------

Speaker: Rachel

Line: Oh, oh, and hey-hey-hey, those little spelling tips will come in handy when you’re at home on Saturday nights playing Scrabble with Monica!!

True label: sarcasm/irony

Predicted: other

--------------------------------------------------

Speaker: Chandler

Line: Okay.  You have to stop the Q-tip when there's resistance!

True label: teasing/banter

Predicted: other

--------------------------------------------------

Speaker: Chandler

Line: I can not believe that I am going out with someone that is getting divorced. I'm such a grown up.

True label: self-deprecating

Predicted: other

--------------------------------------------------

Speaker: Chandler

Line: Hey, mister tux!

True label: teasing/banter

Predicted: none

--------------------------------------------------

Speaker: Joey

Line: All right they got water, orange juice, and what looks like cider. (takes a glass from the fridge.)

True label: none

Predicted: other

--------------------------------------------------

Speaker: Chandler

Line: Oh my God! If you say that one more time, I’m gonna break up with you!

True label: teasing/banter

Predicted: none

--------------------------------------------------

Speaker: Phoebe

Line: Okay, well umm, I know that we haven’t talked in a long time, but umm okay, our Mom is not our birth Mom. This-this other lady is our birth Mom.

True label: none

Predicted: other

--------------------------------------------------

Speaker: Chandler

Line: Well, maybe it was God, doing me.

True label: sarcasm/irony

Predicted: none

--------------------------------------------------

Speaker: Monica

Line: Is it me? Is it like I have some sort of beacon that only dogs and men with severe emotional problems can hear?

True label: self-deprecating

Predicted: other

--------------------------------------------------

Speaker: Ross

Line: (scornful) Grab a spoon. Do you know how long it's been since I've grabbed a spoon? Do the words 'Billy, don't be a hero' mean anything to you?

True label: sarcasm/irony

Predicted: other

--------------------------------------------------

Speaker: Rachel

Line: Oh wow. Are you in trouble.

True label: other

Predicted: none

--------------------------------------------------

Speaker: Chandler

Line: Ooh, that girl that I hate, eww, drives me crazy, eww, eww, oh!

True label: none

Predicted: other

--------------------------------------------------

Speaker: Joey

Line: Yeah, sorry, the swallowing slowed me down.

True label: other

Predicted: none

--------------------------------------------------

Speaker: Chandler

Line: And yet you're surprisingly upbeat.

True label: sarcasm/irony

Predicted: other

--------------------------------------------------

