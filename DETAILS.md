# Details

The long version: where the English comes from, what's still Japanese or a little off, and how the patch works. Install steps are in the [README](README.md).

## Where the English comes from

- **Story and match lines.** They come from Nomura-RH's 2025 patch, which uses Nintendo's English from the European 3DS version. 533 story lines were still Japanese there, and they're still Japanese in the files of Nintendo's version too. For 451 of them I used the same line from my [Inazuma Eleven 1･2･3 patch](https://github.com/Akoi89/ie123-3ds-english-patch). The other 82 are repeated phone hints that use the English of an identical line. Two "current task" messages were still Japanese too, and use the lines from my 1･2･3 patch.
- **Names.** The player names all match the European version. So do the items and special moves. Tournament, club, team and music names were still Japanese in places and use the European names now. 18 small teams aren't in the European version, so their English names were made up for this patch.
- **Menu messages.** About 320 of them, from Nintendo's English menus wherever the same message exists there. A few are shorter so they fit the DS screen.
- **Scouting passwords.** The game still carries the file of eight passwords from *Inazuma Eleven 2*, and I put the English one in. It makes no difference in play, because the search never reads it for those eight players. The Japanese original doesn't either. Seven of the eight can be found by typing their name once your scouting level is high enough.
- **Help pages.** All 86 of them, nearly all with Nintendo's English text. A few lines were changed or written to suit the DS. Eight more pages, about linking with *Inazuma Eleven 2* and the *Spark* and *Bomber* versions, were put into English for this patch.
- **Menu pictures.** The lettering is cut from the game's own English pictures where they had the right words, and set in the same style where they didn't.
- **Opening movie.** The logos and the big flying letters come from the European 3DS version's movie, converted to the DS format. The rest of the video is unchanged. The song has the official subtitles, timed again to fit the DS video.
- **Link screens.** The logos of *Inazuma Eleven 2* and *3* there, and on the help page about linking, come from the title screens of the European versions.
- **Picture gallery.** 100 pictures have a title, and those use Nintendo's English names. I shortened "Special Moves" to "Moves" so the titles stay clear of the drawings.

## <a name="still-japanese-or-not-quite-right"></a>Still Japanese, or not quite right

Japanese on purpose:

- the voices
- the Nintendo Wi-Fi screens, since the service closed. Some show question marks where the English font has no matching Japanese character
- the staff credits, and shop signs in the 3D scenery
- the artists' notes on some gallery drawings
- the keyboards for friend codes and cinema passwords
- the index tabs in the player binder. The game sorts players by their Japanese names, so English letters would point to the wrong ones
- the Japanese characters inside some team emblems, and the element signs drawn on one of the player screens

Small things you may notice:

- "1 goals" and "1 caps" in the records
- a few words are squeezed to fit their button, like "Commands" and "Confirm", and "Speaker" touches its icon
- short messages in some wireless pop-ups sit a little to the right of the middle
- the "OK" on pop-up buttons is spaced a little wide
- a few help pages are missing a space, like "TP(technical". They're that way in Nintendo's version
- "key man" in one place and "Key player" in another

## How it works

The patch is one xdelta file. It holds only the differences between the Japanese game and the English one, so it does nothing without your own dump.

The keyboard needed changes to the game's code, not only new pictures. The Japanese keyboard turns each key into a kana and lets you change it after typing. The English one stores plain letters. In the name fields it puts each in its own box and stops at 11. Team names typed with it came out in pieces on the wireless screens, because two of the game's text routines expected every letter to be as wide as a Japanese one. Those are fixed too.

The game reserves space for its menu pictures by counting the pieces it can see, but it copies every piece in the file. A picture with spare pieces overwrites the next one on screen. Every changed picture is checked for that.

The scripts for reading the files, the code changes and the checks are in [`tools/`](tools/).
