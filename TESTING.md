# Testing

What's been checked in v1.0 and what hasn't. Installation steps are in the [README](README.md#installation).

## <a name="finished"></a>Tested

### On an original 3DS

On 30 December 2026 I ran the build just before v1.0 from a DS Pico flashcart. There was no stutter and the keyboard looked right. Only three messages have changed since: a quiz message that lost its last letters, and two "current task" lines that were still in Japanese.

I also played an earlier build there, with no crashes or anything odd. That one already had the English menus, most of the graphics and an English keyboard, but with an older layout. The leftover story lines, the link pages and logos, the profile keyboard, the two-row school names, the gallery titles, the current keyboard layout with Caps and a space bar, and the English opening movie came later.

### In the melonDS emulator

On this version or one a few small changes older:

- the title screen, starting a new game, loading a save and the field menu
- the keyboards for your name, the team name and the profile message, with the stylus and the D-pad
- the opening movie and the three story movies with split subtitles, from start to end
- one story match, from its opening scene through half time and extra time to the win and the results. I set the line-up, moved the clock on and changed the score by hand to get there
- special training, about two dozen of the 100 gallery drawings, the help pages about linking, and the link menus

On earlier builds I checked the first battle, saving, the friends list and player pages, the formation screens, the Teamshare settings card, equipment and special moves, more of the help pages, and the other wireless menus. Saves from the Japanese game and from the 2025 patch also loaded there. The faults I found there are fixed, apart from the small ones listed in [DETAILS.md](DETAILS.md#still-japanese-or-not-quite-right)

### Outside the game

- The keyboards were tested by running the game's own code with thousands of random key presses, with no wrong letter. The cursor was also moved every way from every key, and touches were checked all over every key.
- Every changed graphic and message was read back out of the finished game. Apart from about 50 lines in the developers' own test scenes, no story line or "current task" line is still in Japanese.
- The patch gives the same English game from a full dump and from a trimmed one, and it refuses a game that already has the 2025 patch.

## <a name="not-finished"></a>Not tested yet

- A full playthrough. Nobody has played it from start to finish.
- Most of the late additions on a console. On the last 3DS run I only noted the keyboard and whether it stuttered.
- The scouting search through the game's own menus. I've only seen its keyboard in a changed test copy, and run its code on its own.
- Reaching the story match above, the three story movies and the screens that open late in the story by playing up to them. I got there through the game's debug menu or a changed test copy.
- Tournaments, practice games and the shops.
- A few things I've only checked in the files or by running their code on its own: the three messages changed last, the two-row school names on the player card, four of the tactic banners, the match rules question, the signs for the training courses, the Back Alley label on the map, the "Host" tag, and the question when you quit.
- Wireless play and linking between two consoles. The menus around them have been checked.
- Flashcarts other than a DS Pico.

## Reports

If something looks wrong, tell me in [issue #1](https://github.com/Akoi89/ie3-ogre-ds-english-patch/issues/1) or open a new one. A photo and where you were in the game are enough. You don't need to check whether I know already.

These are the most useful ones:

- anything that crashes, freezes or doesn't load
- a player the scouting search can't find by their English name
- text that runs out of its box, or a graphic that looks broken
- Japanese that isn't on the list in [DETAILS.md](DETAILS.md#still-japanese-or-not-quite-right)
