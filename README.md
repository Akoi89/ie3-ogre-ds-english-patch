# Inazuma Eleven 3: The Ogre (DS English patch)

An English patch for the Japanese DS game *Inazuma Eleven 3: Sekai e no Chousen!! The Ogre*, using the official English from the European 3DS version, *Team Ogre Attacks!*, wherever it exists. It's built on the English patch [Nomura-RH](#credits) released in August 2025. That one had the story and some of the menus in English. This one adds an English keyboard and translates most of the menus, help pages and pictures that were still in Japanese. You need your own copy of the Japanese game.

### [⬇ Download v1.0](https://github.com/Akoi89/ie3-ogre-ds-english-patch/releases/latest)

<p>
<img src="images/title.png" width="256" alt="The title screen with the Team Ogre Attacks! logo">
<img src="images/menu.png" width="256" alt="The field menu, with the players on the top screen">
<img src="images/tactics.png" width="256" alt="Choosing a team tactic during a match">
<br>
<img src="images/name.png" width="256" alt="The name keyboard with English letters">
<img src="images/friends.png" width="256" alt="Mark Evans's player page with his stats and profile in English">
<img src="images/gallery.png" width="256" alt="A picture in the gallery with an English title">
</p>

| The 2025 patch | This patch |
|---|---|
| <img src="images/before_keyboard.png" width="256" alt="The name keyboard in the 2025 patch, in Japanese"> | <img src="images/after_keyboard.png" width="256" alt="The name keyboard in this patch, in English"> |
| <img src="images/before_save_warning.png" width="256" alt="The warning at the start in the 2025 patch, in Japanese"> | <img src="images/after_save_warning.png" width="256" alt="The warning at the start in this patch, in English"> |
| <img src="images/before_title.png" width="256" alt="The title screen in the 2025 patch, in Japanese"> | <img src="images/after_title.png" width="256" alt="The title screen in this patch, in English"> |

## What you get

