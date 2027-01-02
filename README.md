# <a name="inazuma-eleven-3-the-ogre-ds-english-patch"></a>Inazuma Eleven 3: The Ogre - English Patch for Nintendo DS

The DS version of *Inazuma Eleven 3: Sekai e no Chousen!! The Ogre* was only sold in Japan. Europe got the game later, as *Team Ogre Attacks!* on the 3DS. This unofficial patch puts the official English text from that release into the original DS game, along with an English keyboard, menus, help pages and logos.

It builds on the English patch **Nomura-RH** released in August 2025, which already had the story and some of the menus in English. Everything is in one patch that goes straight on the Japanese game. Don't apply the 2025 patch first, or this one won't work.

<a name="-download-v10"></a>**[Download v1.0](https://github.com/Akoi89/ie3-ogre-ds-english-patch/releases/latest)** | [Installation](#installation) | [Changelog](RELEASE_NOTES.md) | [Report a bug](https://github.com/Akoi89/ie3-ogre-ds-english-patch/issues/1)

> [!IMPORTANT]
> This patch is only for the **Japanese DS version of The Ogre, game code BOEJ**. *Spark* and *Bomber* are different games and won't work with it.

If you'd rather play the 3DS version, The Ogre is also part of the Japanese 3DS collection, which has its own patch: [Inazuma Eleven 1, 2, 3!!](https://github.com/Akoi89/ie123-3ds-english-patch).

<p>
<img src="images/title.png" width="256" alt="The title screen with the Team Ogre Attacks! logo">
<img src="images/menu.png" width="256" alt="The field menu, with the players on the top screen">
<img src="images/tactics.png" width="256" alt="Choosing a team tactic during a match">
<br>
<img src="images/name.png" width="256" alt="The name keyboard with English letters">
<img src="images/friends.png" width="256" alt="Mark Evans's player page with his stats and profile in English">
<img src="images/gallery.png" width="256" alt="A drawing in the gallery with an English title">
</p>

## <a name="what-you-get"></a>Changes from the 2025 patch

| Nomura-RH's 2025 patch | This patch |
|---|---|
| <img src="images/before_keyboard.png" width="256" alt="The name keyboard in the 2025 patch, in Japanese"> | <img src="images/after_keyboard.png" width="256" alt="The name keyboard in this patch, in English"> |
| <img src="images/before_save_warning.png" width="256" alt="The warning at the start in the 2025 patch, in Japanese"> | <img src="images/after_save_warning.png" width="256" alt="The warning at the start in this patch, in English"> |
| <img src="images/before_title.png" width="256" alt="The title screen in the 2025 patch, in Japanese"> | <img src="images/after_title.png" width="256" alt="The title screen in this patch, in English"> |

- Replaced the Japanese name keyboard with an English QWERTY one that has Caps and a space bar. It's used for your name, your team's name, the scouting search and the Teamshare profile message. Player and team names can be up to 11 letters long.
- Translated about 320 menu messages that were still in Japanese, including the save warnings, pop-ups, match setup, trading, wireless menus and the scouting search form.
- Translated all 86 help pages and the eight pages about linking with *Inazuma Eleven 2*, *Spark* and *Bomber*.
- Redrew menu buttons, headings and match results that were still in Japanese, mostly with the game's own English lettering.
- Replaced the logos on the title screen, in the opening movie and on the link screens. The opening song has English subtitles, timed to the DS video.
- Translated the remaining tournament, club, team and music names, and the titles in the picture gallery.
- Translated about 530 story lines that were still in Japanese.

## Where the English comes from

Nearly all of the story is the official English text, and the players, moves and items have their official English names. About 530 lines, mostly greetings and phone hints, were left in Japanese in the files of the European release too. Most of their English comes from my [Inazuma Eleven 1, 2, 3!! patch](https://github.com/Akoi89/ie123-3ds-english-patch).

[DETAILS.md](DETAILS.md#where-the-english-comes-from) goes through the sources for each part of the game.

## <a name="what-you-need"></a>Requirements

- Your own clean dump of the Japanese version of The Ogre (game code BOEJ). A dump that already has an English patch in it won't work.
- A PC with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) or xdelta3, to apply the patch.
- A flashcart or a DS emulator.

A full dump should match this table. A dump trimmed to 469,515,692 bytes has different hashes, but it also works and gives the same English game. The command under [Installation](#installation) shows the SHA-1 of your dump too, if you use its file name.

| Japanese game | |
|---|---|
| Size | 536,870,912 bytes |
| MD5 | `de2690e8035a695bb65334599affeb7c` |
| SHA-1 | `9380f1d7ee75e7c6ef24f1b76c88ecdc85088957` |

## <a name="install"></a>Installation

1. Download `ie3-ogre-ds-english.xdelta` from the [latest release](https://github.com/Akoi89/ie3-ogre-ds-english-patch/releases/latest), under Assets. If you have the zip from romhacking.net, extract it and use the `.xdelta` inside.
2. Make a copy of your dump, because Delta Patcher changes the file you pick. Name the copy `Inazuma Eleven 3 The Ogre (English).nds`. If Windows doesn't show `.nds` at the end of your dump's name, don't type it in the new name either.
3. Open Delta Patcher, which runs on Windows, macOS and Linux. Pick the copy, not your original dump, as the original file, pick the patch, and press **Apply patch**. When it says the patch was applied, the copy is the English game.
4. Put that `.nds` on your flashcart, or open it in your emulator.

To check the result, compare it with this table. On Windows, open the folder the file is in, type `powershell` in the address bar, press Enter, and run `Get-FileHash -Algorithm SHA1 "Inazuma Eleven 3 The Ogre (English).nds"` to see its SHA-1.

| English game | |
|---|---|
| Size | 487,238,372 bytes |
| MD5 | `3e285e3a29e0564f6e61f8a766b5369c` |
| SHA-1 | `03e426003c4e0a6d2bdd5794e812c56b2fb13cf5` |
| CRC32 | `F593DBF6` |

It's smaller than a full dump because the empty space at the end is left out.

**With xdelta3 on a command line** you don't need the copy, because it writes the English game as a new file. Run this in the folder that has both files:

```
xdelta3 -d -s "your dump.nds" ie3-ogre-ds-english.xdelta "Inazuma Eleven 3 The Ogre (English).nds"
```

### Existing saves

Saves from the 2025 patch and from the Japanese game loaded fine in the melonDS emulator, on a build shortly before v1.0. The save file usually needs the same name as the new `.nds`, so rename it to match and keep a copy of the old one.

A save started in the Japanese game has its place name and current task stored in Japanese, so those can show up as question marks. I haven't checked if that clears up as the story moves on.

## <a name="what-to-expect"></a>Known issues

### Still in Japanese

- The voices, which are the original recordings.
- The Nintendo Wi-Fi screens. The service has closed, so I left them alone. Some show question marks where the English font has no matching Japanese character.
- The staff credits, and the shop signs in the 3D scenery.
- The keyboards for friend codes and cinema passwords.
- The index tabs in the player binder. The game sorts players by their Japanese names, so English letters there would point to the wrong players. The binder's other order, by area, is in English.
- The artists' notes on some drawings in the picture gallery.

### Smaller issues

The records can say things like "1 goals", and a few words are squeezed to fit their buttons. [DETAILS.md](DETAILS.md#still-japanese-or-not-quite-right) has the rest.

## <a name="if-something-goes-wrong"></a>Troubleshooting

- **"The file you are trying to patch is not the right one", or "target window checksum mismatch":** the file isn't a clean dump of the Japanese Ogre version. Usually it already has a patch in it, or it's *Spark* or *Bomber*. Compare it with the [first table](#requirements), or check that a trimmed dump is exactly 469,515,692 bytes.
- **The title logo or most menus are still Japanese:** you've probably opened your unpatched dump, or a game with the 2025 patch, instead of the new file. Check its size against the [second table](#installation).
- **It doesn't start, or freezes, on your flashcart:** I've only tried a DS Pico. Try the same file in the melonDS emulator, and tell me which cart you have.
- **A scouting password from a list online finds nobody:** the eight passwords usually listed are from *Inazuma Eleven 2*. The Ogre never checks them, in Japanese or in English. Search by the player's name instead, once your scouting level is high enough. That should find seven of the eight players.

## <a name="testing-and-reports"></a>Testing

I ran the build just before v1.0 on my original 3DS, from a DS Pico flashcart. There was no stutter and the keyboard looked right. Only three messages have changed since. Most other checks were done in the melonDS emulator.

Nobody has played it from start to finish yet. The scouting search, tournaments, practice games, shops and a real link between two consoles haven't been tested in play. [TESTING.md](TESTING.md) has the full list.

You can report a problem in [issue #1](https://github.com/Akoi89/ie3-ogre-ds-english-patch/issues/1) or open a new one. A photo and where you were in the game are enough. Reports that it works on other flashcarts are useful too.

## <a name="all-the-documents"></a>Documentation

- [RELEASE_NOTES.md](RELEASE_NOTES.md): changes from the 2025 patch, and the version history
- [TESTING.md](TESTING.md): what's been tested and what hasn't
- [DETAILS.md](DETAILS.md): where the English comes from, what's still Japanese, and how the patch works
- [`tools/`](tools/): the scripts for reading the game's files, the code changes and the checks

## Credits

- **Nomura-RH:** the August 2025 English patch this one is built on, which brought the story and some of the menus into English. Their posts are gone now. In October 2025 Caedus_Ren passed on that Nomura-RH was happy for the patch to be shared and improved. If you're Nomura-RH and want something changed or taken down, open an issue and I'll do it.
- **Level-5:** the game.
- **Nintendo:** the European 3DS version, *Team Ogre Attacks!*, where the official English text and graphics come from.
- [melonDS](https://melonds.kuribo64.net/), xdelta3 (Joshua MacDonald) and Delta Patcher.

### AI assistance

The tooling was written with LLM assistance (Claude, through Claude Code). I directed the work and decided which changes to include.

Most of the text is the official English, much of it already in Nomura-RH's patch. Where a line had no official English or didn't fit, the wording was written with Claude's help, with Gemini as a second opinion. The menu graphics were re-lettered with Claude's help, mostly from the game's own English lettering, and an inpainting model (LaMa) filled in the art behind some of them. Codex reviewed the code changes.

## <a name="license"></a>Licence

The scripts and documents here are under the [MIT license](LICENSE). That doesn't cover the game or its text and graphics, which belong to Level-5 and Nintendo and aren't mine to license. No game is distributed here, so you need your own copy.

This is an unofficial fan patch. It isn't affiliated with or endorsed by Level-5, Nintendo or anyone who owns the game.
