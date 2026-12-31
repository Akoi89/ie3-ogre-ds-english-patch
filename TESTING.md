# Testing

What's been checked in v1.0 and what hasn't. Install steps are in the [README](README.md).

## Finished

- **On an original 3DS,** 30 December 2026, from a DS Pico flashcart: I ran the build just before this one and saw no stutter, and the keyboard looks right. Only three messages have changed since: a quiz message that lost its last letters, and two "current task" lines that were still in Japanese. I also played an earlier build there, with no crashes or anything odd. That one already had the English menus, most of the pictures and an English keyboard, but with an older layout. The leftover story lines, the link pages and logos, the profile keyboard, the two-row school names, the gallery titles, the current keyboard layout with Caps and a space bar, and the English opening movie came later.
- **In the melonDS emulator, on this version or one a few small changes older:**
  - the title screen, starting a new game, loading a save and the field menu
  - the keyboards for your name, the team name and the profile message, with the stylus and the D-pad
  - the opening movie and the three story movies with split subtitles, from start to end
  - one story match, from its opening scene through half time and extra time to the win and the results. I set the line-up, moved the clock on and changed the score by hand to get there
  - special training, about two dozen of the 100 gallery pictures, the help pages about linking, and the link menus
- **In melonDS, on earlier builds:** the first battle, saving, the friends list and player pages, the formation screens, the Teamshare settings card, equipment and special moves, more of the help pages, and the other wireless menus. The faults I found there are fixed, apart from the small ones listed in [DETAILS.md](DETAILS.md#still-japanese-or-not-quite-right).
- **The keyboards,** by running the game's own code outside the game: thousands of random key presses, with no wrong letter. The cursor was also moved every way from every key, and touches were checked all over every key.
- **The files:** every changed picture and message was read back out of the finished game. Apart from about 50 lines in the developers' own test scenes, no story line or "current task" line is still in Japanese.
- **The patch:** it gives the same English game from a full dump and from a trimmed one, and it refuses a game that already has the 2025 patch.

## Not finished

- On that 3DS run I only noted the keyboard and whether it stuttered, so it isn't a full test. Don't count the other late additions as tested on a console.
- Nobody has played it from start to finish.
- I haven't used the scouting search through the game's own menus. I've only seen its keyboard in a changed test copy, and run its code on its own.
- That match, the three story movies and the screens that open late in the story were reached through the game's debug menu or a changed test copy, not by playing up to them.
- Tournaments, practice games and the shops haven't been looked at.
- A few things I've only checked in the files or by running their code on its own: the three messages changed last, the two-row school names on the player card, four of the tactic banners, the match rules question, the signs for the training courses, the Back Alley label on the map, the "Host" tag, and the question when you quit.
- Wireless play and linking between two consoles haven't been tried. The menus around them have.
- The only flashcart I've tried is a DS Pico.

## Reports

If something looks wrong, tell me in [issue #1](https://github.com/Akoi89/ie3-ogre-ds-english-patch/issues/1) or open a new one. A photo and where you were in the game are plenty. You don't need to check whether I know already.

These are the most useful ones:

- anything that crashes, freezes or doesn't load
- a player the scouting search can't find by their English name
- text that runs out of its box, or a picture that looks broken
- Japanese that isn't on the list in [DETAILS.md](DETAILS.md#still-japanese-or-not-quite-right)
