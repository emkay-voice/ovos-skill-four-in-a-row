# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Four in a row against Emkay, by voice.

"Play four in a row" - the columns are numbered 1 to 7, so a move is just
"4". You drop red, Emkay drops yellow and says its column - play on the
screen, or with your own frame and drop Emkay's discs as it says. "Undo"
takes a move back, "hint" suggests one. Easy, normal and hard. The game is
saved as you go - also for your other devices with My Emkay. Made for
Emkay, works on any OpenVoiceOS."""
from .boardgame import BoardGameSkill, normalize
from .engine import EMKAY, YOU, Game, new_game
from .picture import compose


class FourInARowSkill(BoardGameSkill):
    WORDS = "four_in_a_row.json"
    VOC = "four_in_a_row_skill"
    BUS = "fourinarow"
    URI = "fourinarow:game"
    ICON = "https://raw.githubusercontent.com/emkay-voice/ovos-skill-four-in-a-row/main/icon.png"
    BACKGROUND = "#12161c"

    def _choice(self, utterance, key):
        said = f" {normalize(utterance)} "
        for name, spoken in self._words().get(key, {}).items():
            if any(f" {normalize(w)} " in said for w in spoken):
                return name
        return None

    def _emkay_first(self, utterance):
        said = f" {normalize(utterance)} "
        return any(f" {normalize(w)} " in said for w in self._words().get("emkay_first", []))

    def wants_new(self, utterance):
        return bool(utterance) and bool(self._choice(utterance, "levels") or self._emkay_first(utterance))

    def new_game(self, utterance=""):
        first = EMKAY if utterance and self._emkay_first(utterance) else YOU
        return new_game(self._choice(utterance, "levels") or "normal", first)

    def make_game(self, g):
        return Game(g, self._words())

    def picture(self, game, portrait):
        return compose(game.g, game.words, game.words["title"], portrait=portrait)

    def panel_status(self, g):
        return {"discs": f'{g["board"].count(YOU)} – {g["board"].count(EMKAY)}'}
