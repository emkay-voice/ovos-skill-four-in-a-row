# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-four-in-a-row/main/icon.png' card_color='#1E40AF' width='50' height='50' style='vertical-align:bottom'/> Four in a Row

**Four in a row against Emkay, by voice.** The seven columns are numbered 1 to 7 from the left, so a
move is just *"4"*. You drop red, Emkay drops yellow and says its column – play on the screen, or
with your own frame and drop Emkay's discs where it says. Easy, normal or hard; you start, or Emkay
does. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

<img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-four-in-a-row/main/screenshot.png' alt='Four in a row on a lying screen' height='300'/> <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-four-in-a-row/main/screenshot-portrait.png' alt='Four in a row on a standing screen' height='300'/>

## Examples

```
"play four in a row"            "start four in a row over"
"4"    "column 6"    "I drop in two"
"where did you go?"             "which columns are full?"     "how many discs?"
"give me a hint"                "undo"
"play an easy four in a row"    "play four in a row, you start"
"show the rules"                "help"                        "stop playing"

"spil fire på stribe", "4", "kolonne 6", "hvor lagde du", "giv mig et tip",
"fortryd", "spil fire på stribe, du starter", "vis reglerne"                 (Danish)
```

While you play, everything you say goes to the game first – before any other skill – until you
say *stop* or *stop playing* (the game is saved), or a few minutes pass in silence.

## The rules

*"Show the rules"* puts them on the screen as a page of their own, and Emkay reads them. They are on
the skill's page in the control panel too.

- You drop red and begin (or say *you start*, and Emkay begins); Emkay drops yellow.
- A disc falls to the lowest free hole of its column. Then it is the other's turn.
- Four of your discs in a row – across, up or on the slant – wins.
- When the frame is full and nobody has four, it is a draw.

## Emkay's play

Emkay looks ahead with a minimax search (alpha-beta): two moves on *easy*, where it also plays like
a child now and then; up to six on *normal* and ten on *hard*, as far as the time allows (about one
and a half and three seconds). It always takes a win it sees, blocks yours, and likes the middle.
*"Give me a hint"* asks it for a good column of yours, and *undo* takes back your last move and
Emkay's.

## "Play ..." and OCP

OpenVoiceOS lets its media player (OCP) answer every *play ...*. So Four in a Row is a common play
skill too: when OCP searches for "four in a row", the skill answers with the game
(`MediaType.GAME`), and OCP hands it over. When the game ends, OCP is told, so *pause*, *next* and
*play* are the music's again.

## Saved as you go

After every move the game is saved – on the device, and with My Emkay for your other devices too.
*Stop playing*, and *play four in a row* goes on where you were. *Start four in a row over* starts
again.

## Pictures

The upright blue frame with its seven numbered columns, red and yellow discs, the last disc ringed
in white and four in a row drawn through when there is one. One plain SVG, so it shows on every
screen, the Mark II's too. On a standing screen – Emkay on a phone – the frame stands on its own.
No background music.

## Settings

In the control panel (*Four in a Row*, under Everyday): the game on now or the saved one, start it
on the device, start over, stop – and **Show pictures** and **Layout** (`auto`, `portrait`,
`landscape`).

**Time to think** (`answer_seconds`, 60 seconds): your move is heard without the wake word,
however long you think – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening). After a quiet while it says "take your time", then "are you
still there?", and then the game waits, saved, for the wake word.

## For developers

The rules and Emkay's play (`engine.py`) are plain Python with no OVOS in it:
`Game(new_game(), words).handle("4")`. The game is a small dict that is saved as JSON. The words of
each language are in `locale/<lang>/four_in_a_row.json`; spoken numbers are in `spoken_numbers.py`.
`boardgame.py` is what every board game of emkay-voice does the same way.

## Languages

Catalan, Danish, Dutch, English, French, Galician, German, Italian, Norwegian (bokmål), Portuguese
(Brazil and Portugal), Spanish, Swedish and Basque. Everything except English and Danish is machine
translated and only loosely read through by a native Dane – corrections are very welcome. The game
goes by its plain name in every language, not by any brand's.

## Category

**Entertainment**

## Tags

#game #boardgame #fourinarow #emkay

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-four-in-a-row/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
