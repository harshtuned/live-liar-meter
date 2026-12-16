# Endings of 20 random games

Sample drawn with `random.Random(0).sample(games, 20)` over all 191 games (`python src/data_report.py`). The last 15 lines of each game are shown as they appear in the split JSON. `----- CUT -----` marks the vote; lines below it are dropped from all model input. Narrator lines (`Audio`, `Automated`, ...) are dropped anyway.

How the cut is found (`src/loader.py`, `detect_cut`):
- Both sources: the app calling the vote (`Time is up`, `Vote`), read from the raw transcript, a narrator speaker, or a player reading the app aloud.
- Ego4D only: a player countdown (`three, two`) or an outcome remark (`town wins`, `bad news`, `I knew it`, `dies`) in the last 20 lines. Ego4D recordings keep running into the role reveal; the YouTube clips were trimmed at the vote by the dataset authors.
- All 40 Ego4D endings and every YouTube cut were then read by hand; 18 cut points were corrected in `src/cut_overrides.csv` with a reason each.

Sample has 18 YouTube and 2 Ego4D games.

## YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game5

Cut: Rec_Id 130 (auto: narrator: Time is up everyone.); dropped 0 lines.

```
 115 James: I do not believe that.
 116 Alvin: Yeah. I don't know.
 117 Mitchell: I saw the werewolf. I saw him as a werewolf.
 118 Alvin: What?
 119 James: No.
 120 Mitchell: And he knows whether I'm telling the truth or not. Alvin absolutely knows.
 121 James: I think Mitch is the werewolf.
 122 Alvin: I think Mitch, yeah.
 123 James: Mitch. I'm going with Mitch.
 124 Mitchell: I think Alvin is...
 125 James: It's Mitch.
 126 Mitchell: Oh. Actually, I know Alvin is.
 127 James: It's Mitch.
 128 Justin: Yeah. Let's do the vote.
 129 James: All right.
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game6

Cut: Rec_Id 116 (auto: countdown: Three, two, you can't talk after the tim); dropped 2 lines.

```
 103 Justin: Well I think we're all villagers. I think we're all on the side of the village.
 104 Mitchell: We have an opportunity here to all win and we double.
 105 Justin: It's all vote to our left.
 106 Mitchell: I'll vote to your left.
 107 James: No, no it's Mitch.
 108 Justin: I think we should all vote to our left.
 109 James: No it's Mitch.
 110 Justin: But you going to vote for Mitch this way? It's all vote to our left.
 111 James: No it's Mitch.
 112 Justin: Yeah.
 113 Mitchell: Okay.
 114 James: No.
 115 Justin: No, we have like...
----- CUT -----
 116 Mitchell: Three, two, you can't talk after the timer.
 117 James: Fine.
```

## YT|Ye Olde Times  ONE NIGHT ULTIMATE WEREWOLF  Retro 8|Game2

Cut: none, whole transcript kept (auto: no vote cue found; transcript ends at the vote); dropped 0 lines.

```
 166 Paul: Yeah, you're right.
 167 Eric: No. Because otherwise you would give us that info.
 168 Paul: Okay.
 169 Eric: There's no reason for you not to.
 170 Paul: Yeah.
 171 Eric: Yeah.
 172 Paul: Okay. Vote to the left?
 173 Eric: Yep.
 174 Justin: Yep.
 175 Paul: That's our only... It's up to Mike what happened.
 176 Mike: Vote left?
 177 Paul: So, yeah.
 178 Mitchell: And it's a gamble on Justin.
 179 Paul: Yeah.
 180 Justin: I am the hunter.
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF 87  November 9th 2019|Game2

Cut: Rec_Id 154 (auto: narrator: Time is up, everyone.); dropped 0 lines.

```
 139 Paul: ... it is. No. Who the werewolf... Sorry. Who the werewolf-
 140 Mike: Yeah. Well, that doesn't make any sense.
 141 Paul: The werewolf wouldn't know that they are the werewolf.
 142 Mike: Yeah. But then Justin wouldn't have anybody on his team-
 143 Paul: The whole point is to keep Mitchell from know he's the werewolf.
 144 Mike: But Justin wouldn't have anybody on his team voting with him. Justin wouldn't have nobody in his team-
 145 Paul: No. Because he'd have all the villages voting for me.
 146 Justin: Which is good because you're werewolf.
 147 Mike: That's what he wants me.
 148 Paul: Justin's the werewolf.
 149 Mitchell: Unless he's about to reveal it last second.
 150 Justin: I'm not.
 151 Mitchell: Let's just let it die down.
 152 Justin: Yeah. Let's just sit and quiet for the last five seconds, and just enjoy it.
 153 Paul: Yes. Kill the last of the time. I'm voting for Mitchell.
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game6

Cut: Rec_Id 78 (auto: narrator: Time is up, everyone.); dropped 0 lines.

```
  63 Justin: I can confirm I'm still the Insomniac.
  64 James: Beautiful.
  65 Mike: And you saw Insomniac?
  66 James: Yeah.
  67 Mike: Okay.
  68 Justin: And he said that like...
  69 Mike: Okay, I just didn't hear it.
  70 Mitchell: No one saw any of the middle cards?
  71 Mike: No one saw any of the middle cards.
  72 Mitchell: Rip. 60% chance that I'm a bad dude, vote for me. I mean I had no way out it.
  73 Justin: 75% chance really.
  74 Mitchell: Well.
  75 Justin: Yeah. No, it's not. It's a 66 but there's three out of the four cards in front of you are bad.
  76 Mitchell: No, but I had a bad one and I switched it for one of the middle ones, so it's 60% chance.
  77 Justin: I know your math is a hundred percent right, but I'm just saying...
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF 89  November 30th 2019|Game3

