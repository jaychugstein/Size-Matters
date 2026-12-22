# Size Matters

![Size Matters](images/banner.png)

How good is your eye? Everything in Size Matters is drawn in pixels, and every thing is an exact number of lit
pixels. The thing with the most lit pixels is the biggest. Not the tallest, not the widest: the most pixels.
Dark details drawn on a thing (the dots on a pizza, the windows on a house) don't count.

Stretch the giraffe explains it all, then it's you against your own eye: which one is bigger, where exactly is
half, and which two are the same size?

By **Jay Chugstein** (jaychugstein) · MIT License · Made for the **Arduboy FX and FX-C** (it uses the FX flash chip).

## Get it

- **In your browser:** [play it now](https://jaychugstein.github.io/Size-Matters/) (works on phones too)
- **On your Arduboy, the easy way:** [open this page and click once](https://jaychugstein.github.io/Arduboy-Collection/). It puts all 15 of my games on an FX or FX-C, this one included, and replaces what's on there now
- **Just this game, on an Arduboy FX-C** (USB-C socket): [download SizeMatters-FX-C.arduboy](https://github.com/jaychugstein/Size-Matters/raw/main/release/SizeMatters-FX-C.arduboy)
- **Just this game, on an Arduboy FX** (micro USB socket): get SizeMatters.arduboy from [Releases](https://github.com/jaychugstein/Size-Matters/releases/latest)
- To put a download on, open the [Arduboy Web Flasher](https://bateske.github.io/ArduboyWebFlasher/) in Chrome or Edge and pick the file
- **On your POOM:** [install it from this page](https://jaychugstein.github.io/POOM-Apps/#arduboy)
- **All 15 of my games together:** [The Jay Chugstein Collection](https://github.com/jaychugstein/Arduboy-Collection)

![](images/screenshot1.png) ![](images/screenshot2.png)
![](images/screenshot3.png) ![](images/screenshot4.png)
![](images/screenshot5.png) ![](images/screenshot6.png)
![](images/screenshot7.png) ![](images/screenshot8.png)

## Four modes

- **CUT IT IN HALF:** 10 cuts. Slide the line to where it splits the thing into two equal halves. Every thing can be
  split exactly 50/50, so a PERFECT always reads 50% / 50%. Points for how close you get.
- **WHICH IS BIGGER:** two things, pick the bigger one. Go for a streak: how many in a row can you get?
  They get closer every round, down to 3% apart.
- **TWINS:** three things, two of them exactly the same size. Find the pair. 3 lives: how many pairs can you find?
- **TEST:** 20 questions of every kind, closer every question, graded A+ to F with a rank from PIXEL PERFECT
  to BLIND AS A BAT.

Over 125 things to judge, from animals and food to puzzle pieces, optical illusions, mazes and static, each drawn at
21 exact sizes. No clock: take your time, but quick answers earn a bonus. Each mode keeps its best, and the menu
shows your best grade on the test.

## Controls

B (the outer button) is the main button.

| Button | What it does |
|---|---|
| Left / Right | Turn sound on or off (title screen) · pick a thing · slide the cut line |
| Up / Down | Pick a mode · slide the cut line (when it runs across) |
| B | Start · choose · next |
| A | Skip Stretch's talk · un-pick a twin · menu (at the end) · title (from the menu) |

## Install

Load `release/SizeMatters.arduboy` (FX) or `release/SizeMatters-FX-C.arduboy` (FX-C) with any FX-aware uploader or cart builder (for example the Arduboy Cart Builder,
the Arduboy Web Flasher or the Arduboy-Python-Utilities). Or use the separate files, which are for the FX: `release/SizeMatters.hex`,
`release/SizeMatters-fxdata.bin` (the FX data) and `release/SizeMatters-fxsave.bin` (the save area, for your bests).

## Building from source

The sketch is in `SizeMatters/` and needs the **Arduboy2**, **ArduboyFX** and **ArduboyTones** libraries.

* **Arduino IDE:** open `SizeMatters/SizeMatters.ino`, pick an Arduboy FX board, compile, then upload
  `SizeMatters/fxdata/fxdata.bin` as the FX development data.
* **Command line:** `./build.sh` (set the library paths at the top) → `build/SizeMatters.hex`.

Every picture comes from Python scripts in `art/` (they need numpy, scipy and Pillow):

```
cd art
python3 make_art.py   # every thing at every size, the cut pictures, the title, Stretch and the fonts -> SizeMatters/fxdata/ and fxdata.h
```

`art/objects.py`, `objects2.py` and `objects3.py` draw the things, `art/patterns.py` the mazes, static and other
patterns, and `art/balance.py` evens out each cut picture so it can be split exactly in half. `art/giraffe.py` draws
Stretch, and `art/rockfont.py`, `art/scissors.py` and `art/fonts.py` the title and lettering. `art/preview.py` draws
sheets of the things to look over.

## Browser version

`docs/` is a small web page that runs the real game files in the
[Ardens](https://github.com/tiberiusbrown/Ardens) emulator (MIT, by Peter Brown). It's served by GitHub
Pages from the `docs` folder.

## Credits

Made by Jay Chugstein (jaychugstein). I didn't make the parts below. These people did, and I'm grateful to every one of them.

| What | Who | Licence |
| --- | --- | --- |
| [Arduboy2](https://github.com/MLXXXp/Arduboy2) | Scott Allen, from the [Arduboy library](https://github.com/Arduboy/Arduboy) by Kevin Bates and others | BSD-3-Clause |
| [ArduboyFX](https://github.com/MrBlinky/ArduboyFX) | Mr.Blinky | CC0 |
| [ArduboyTones](https://github.com/MLXXXp/ArduboyTones) | Scott Allen | MIT |
| [Arduino AVR core](https://github.com/arduino/ArduinoCore-avr) | Arduino and its contributors | LGPL-2.1 |
| [Ardens](https://github.com/tiberiusbrown/Ardens), the emulator that runs the browser version | Peter Brown | [MIT](docs/ARDENS_LICENSE.txt) |

The [Arduboy](https://www.arduboy.com) was created by Kevin Bates. This is a fan-made game. It isn't made, approved or supported by Arduboy.

## License

MIT. See [LICENSE](LICENSE).