- **The story in English.** Nearly all of it is Nintendo's own English, and players, moves and items have their official English names. About 530 lines, mostly greetings and phone hints, are still Japanese in the files of Nintendo's version, so those use English from my [Inazuma Eleven 1･2･3 patch](https://github.com/Akoi89/ie123-3ds-english-patch) for the 3DS.
- **An English QWERTY keyboard,** with a Caps key and a space bar, for your name, your team, the scouting search and the Teamshare profile message. Names can have up to 11 letters, one per box.
- **English menus:** pop-ups, save warnings, team and tournament names, and the wireless and match menus.
- **All 86 help pages,** and the eight separate pages about linking with *Inazuma Eleven 2*, *Spark* and *Bomber*.
- **Menu pictures:** the buttons, headings and results that are drawn as pictures, mostly in the game's own English lettering.
- **The English logos** on the title screen, in the opening movie and on the link screens. The opening song has subtitles timed to the DS video.
- **English titles in the picture gallery.**

## What you need

- Your own dump of the **Japanese** game, The Ogre version (game code BOEJ). Spark and Bomber are different games and won't work.
- A clean dump. If yours already has an English patch in it, go back to the Japanese game first.
- A PC to apply the patch, and a flashcart or a DS emulator to play it.

This is what a full dump looks like. If yours has been trimmed to 469,515,692 bytes, the hashes won't match, but it works too and gives the same English game.

| Your dump | |
|---|---|
| Size | 536,870,912 bytes |
| MD5 | `de2690e8035a695bb65334599affeb7c` |
| SHA-1 | `9380f1d7ee75e7c6ef24f1b76c88ecdc85088957` |

## Install

1. Download `ie3-ogre-ds-english.xdelta` from the [latest release](https://github.com/Akoi89/ie3-ogre-ds-english-patch/releases/latest), under Assets.
2. Make a copy of your dump and name it `Inazuma Eleven 3 The Ogre (English).nds`. If Windows hides the `.nds` part of file names, leave it off. The next step changes the file you pick, so work on the copy.
3. Open [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases). It runs on Windows, macOS and Linux. Pick the copy as the original file, pick the patch, and press **Apply patch**. When it says the patch was applied, the copy is the English game.
4. Put that `.nds` on your flashcart, or open it in your emulator.

To be sure it worked, compare the file with this table. On Windows, open the folder the file is in, type `powershell` in the address bar, press Enter, and run `Get-FileHash -Algorithm SHA1 "Inazuma Eleven 3 The Ogre (English).nds"` to see its SHA-1.

| The English game | |
|---|---|
| Size | 487,238,372 bytes |
| MD5 | `3e285e3a29e0564f6e61f8a766b5369c` |
| SHA-1 | `03e426003c4e0a6d2bdd5794e812c56b2fb13cf5` |

It's smaller than a full dump because the empty space at the end is left out.

If you'd rather use xdelta3 from a command line, you don't need the copy:

```
xdelta3 -d -s "your dump.nds" ie3-ogre-ds-english.xdelta "Inazuma Eleven 3 The Ogre (English).nds"
```

## If something goes wrong

- **"The file you are trying to patch is not the right one", or "target window checksum mismatch":** the file isn't a clean dump of the Japanese Ogre version. Usually it already has a patch in it, or it's Spark or Bomber. Compare it with the first table, or check that a trimmed dump is exactly 469,515,692 bytes.
- **The title logo or most menus are still Japanese:** you've probably opened your own dump, or the 2025 patch, instead of the new file. Check its size against the second table.
- **It doesn't start, or freezes, on your flashcart:** I've only tried a DS Pico. Try the same file in the melonDS emulator, and tell me which cart you have.
- **A scouting password from a list online finds nobody:** the usual eight are from *Inazuma Eleven 2*. This game never checks them, in Japanese or in English. Search by the player's name instead, once your scouting level is high enough. That finds seven of the eight.

## What to expect

These parts are still in Japanese:

- **The voices.** They're the original recordings.
- **The Nintendo Wi-Fi screens.** The service closed years ago, so I left them alone. Some show question marks where the English font has no matching Japanese character.
- **The staff credits, and the shop signs** in the 3D scenery.
- **The keyboards for friend codes and cinema passwords.**
- **The index tabs in the player binder.** The game sorts players by their Japanese names, so English letters there would point to the wrong players. The binder's other order, by area, is in English.
- **The artists' notes** on some drawings in the picture gallery. The titles of the pictures are in English.

You may also notice small things like "1 goals" in the records, or a word squeezed a little to fit its button. [DETAILS.md](DETAILS.md#still-japanese-or-not-quite-right) has the rest.

**Old saves:** saves from the 2025 patch and from the Japanese game loaded fine when I tried them. If you started yours in the Japanese game, the place name and current task are stored in it in Japanese, so they can show up as question marks. I haven't checked if that clears up as the story moves on.

## Testing and reports

I ran the build just before this one on my original 3DS, from a DS Pico flashcart. I saw no stutter, and the keyboard looks right. Only three messages have changed since. An older build ran there with no crashes. Most of the other checks were done in the melonDS emulator, and nobody has played it from start to finish yet. [TESTING.md](TESTING.md) says what's been looked at and what hasn't.

If something looks wrong, tell me in [issue #1](https://github.com/Akoi89/ie3-ogre-ds-english-patch/issues/1), or open a new one. A photo and where you were in the game are plenty. I'd like to hear if it just works, too.

## All the documents

- [RELEASE_NOTES.md](RELEASE_NOTES.md): what changed from the 2025 patch, and the version history
- [TESTING.md](TESTING.md): what's been tested and what hasn't
- [DETAILS.md](DETAILS.md): where the English comes from, what's still Japanese, and how the patch works
- [`tools/`](tools/): the scripts for reading the game's files, the code changes and the checks

## Credits

- **Nomura-RH:** the 2025 English patch this one is built on. Their posts are gone now. In October 2025 Caedus_Ren passed on that Nomura-RH was happy for the patch to be shared and improved. If you're Nomura-RH and want something changed or taken down, open an issue and I'll do it.
- **Level-5:** the game. **Nintendo:** its European 3DS version, *Team Ogre Attacks!*, where the official English text and pictures come from.
- [melonDS](https://melonds.kuribo64.net/), xdelta3 (Joshua MacDonald) and Delta Patcher.

The tooling was written with LLM assistance (Claude, through Claude Code). That's stated here rather than buried. Most of the text is Nintendo's official English, much of it already in Nomura-RH's patch. Where a line had no official English or didn't fit, the wording was written with Claude's help, with Gemini as a second opinion. The menu pictures were re-lettered with Claude's help, mostly from the game's own English lettering, and an inpainting model (LaMa) filled in the art behind some of them. Codex reviewed the code changes. I directed the work and decided what went in.

## License

The scripts and documents here are under the [MIT license](LICENSE). That doesn't cover the game or its text and pictures, which belong to Level-5 and Nintendo and aren't mine to license. No game is distributed here. The patch only works on your own copy.

This is an unofficial fan patch. It isn't affiliated with or endorsed by Level-5, Nintendo or anyone who owns the game.
