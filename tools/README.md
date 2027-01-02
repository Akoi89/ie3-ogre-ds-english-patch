# Tools

These are the file readers, code patches and checks from the English patch, for anyone who wants to work on the game's files.

This isn't the full build. The rest of it needs files made from Nintendo's games (text, fonts, graphics), so you can't rebuild the patch from this folder. There's no game data in here.

## <a name="what-you-need"></a>Requirements

- Python 3. I used 3.13.
- The packages: `pip install numpy pillow unicorn keystone-engine capstone` (`capstone` is only for `kbpatch.py`).
- These files, in two folders next to `tools`:

| File | What it is |
| --- | --- |
| `src/jp.nds` | your dump of the Japanese game |
| `src/en.nds` | the same game with the August 2025 English patch |
| `build/test.nds` | the game with my patch applied |

The scripts read the program and its overlays straight from these files, so there's nothing to unpack first.

## <a name="whats-here"></a>Scripts

Reading and writing the game's files:

| Script | What it does |
| --- | --- |
| `nds.py` | Reads the file system inside a `.nds`. |
| `ndscode.py` | Unpacks the main program and the overlays. |
| `lzc.py` | LZ10 compression. |
| `ssd.py` | LZ10 decompression, and reads the `.pkh`/`.pkb` packs. |
| `sfp.py` | Lists the files inside a sprite container (`.SPF_`). |
| `spd.py` | Lists and decodes the graphics in the `.SPL`/`.SPD` menu packs. Reading only. |
| `nftr.py` | Reads the game's fonts and draws text with them. |
| `pacdraw.py` | Turns a sprite piece into an image. |
| `donor.py` | Finds pieces the 2025 patch translated in one file but not in its twin, and can write pieces back into a container. |
| `spfdraw.py` | Helpers for re-lettering a sprite piece: read it, draw text on it, write it back. |
| `trim.py` | Removes unused tiles from the ends of graphics. Run by itself, it lists the files that have any. |

Code patches, each as a `PATCH` list of overlay number, address, old bytes and new bytes (-1 is the main program). There's no script here that writes them into a ROM:

| Script | What it changes |
| --- | --- |
| `kbpatch.py` | The name keyboard, with one-byte letters. |
| `profkb.py` | The Teamshare profile keyboard and its three-row text. |
| `keyart.py` | The key layouts for both keyboards and the frames round the keys (no graphics). |
| `clubsplit.py` | School and club names over two rows on the player card. |
| `screenfix.py` | Team name font, two wireless messages that ran off their box, one message position, the title in the field menu, the goal list on the results screen, and a quiz message that lost its last letters. |

Checks. They run the game's own code in an emulated processor, or read the files back:

| Script | What it checks |
| --- | --- |
| `test_typing.py` | Random typing and deleting on the name keyboard. |
| `test_nav.py` | The cursor, from every key in every direction. |
| `test_wide.py` | The frame round each key, touches all over the keys, and the page the keyboard opens on. |
| `test_caps.py` | The capital first and small letters after it, by button and stylus, and the untouched kana pages. |
| `test_field.py` | What the name field draws, compared between two ROMs. |
| `test_clubs.py` | Every school and club name on the player card. |
| `test_profile.py` | The profile keyboard: typing, saving, loading and drawing. |
| `test_boldfont.py` | Every letter of the outline font against the font file. |
| `test_quiz.py` | That no message in the quiz is cut short. |

## Examples

Run these from the folder that holds `tools`, `src` and `build`:

```
python -X utf8 tools/trim.py build/test.nds
python -X utf8 tools/test_typing.py build/test.nds 211a640
python -X utf8 tools/test_nav.py build/test.nds
python -X utf8 tools/test_wide.py build/test.nds src/en.nds
python -X utf8 tools/test_caps.py build/test.nds src/en.nds
python -X utf8 tools/test_field.py src/en.nds build/test.nds
python -X utf8 tools/test_clubs.py build/test.nds
python -X utf8 tools/test_profile.py build/test.nds
python -X utf8 tools/test_boldfont.py build/test.nds
python -X utf8 tools/test_quiz.py build/test.nds
python -X utf8 tools/test_boldfont.py src/en.nds fix
python -X utf8 tools/kbpatch.py
python -X utf8 tools/donor.py
```

On my build, `trim.py` lists no files, `test_typing.py`, `test_nav.py`, `test_wide.py` and `test_caps.py` report 0 wrong, `test_clubs.py`, `test_boldfont.py` and `test_quiz.py` end in `bad 0`, and `test_profile.py` ends in `RESULT: ok`. `211a640` is the address of the key handler. `test_boldfont.py ... fix` applies `screenfix.py` in memory before testing.

## License

MIT, see [LICENSE](LICENSE). It covers these scripts only, not the game.