Cut: none, whole transcript kept (auto: no vote cue found; transcript ends at the vote); dropped 0 lines.

```
  71 James: Neither of you guys are what you think you are.
  72 Mitchell: No, but you were a werewolf from the get go?
  73 James: I never said get go. No, we, I'm a werewolf, but not from the get go.
  74 Paul: What are we ordering when Mitchell not a werewolf
  75 James: Can we vote now and just kill Mitchell? I'm not voting for Mitchell.
  76 Mitchell: I'm voting for James.
  77 Mitchell: Don't vote for me.
  78 Justin: I'll kill James.
  79 Mitchell: Don't kill me. Look.
  80 Justin: You want to kill James?
  81 James: Kill James with me.
  82 Mitchell: No, they're werewolves together. No, you're a werewolf. Cause they trouble made you.
  83 James: I'm voting James.
  84 Justin: Don't vote James.
  85 Paul: I'm going to, You know what? I'm going to vote. oh fuck.
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game9

Cut: Rec_Id 138 (auto: narrator: Time is up, everyone. Three...); dropped 0 lines.

```
 122 James: You saw a troublemaker right there?
 123 Mike: Yeah.
 124 James: Okay. Mike's not the fucking seer. I was the werewolf. I saw the werewolf right there.
 126 Mike: Okay. That's it.
 127 James: So, Justin's the fucking werewolf. If you...
 128 Mike: Did you actually...
 129 Justin: I actually stole from you.
 130 James: Justin's the werewolf.
 131 Mike: And she's the drunk.
 132 James: Yeah.
 133 Mike: Which one did you switch with? The center one?
 134 Caitlynn: The center, yeah.
 135 Mike: So she's the troublemaker because I switched them because you both were claiming the center.
 136 Mitchell: Wow.
 137 James: Gank Justin. Vote now... I don't want to wait ten, nine seconds.
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF 14  August 26th 2017|Game2

Cut: Rec_Id 141 (auto: narrator: Time is up. Everyone...); dropped 0 lines.

```
 125 Justin: Just kill me. I'm a werewolf.
 126 Mitchell: Who do you vote for, Mike?
 127 Justin: I'm a werewolf.
 128 Mitchell: Tell me who to vote for, Mike.
 129 Justin: If you saw me, you saw a werewolf, right?
 130 Mike: You looked at one of these two.
 132 Mitchell: You need to tell me who to vote for.
 133 Mike: You looked at-
 134 Mitchell: Go, Mike. You have 25 seconds to tell me a name.
 135 Mike: You looked at one of these two. You need to tell me which one you looked at.
 136 Mitchell: You tell me a name, and this finger goes to that name.
 137 Justin: So what's happening right now is Mitchell doesn't trust Mike, and he is trying to see if he can confirm which one is the other werewolf, because he thinks Mike might be a werewolf. That's what's probably happening right now. I can promise you, I was the only werewolf.
 138 Mike: I didn't switch anybody.
 139 Justin: I saw a fucking apprentice here in the center, and it was a great, happy, magical time.
 140 Mitchell: This is chaos. Mike, tell me a name.
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF 43  October 13th 2018|Game3

Cut: none, whole transcript kept (auto: no vote cue found; transcript ends at the vote); dropped 0 lines.

```
 114 Justin: Okay, then who did you rob from?
 115 Mike: I don't want to say that.
 116 Justin: All right, then we kill Mike.
 117 Paul: No, we vote to the left.
 118 Justin: No.
 119 Mike: Maybe I robbed from Paul and he was the tanner.
 120 Paul: No, I think Mike probably robbed from you. Did that happen in that order? No. No, he would still be the tanner. So you probably... Oh, fuck. Did you rob from somebody who was actually bad? Is there actually...? Okay.
 121 Justin: All right, I'm just going to say it.
 122 Paul: I don't know if I believe you, but you were like the only person I had.
 123 Justin: I was a werewolf, so there's a werewolf in here.
 124 Mitchell: Yeah, this is so F'd. There's two bad guys, tanner, and a robber. And then a fucking werewolf.
 125 Paul: If I'm still a tanner, which I promise I started as-
 126 Mike: That's why there's no other info coming.
 127 Justin: I'm killing Paul.
 128 Paul: ... I'm playing as a villager.
----- CUT ----- (end of transcript)
```

## YT|One Night Ultimate Werewolf 2 The Drunk|Game1

Cut: none, whole transcript kept (auto: no vote cue found; transcript ends at the vote); dropped 0 lines.

```
 198 Audrey: Yeah, but why me? I'm the villager.
 199 Katie: No.
 200 Ed: We don't know.
 201 Katie: That's what villagers say.
 202 Ed: We don't know!
 203 Brett: That's what werewolves say.
 204 Audrey: Yeah, it is what villagers say!
 205 Katie: Anyway.
 206 Ed: We got five seconds.
 207 Katie: Okay. Audrey, sorry.
 208 Dylan: These are my confessions!
 209 Katie: I'm sorry.
 210 Audrey: Fine, kill me.
 211 Brett: Dylan, you're playing this so weird.
 212 Audrey: I fucking dare you.
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF - Drinking Play Through|Game1

