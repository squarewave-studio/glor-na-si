# Glór na Sí

Voice of the Mound. An instrument by Joe Holland, developed during the Synthux residency 2026.

Glór na Sí is a Simple Touch instrument inspired by the passage and chamber at Newgrange. I wanted to hear what an imagined ceremony might sound like from outside the mound, then walk towards it. Layer voices, frame drum and material sounds in independent loops. Source places the next sound. Listen moves your listening position through the passage and chamber.

- [Play the Newgrange browser instrument](https://squarewave-studio.github.io/glor-na-si/) and choose **Tour** to record a scene step by step.
- [Read the hardware manual](docs/MANUAL.md) or [download the printable Quick Manual](web/Glor-na-Si-Quick-Manual.pdf).
- [Download the v0.9.0 firmware](https://github.com/squarewave-studio/glor-na-si/releases/download/v0.9.0/GlorNaSi-v0.9.0.bin) or [browse all releases](https://github.com/squarewave-studio/glor-na-si/releases).
- [Watch the hardware demonstration](https://youtu.be/-YOGiZ0BaS8).
- [Get the K1.1 faceplate artwork, KiCad project and 1:1 fit proof](hardware/faceplate/). [Watch the 50-second layer walkthrough](https://squarewave-studio.github.io/glor-na-si/faceplate-k1-1.mp4). Check the fit and rear clearance on a sample before ordering a batch.

Every feature in v0.9.0 works with nothing soldered to the faceplate. The optional light sensor is designed to add another way to play. Firmware support for it is in development.

## Play on Simple Touch

In v0.9.0, Pitch is at the top left, Level at the top right and Motion at the bottom left. The [hardware manual](docs/MANUAL.md) also lists the v0.8.0 positions.

Connect the board’s audio output and choose Voice with the right switch in the middle. Move **Source** towards the chamber and hold **P05 Aah**. While the note sounds, move **Listen** towards the entrance to hear it from further away.

Tap **P10** to arm a loop or hold it while tapping a sound pad on an empty layer to latch a sound. Each layer remembers its own **Speed**. **Motion** is neutral at noon. The left switch sets Motion Rate and the right switch selects Drum, Voice or Material. The [hardware manual](docs/MANUAL.md) covers installation and the full pad map.

To rebuild published firmware, use the matching source archive attached to its release. The root firmware tree is from an earlier build.

## Play in the Browser

Choose **Sound** to play freely, or **Tour** to start with a drum rhythm, add voice and material loops, then move the listener into the chamber. Finish Tour to keep your loops playing, or choose Explore Controls for an optional walkthrough. Open Manual from the header for the browser controls and sound pad map. The browser runs on its own using WebAssembly and Web Audio. It has dedicated Mute Loop, Clear Layer and Sí Phrases buttons.

The [online hardware manual](https://squarewave-studio.github.io/glor-na-si/manual.html#hardware) includes a clickable board diagram. The browser instrument, tour and manuals are served from `web/` by the GitHub Pages workflow. To preview locally from the repository root, run `python3 -m http.server 8000 --directory web` and open [localhost:8000](http://localhost:8000/).

## About

Glór na Sí is an instrument built on the archaeoacoustics of Brú na Bóinne. I live close enough to the site that this felt like the obvious thing to make. The passage tombs of the Boyne Valley have been studied for their acoustics. The chambers ring. They hold onto some frequencies and let the rest fall away, and people have noticed this for as long as anyone has stood inside them.

Archaeoacoustics asks whether any of that was deliberate. I don't know, and the instrument doesn't need an answer.

So it treats a chamber the way you'd treat a bell or a length of pipe. Something goes in, the space decides what comes back out. I kept the source sounds simple so you can hear how the space changes them. That thinking comes from Rings and Elements, and further back from Karplus-Strong and the VL1. Nothing is sampled either. The space is the instrument.

The one thing I keep returning to is the roof-box at Newgrange. For a few minutes around the winter solstice, light comes through a gap above the entrance and travels the whole length of the passage. A narrow opening that reaches all the way in, but only under the right conditions. The passage and chamber shape the instrument. Separate faders place sounds and move the listener through that space.

## Credits and Licence

Glór na Sí derives from [Synthux TouchString](https://github.com/Synthux-Academy/TouchString). The browser runtime is by [Jon Waterschoot](https://github.com/jonwaterschoot). See [credits](CREDITS.md), the [MIT licence](LICENSE) and the component licences included with the release source. Newgrange stone drawings are credited to Claire O'Kelly in the browser interface and linked to their reference publication.