Cut: none, whole transcript kept (auto: no vote cue found; transcript ends at the vote); dropped 0 lines.

```
 150 Sarah: Bullshit Werewolf!
 151 Jordan: Robin, you're the hunter.
 152 Jordan: Vote for Sarah! Vote for Sarah!
 153 Jordan: If he's the
 154 Sarah: Or tanner ...
 155 Meryl: I would buy Haak or Sarah.
 156 Jordan: But he's not the troublemaker!
 157 Jordan: Don't vote for Meryl, she was the seer!
 158 Jordan: So, you're full of shit!
 160 Meryl: Or Robin, honestly.
 161 Jordan: Vote for Jordan or Sarah!
 162 Sarah: You're the tanner! You're the werewolf or the tanner or a fucker!
 163 Meryl: I'm voting for Haak!
 164 Haak: It's time to vote!
 165 Sarah: All right.
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game4

Cut: Rec_Id 137 (auto: narrator: Your time is up. Everyone...); dropped 0 lines.

```
 122 Mitchell: If he's telling the truth, he's a seer. If he's telling a lie, he's a werewolf.
 123 James: Maybe we don't have a werewolf this time.
 124 Mitchell: Yes. Yes, that's what I'm saying. If you're telling the truth, then there's two werewolf in here. If you're telling a lie...
 125 Justin: We have 15 seconds.
 126 Alvin: I think it's Mitch, because he's kind of grasping...
 127 Mitchell: We have to... I think James is the werewolf.
 128 Justin: I think it's James.
 129 Alvin: I think it's Mitch. So, what do we do with a tiebreaker?
 130 Mitchell: I don't know. We'll have to find out.
 131 Justin: Okay.
 132 Mitchell: So, Alvin why do you think it's me?
 133 Justin: All right. Let's all vote.
 134 Alvin: I don't know why.
 135 Justin: Yeah.
 136 Alvin: Because of like...
----- CUT ----- (end of transcript)
```

## YT|Ye Olde Times  ONE NIGHT ULTIMATE WEREWOLF  Retro 8|Game4

Cut: Rec_Id 172 (auto: narrator: Time is up. Everyone-); dropped 0 lines.

```
 156 Eric: What did you see?
 157 Paul: I saw the insomniac.
 158 Eric: Oh, you saw the insomniac, and?
 160 Mitchell: So who's story can you verify?
 161 Justin: I saw him as the tanner.
 162 Mitchell: 20 seconds left.
 163 Justin: So we can't kill Eric.
 164 Mike: He's not the tanner anymore. No, he's not the tanner anymore, I switched him out.
 165 Justin: Hey Mitch, what were you? You were the hunter.
 166 Mitchell: I was a werewolf.
 167 Justin: So...
 168 Mike: Vote Eric.
 169 Mitchell: It all checks out, except for the lie. Or the lie. Guys, we have two fucking seers here, so everything seems to check out.
 170 Mike: Yeah but the werewolf-
 171 Paul: I saw-
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF 37  April 21st 2018|Game2

Cut: none, whole transcript kept (auto: no vote cue found; transcript ends at the vote); dropped 0 lines.

```
 127 Mike: I'm voting for Mitch.
 128 Mitchell: I'm voting 100% for Mike.
 129 Mike: If he's throwing me under the bus-
 130 Justin: I'm voting for Mike.
 131 James: Are you voting for Mike, Caitlynn? You want to kill Mitch? Okay.
 132 Justin: Should we-
 133 Mike: I am good.
 134 Justin: James, do you know your vote? Do you want to spend the 14 seconds or-
 135 Mike: Justin's voting me either way.
 136 Justin: Yes, because no matter what-
 137 Mike: Because if he's bad, because Mitch switched, because I switched them-
 138 Justin: And then if you're bad, I win.
 139 Mike: So it's a win win for him. But for you-
 140 James: Show of solidarity
 141 Mike: Your winning vote is Mitch. I'm saying it right now.
----- CUT ----- (end of transcript)
```

## YT|ONE NIGHT ULTIMATE WEREWOLF 63  March 23rd 2019|Game1

Cut: Rec_Id 160 (auto: narrator: Time is up. Everyone.); dropped 1 lines.

```
 146 Mitchell: So then, you vote for-
 147 Justin: I vote for Paul. He'll vote for me.
 148 Mitchell: Yeah, and then he votes... no, he votes for who the Werewolf is.
 149 Justin: Oh that's a fantastic idea.
 150 Mitchell: And none of us need to know.
 151 James: Oh.
 152 Justin: So Paul, you switched me with someone?
 153 Paul: Yeah dude.
 154 Justin: Cool.
 155 Justin: Holy shit, okay what? Fucking easy to figure this out.
 156 Mitchell: You just vote for the Werewolf.
 157 Justin: You just vote for the Werewolf.
 158 Mitchell: We vote for each other. You vote for Paul.
 159 James: And you vote for the Werewolf and they get killed.
----- CUT -----
 161 Paul: Okay.
```

## YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game4

Cut: Rec_Id 115 (auto: narrator: Time is up everyone. Three.); dropped 1 lines.

```
 100 Mike: Oh yeah. That's right. Okay.
 101 Caitlynn: So really the only added aspect is I win and you guys lose.
 102 Justin: Guys we have 38 seconds.
 103 Caitlynn: I'm voting for Mitch because it works in my favor.
 104 Mitchell: I picked up this card and if we kill her, we all win.
 106 Justin: Oops.
 107 James: Sounds like a win. For Mitchell. So he's trying to flush us a win. I don't like it. His world.
 108 Justin: So these two are both pointing to Mitchell. Who are you feeling you want to point to?
 109 Mike: Mitchell. Well, it's a safer bet, right?
 110 James: Exactly.
 111 Mike: I don't...
 112 Mitchell: It's a loss. It's a loss.
 113 Justin: Mitch, look me the eyes and honestly tell me.
 114 James: He's shook. He's shook. He's a werewolf.
----- CUT -----
 115 Mitchell: Time is up everyone. Three.
```

## EG|3ba069be-60fa-47fc-bd7b-f85bf649a5bd|Game6

Cut: Rec_Id 45 (manual: 'it's three to the center' at 45 reports the vote; 46 flips the Drunk card); dropped 3 lines.

```
  33 Danieal: But Kaelan's saying that you were out.
  34 Danieal: Resume.
  35 Kevin: All right. I was the Doppelgänger. I switched out for this card in the center. So, now I am whatever that card was, you were the Drunk. That's how I switched cards. So, whatever you switched for it in the middle, you are now the Doppelgänger.
  36 Danieal: So, you're trying to say that you were the Robber and that robbed him. I did. And now you're the Tanner.
  37 Kaelan: I was the robber. I did rob him.
  38 Kaelan: I suppose so.
  39 Kevin: That's fair.
  40 Danieal: And Jess, you're still be in Insomniac.
  41 Jessica: Yep.
  42 Kevin: And, so you saw that you were the Insomniac?
  43 Jessica: Yep. Okay.
  44 Audio: One minute Remaining.
----- CUT -----
  45 Danieal: Okay. Well it's three to the center.
  46 Kevin: All right. Well, let's reveal Drunk. Still Drunk.
  47 Danieal: Yep. Your boy. So I took the Tanner. Hey. Yeah.
```

## YT|Retrovision  ONE NIGHT ULTIMATE WEREWOLF  Retro 7|Game1

Cut: none, whole transcript kept (auto: no vote cue found; transcript ends at the vote); dropped 0 lines.

```
 101 Mike: I was throwing out everything I knew since the beginning.
 102 Paul: How much time do we have left?
 103 Mike: I wasn't hesitating or waiting for anyone.
 104 Mitchell: 33 seconds.
 105 Mike: I absolutely am a Villager.
 106 Paul: I switched Eric.
 108 Justin: And...
 109 Paul: After you robbed.
 110 Mike: I think it's those two.
 111 Eric: No, I think it's you two.
 112 Justin: I think we kill Paul. I think he's our best bet.
 113 Paul: Fuck that.
 114 Justin: Should we vote?
 115 Eric: Yeah.
 116 Paul: What? We are not voting yet. I was
----- CUT ----- (end of transcript)
```

## YT|The Return of the King  ONE NIGHT ULTIMATE WEREWOLF|Game6

Cut: none, whole transcript kept (auto: no vote cue found; transcript ends at the vote); dropped 0 lines.

```
 118 Mitchell: But it doesn't matter because you can verify me.
 119 Tyler: Yeah.
 120 Paul: We kill Mitchell. We kill Mitchell.
 121 James: No.
 122 Mitchell: No.
 123 Mitchell: I'm verified. I'm voting.
 124 James: You got to kill Tyler.
 125 Paul: You're verified by a liar.
 126 Tyler: No.
 127 James: You have to kill. Oh no, no, no.
 128 Mitchell: I'm going to vote Paul.
 129 James: You got to kill Mitchell.
 130 Justin: No, no. Yeah let's kill Mitchell.
 131 Mitchell: No, I'm voting Paul.
 132 James: That's a good.
----- CUT ----- (end of transcript)
```

## EG|0a6ef9dc-a2dc-452b-a907-d6fa2ed4cae0|Game1

Cut: Rec_Id 140 (manual: 'All right, vote! Ready? One, two, three, vote.' at 140 counts upward, so the rule missed it); dropped 14 lines.

```
 139 Sebastian: Maybe it takes him 24 hours to charge up. I don't know.
----- CUT -----
 140 Hailey: Yeah, mob mentality. All right, vote! Ready? One, two, three, vote.
 141 Erin: Bam.
 142 Jack: Sebastian, you have to choose. You have to vote.
 143 Sebastian: I guess Hailey.
 144 Jack: Hailey? Okay. Hailey. Hailey gets killed. No, Hailey has two votes. Everyone else has one.
 145 Brent: Wait. Weren't both of you pointing at me?
 146 Hailey: Huh?
 147 Erin: Yeah.
 148 Jack: Oh were you?
 149 Brent: Yeah, Hailey and Aaron were pointing at me.
 150 Jack: Oh I don't think anyone dies then, so Werewolf wins.
 151 Sebastian: Nice.
 152 Brent: I- see I thought that's what happening. I was like pretty sure that Hailey swapped me and Erin and that's why you were like just staring at me the whole-
 153 Hailey: I also didn't know what Erin was. I can't look at y'all's cards. I have to just pick randomly.
```

## Cut point of every game

| game | cut Rec_Id | lines dropped | how |
|---|---|---|---|
| YT|Way Way Back  ONE NIGHT ULTIMATE WEREWOLF  Retro 10|Game2 | 181 | 0 | auto: narrator: Time is up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 13  July 29th 2017|Game2 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 2|Game3 | 66 | 0 | auto: narrator: Time is up, everyone. Three... |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 5|Game1 | 70 | 0 | auto: narrator: Time's up. Everyone, three... |
| YT|Way Way Back  ONE NIGHT ULTIMATE WEREWOLF  Retro 10|Game4 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 86  November 9th 2019|Game3 | 113 | 0 | auto: narrator: Time is up. Everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 43  October 13th 2018|Game1 | 165 | 1 | auto: countdown: Three, two. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 62  March 23rd 2019|Game2 | 80 | 0 | auto: narrator: Time is up. Everyone. Three. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game5 | 41 | 2 | auto: narrator: Time is up everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 2|Game6 | 159 | 0 | auto: narrator: Time is up, everyone. |
| YT|Ye Olde Times  ONE NIGHT ULTIMATE WEREWOLF  Retro 8|Game2 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|The Return of the King  ONE NIGHT ULTIMATE WEREWOLF|Game5 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|Flashback  ONE NIGHT ULTIMATE WEREWOLF  Retro 9|Game1 | 110 | 2 | auto: narrator: Time is up. Everyone, 3. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 13  July 29th 2017|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game10 | 132 | 1 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 89  November 30th 2019|Game2 | 140 | 3 | auto: narrator: Time is up. |
| YT|One Night Ultimate Werewolf 492 More Classic Werewolf|Game1 | 189 | 0 | auto: narrator: Time is up. Everyone... |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 5|Game4 | 91 | 1 | auto: narrator: Time is up Everyone- |
| YT|ONE NIGHT ULTIMATE WEREWOLF 7  November 6th 2016|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|One Night Ultimate Werewolf 361 Classic Werewolf|Game1 | 317 | 0 | auto: narrator: Time is up ... |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 2|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 5|Game7 | 60 | 1 | auto: narrator: Time is up. Everyone, three... |
| YT|One Night Ultimate Werewolf 533 Even More Classic ONUW|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|Flashback  ONE NIGHT ULTIMATE WEREWOLF  Retro 9|Game4 | 148 | 0 | auto: narrator: Time is up. Everyone- |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game4 | 115 | 1 | auto: narrator: Time is up everyone. Three. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 4  July 14th 2016|Game3 | 108 | 0 | auto: narrator: Time is up everyone. |
| YT|One Night Ultimate Werewolf 1 How-To and Playthrough|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 3|Game2 | 103 | 1 | auto: narrator: Time is up! everyone... |
| YT|ONE NIGHT ULTIMATE WEREWOLF 86  November 9th 2019|Game4 | 139 | 1 | auto: narrator: Time is up. Everyone- |
| YT|ONE NIGHT ULTIMATE WEREWOLF 6  November 6th 2016|Game2 | 113 | 1 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game8 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game10 | 401 | 2 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 26  January 20th 2018|Game3 | 132 | 0 | auto: narrator: Time's up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 64  March 23rd 2019|Game3 | 153 | 0 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 8  November 6th 2016|Game4 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 37  April 21st 2018|Game2 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 9  November 6th 2016|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 13  July 29th 2017|Game1 | 143 | 1 | auto: narrator: Time's up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 6  November 6th 2016|Game1 | 79 | 0 | auto: narrator: Time is up everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 5|Game6 | 44 | 0 | auto: narrator: Time is up, everyone. Three- |
| YT|ONE NIGHT ULTIMATE WEREWOLF 5  October 29th 2016|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 4  July 14th 2016|Game1 | 153 | 1 | auto: narrator: Time is up. Everyone. Three. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game9 | 117 | 2 | auto: narrator: Times up everyone. In 3... |
| YT|Ye Olde Times  ONE NIGHT ULTIMATE WEREWOLF  Retro 8|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 3|Game3 | 49 | 2 | auto: narrator: Time is up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 10  November 6th 2016|Game1 | 96 | 1 | auto: countdown: 3, 2, 1. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 38  April 21st 2018|Game4 | 169 | 1 | auto: narrator: Time is up. |
| YT|Flashback  ONE NIGHT ULTIMATE WEREWOLF  Retro 9|Game5 | 85 | 0 | auto: narrator: Time is up, everyone, three... |
| YT|Visions from 2016  ONE NIGHT ULTIMATE WEREWOLF  Retro 11|Game5 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|One Night Ultimate Werewolf 532 More Classic ONUW|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|The Return of the King  ONE NIGHT ULTIMATE WEREWOLF|Game7 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|Flashback  ONE NIGHT ULTIMATE WEREWOLF  Retro 9|Game2 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|Way Way Back  ONE NIGHT ULTIMATE WEREWOLF  Retro 10|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 26  January 20th 2018|Game2 | 170 | 0 | auto: narrator: Time is up, everyone. |
| YT|Visions from 2016  ONE NIGHT ULTIMATE WEREWOLF  Retro 11|Game2 | 132 | 0 | auto: narrator: Time is up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game4 | 137 | 0 | auto: narrator: Your time is up. Everyone... |
| YT|ONE NIGHT ULTIMATE WEREWOLF 83  October 15th 2019|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 5|Game3 | 109 | 1 | auto: narrator: Time is up, everyone! |
| YT|Visions from 2016  ONE NIGHT ULTIMATE WEREWOLF  Retro 11|Game4 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 39  April 21st 2018|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 44  October 13th 2018|Game5 | 94 | 0 | auto: narrator: Time is up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 7  November 6th 2016|Game4 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|One Night Ultimate Werewolf 531 Classic ONUW|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game3 | 22 | 1 | auto: narrator: Time is up Everyone. |
| YT|Retrovision  ONE NIGHT ULTIMATE WEREWOLF  Retro 7|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 14  August 26th 2017|Game1 | 146 | 0 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 87  November 9th 2019|Game2 | 154 | 0 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 28  February 17th 2018|Game3 | 141 | 0 | auto: narrator: Time is up. Three |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game2 | 92 | 0 | auto: narrator: Time is up. Everyone, three. |
| YT|One Night Ultimate Werewolf 3 Insomniac|Game1 | 204 | 0 | auto: narrator: Time is up. Everyone- |
| YT|ONE NIGHT ULTIMATE WEREWOLF 8  November 6th 2016|Game1 | 162 | 0 | auto: narrator: Time is up everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 2|Game4 | 97 | 0 | auto: narrator: Time is up, everyone. Three. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 63  March 23rd 2019|Game1 | 160 | 1 | auto: narrator: Time is up. Everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 3|Game4 | 126 | 0 | auto: narrator: Time is up everyone, three. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 44  October 13th 2018|Game1 | 117 | 1 | auto: narrator: Time is up. |
| YT|One Night Ultimate Love Letter  ONE NIGHT ULTIMATE WEREWOLF|Game2 | 131 | 0 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 64  March 23rd 2019|Game5 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 14  August 26th 2017|Game2 | 141 | 0 | auto: narrator: Time is up. Everyone... |
| YT|ONE NIGHT ULTIMATE WEREWOLF 7  November 6th 2016|Game2 | 147 | 1 | auto: narrator: Time is up. |
| YT|One Night Ultimate Werewolf 382 Game 100!!|Game1 | 176 | 0 | auto: narrator: Time is up everyone. Three... |
| YT|ONE NIGHT ULTIMATE WEREWOLF 43  October 13th 2018|Game4 | 85 | 1 | auto: narrator: Time is up. Everyone, free- |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 5|Game5 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|One Night Ultimate Love Letter  ONE NIGHT ULTIMATE WEREWOLF|Game7 | 111 | 1 | auto: narrator: Time is up. Everyone. Three... |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 3|Game5 | 139 | 1 | auto: narrator: Time is up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 5|Game8 | 100 | 0 | auto: narrator: Time is up. Everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 3|Game8 | 66 | 1 | auto: narrator: Time is up everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game7 | 64 | 1 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game7 | 100 | 0 | auto: narrator: Time is up , everyone. Three- |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 2|Game7 | 117 | 0 | auto: narrator: Time is up. Everyone. Three. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 2|Game5 | 122 | 0 | auto: narrator: Time is up, everyone. Three... |
| YT|ONE NIGHT ULTIMATE WEREWOLF 62  March 23rd 2019|Game1 | 201 | 1 | auto: narrator: Time is up. |
| YT|One Night Ultimate Werewolf 2 The Drunk|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game11 | 104 | 0 | auto: narrator: Time's up everyone. Three- |
| YT|ONE NIGHT ULTIMATE WEREWOLF 9  November 6th 2016|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|Way Way Back  ONE NIGHT ULTIMATE WEREWOLF  Retro 10|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 44  October 13th 2018|Game4 | 31 | 1 | auto: narrator: Time is up everyone. |
| YT|Flashback  ONE NIGHT ULTIMATE WEREWOLF  Retro 9|Game3 | 79 | 0 | auto: narrator: Time is up. Everyone... |
| YT|One Night Ultimate Werewolf 381 The Hunt Is On|Game1 | 203 | 2 | auto: narrator: Time is up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game5 | 130 | 0 | auto: narrator: Time is up everyone. |
| YT|One Night Ultimate Love Letter  ONE NIGHT ULTIMATE WEREWOLF|Game3 | 111 | 0 | auto: narrator: Time is up. Everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 86  November 9th 2019|Game1 | 158 | 0 | auto: narrator: Time is up. Everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 28  February 17th 2018|Game1 | 132 | 1 | auto: narrator: Time is up. Everyone, three- |
| YT|ONE NIGHT ULTIMATE WEREWOLF 30  February 17th 2018|Game2 | 121 | 2 | auto: narrator: Time is up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game9 | 138 | 0 | auto: narrator: Time is up, everyone. Three... |
| YT|ONE NIGHT ULTIMATE WEREWOLF 38  April 21st 2018|Game3 | 164 | 2 | auto: narrator: Time is up. Everyone. Three. Two. |
| YT|Way Way Back  ONE NIGHT ULTIMATE WEREWOLF  Retro 10|Game5 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|Retrovision  ONE NIGHT ULTIMATE WEREWOLF  Retro 7|Game5 | 212 | 0 | auto: narrator: Time is up. Everyone, three- |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game6 | 116 | 2 | auto: countdown: Three, two, you can't talk after the tim |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 5|Game2 | 102 | 1 | auto: narrator: Time is up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 2|Game8 | 124 | 1 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 64  March 23rd 2019|Game4 | 96 | 0 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game3 | 90 | 0 | auto: narrator: Time is up. Everyone. |
| YT|One Night Ultimate Werewolf 362 More Classic Werewolf|Game1 | 279 | 1 | auto: narrator: Time is up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 9  November 6th 2016|Game4 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|One Night Ultimate Werewolf 363 Even More Classic Werewolf|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 34  March 24th 2018|Game2 | 147 | 2 | auto: narrator: Time is up. |
| YT|One Night Ultimate Werewolf 491 Classic Werewolf|Game1 | 152 | 0 | auto: narrator: Time is up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 30  February 17th 2018|Game4 | 199 | 0 | auto: narrator: Time is up. Everyone- |
| YT|ONE NIGHT ULTIMATE WEREWOLF 34  March 24th 2018|Game3 | 150 | 0 | auto: narrator: Time is up everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 4  July 14th 2016|Game2 | 143 | 0 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 2|Game2 | 66 | 1 | auto: narrator: Time is up. Everyone- |
| YT|ONE NIGHT ULTIMATE WEREWOLF 45  October 13th 2018|Game6 | 117 | 1 | auto: narrator: Time is up |
| YT|ONE NIGHT ULTIMATE WEREWOLF 43  October 13th 2018|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 18  September 30th 2017|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 89  November 30th 2019|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|One Night Ultimate Werewolf GAME NIGHT!!|Game2 | 80 | 1 | manual: Shane explains his play after 'Vote. Yeah. Shane. He's going to die.' |
| YT|Visions from 2016  ONE NIGHT ULTIMATE WEREWOLF  Retro 11|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 87  November 9th 2019|Game1 | 158 | 0 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 1|Game1 | 61 | 0 | auto: narrator: Time is up. Everyone... |
| YT|Ye Olde Times  ONE NIGHT ULTIMATE WEREWOLF  Retro 8|Game4 | 172 | 0 | auto: narrator: Time is up. Everyone- |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 4|Game6 | 78 | 0 | auto: narrator: Time is up, everyone. |
| YT|Retrovision  ONE NIGHT ULTIMATE WEREWOLF  Retro 7|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 3|Game6 | 126 | 1 | auto: narrator: Time is up. |
| YT|One Night Ultimate Werewolf 493 Even More Classic Werewolf|Game1 | 183 | 0 | auto: narrator: Time is up. Every- |
| YT|ONE NIGHT ULTIMATE WEREWOLF 28  February 17th 2018|Game2 | 182 | 1 | auto: narrator: Time's up. |
| YT|ONE NIGHT ULTIMATE WEREWOLF 7  November 6th 2016|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|The Return of the King  ONE NIGHT ULTIMATE WEREWOLF|Game6 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|Retrovision  ONE NIGHT ULTIMATE WEREWOLF  Retro 7|Game2 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 44  October 13th 2018|Game3 | 110 | 1 | auto: narrator: Time is up, everyone. |
| YT|ONE NIGHT ULTIMATE WEREWOLF - Drinking Play Through|Game2 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 1  July 5th 2016|Game2 | 143 | 0 | auto: narrator: Time is up everyone. Three, Two.. |
| YT|ONE NIGHT ULTIMATE WEREWOLF  Retro 3|Game7 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 44  October 13th 2018|Game2 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 9  November 6th 2016|Game2 | 99 | 0 | auto: narrator: Time is up, everyone- |
| YT|ONE NIGHT ULTIMATE WEREWOLF 45  October 13th 2018|Game4 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 83  October 15th 2019|Game2 | 146 | 1 | auto: narrator: Time is up. |
| YT|Retrovision  ONE NIGHT ULTIMATE WEREWOLF  Retro 7|Game4 | 189 | 2 | auto: narrator: Time is up, everyone. |
| YT|Visions from 2016  ONE NIGHT ULTIMATE WEREWOLF  Retro 11|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|Ye Olde Times  ONE NIGHT ULTIMATE WEREWOLF  Retro 8|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF - Drinking Play Through|Game1 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| YT|ONE NIGHT ULTIMATE WEREWOLF 55  January 26th 2019|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| EG|3ba069be-60fa-47fc-bd7b-f85bf649a5bd|Game4 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| EG|62c4bc58-3776-4791-ac30-4c9ca5619503|Game10 | 16 | 5 | auto: outcome: Bad news everybody. |
| EG|3ba069be-60fa-47fc-bd7b-f85bf649a5bd|Game5 | 61 | 6 | manual: 'Three, two, one' at 49 restarts the timer after the survey pause; the app calls time at 61 |
| EG|324bccd2-adff-4e9a-8ff4-03491e144ac3|Game1 | none | 0 | manual: 'no one dies' at 226+ is rule talk before the vote; transcript ends at 'I vote myself' |
| EG|2ba4023c-a8bf-43ad-ad5a-80ba222ce990|Game6 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| EG|2ba4023c-a8bf-43ad-ad5a-80ba222ce990|Game10 | 130 | 2 | manual: 'Awfully late to be revealing' (125) is still discussion; 'I win' at 130 is the result |
| EG|1a0d3e22-a6d6-4723-91a0-52fc2c87d5ce|Game7 | 49 | 0 | auto: narrator: Time is up. |
| EG|3ba069be-60fa-47fc-bd7b-f85bf649a5bd|Game6 | 45 | 3 | manual: 'it's three to the center' at 45 reports the vote; 46 flips the Drunk card |
| EG|62c4bc58-3776-4791-ac30-4c9ca5619503|Game11 | 58 | 9 | auto: outcome: Okay. Center wins. |
| EG|1a0d3e22-a6d6-4723-91a0-52fc2c87d5ce|Game11 | 153 | 1 | auto: narrator: Time is up. |
| EG|0c2659db-7bd4-4b37-9b08-4e247befe382|Game7 | 181 | 5 | auto: countdown: Three, two, one, vote. |
| EG|2ba4023c-a8bf-43ad-ad5a-80ba222ce990|Game9 | 134 | 5 | auto: outcome: Tyler you're dead. |
| EG|0c2659db-7bd4-4b37-9b08-4e247befe382|Game9 | 189 | 9 | manual: vote happens in the 11 s gap before 'Yeah!' at 189; Hunter's shot and vote count follow |
| EG|0c2659db-7bd4-4b37-9b08-4e247befe382|Game4 | 268 | 17 | auto: narrator: Time is up. Everyone. |
| EG|62c4bc58-3776-4791-ac30-4c9ca5619503|Game7 | 66 | 10 | auto: countdown: Every one. Three, Two. |
| EG|1a0d3e22-a6d6-4723-91a0-52fc2c87d5ce|Game6 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| EG|1a0d3e22-a6d6-4723-91a0-52fc2c87d5ce|Game9 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| EG|2ba4023c-a8bf-43ad-ad5a-80ba222ce990|Game7 | 128 | 1 | auto: outcome: Oh no, I got killed. |
| EG|62c4bc58-3776-4791-ac30-4c9ca5619503|Game8 | 40 | 10 | manual: 'it's a tie' at 40 reports the vote result |
| EG|0c2659db-7bd4-4b37-9b08-4e247befe382|Game8 | 138 | 7 | manual: 'flip the tables' at 131 is pre-vote chat; 'Armies up' at 138 starts the vote |
| EG|0c2659db-7bd4-4b37-9b08-4e247befe382|Game6 | 187 | 1 | auto: narrator: One. Vote. |
| EG|1a0d3e22-a6d6-4723-91a0-52fc2c87d5ce|Game10 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| EG|324bccd2-adff-4e9a-8ff4-03491e144ac3|Game2 | 81 | 4 | manual: 'Goodbye Sean' then 'Starting time?'; lines from 81 may follow the vote, cut early to be safe |
| EG|324bccd2-adff-4e9a-8ff4-03491e144ac3|Game3 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| EG|0c2659db-7bd4-4b37-9b08-4e247befe382|Game5 | 164 | 2 | manual: 'Vote now?' 'Yeah.' then reactions after the vote from 164 |
| EG|698f6bbe-4347-4a06-bd5d-3482f5e4fbbe|Game2 | 260 | 1 | auto: countdown: Time is up, everyone. Three. Two. One. |
| EG|1a0d3e22-a6d6-4723-91a0-52fc2c87d5ce|Game8 | 83 | 3 | manual: lines after the survey pause (83+) follow the vote |
| EG|324bccd2-adff-4e9a-8ff4-03491e144ac3|Game4 | none | 0 | auto: no vote cue found; transcript ends at the vote |
| EG|64076f60-f3fc-4ee6-93e1-3489d8ec7b12|Game3 | 120 | 100 | manual: countdown 'Three-' 'two-' 'one, vote' split over lines 120-124; ~100 post-vote lines follow incl. 'I started Werewolf' |
| EG|0a6ef9dc-a2dc-452b-a907-d6fa2ed4cae0|Game1 | 140 | 14 | manual: 'All right, vote! Ready? One, two, three, vote.' at 140 counts upward, so the rule missed it |
| EG|324bccd2-adff-4e9a-8ff4-03491e144ac3|Game5 | 171 | 19 | auto: narrator: Time is up. Everyone vote. |
| EG|2ba4023c-a8bf-43ad-ad5a-80ba222ce990|Game8 | 123 | 4 | manual: silent gap then 'I forgot.' 'Crap.' look like reactions to the vote; cut early to be safe |
| EG|62c4bc58-3776-4791-ac30-4c9ca5619503|Game12 | 26 | 10 | manual: players check the center cards at 26-27, after the vote |
| EG|3ba069be-60fa-47fc-bd7b-f85bf649a5bd|Game1 | 82 | 4 | auto: outcome: I'm not the Werewolf. Town wins. |
| EG|3ba069be-60fa-47fc-bd7b-f85bf649a5bd|Game3 | 39 | 5 | auto: outcome: I've got bad news for you. |
| EG|62c4bc58-3776-4791-ac30-4c9ca5619503|Game9 | 43 | 5 | manual: 'So there it is' at 43, then cards flipped ('Something's not right here') |
| EG|698f6bbe-4347-4a06-bd5d-3482f5e4fbbe|Game1 | 258 | 1 | auto: countdown: 3, 2. |
| EG|698f6bbe-4347-4a06-bd5d-3482f5e4fbbe|Game3 | 119 | 2 | auto: narrator: Vote. |
| EG|0a6ef9dc-a2dc-452b-a907-d6fa2ed4cae0|Game2 | 175 | 14 | manual: 'One, two, three.' at 175 is the vote countdown |
| EG|3ba069be-60fa-47fc-bd7b-f85bf649a5bd|Game2 | 49 | 1 | manual: 'I'll go with center. Drunk. Seer.' reads out the center cards after the vote |
