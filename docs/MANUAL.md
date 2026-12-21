# Glór na Sí · Hardware Manual

Voice of the Mound by Joe Holland. This guide covers **v0.9.0** on the Synthux Simple Touch 2.

[Quick Manual and pad map (PDF)](../web/Glor-na-Si-Quick-Manual.pdf) · [Interactive board diagram](https://squarewave-studio.github.io/glor-na-si/manual.html#hardware) · [Browser instrument](https://squarewave-studio.github.io/glor-na-si/)

## Install the Firmware

**Using v0.8.0?** Level is at the top left, Motion at the top right and Tuning / Pitch / Size at the bottom left. The left fader was called Play From. The table below follows v0.9.0.

1. Download [GlorNaSi-v0.9.0.bin](https://github.com/squarewave-studio/glor-na-si/releases/download/v0.9.0/GlorNaSi-v0.9.0.bin). For other versions, check the firmware and control layout in [GitHub Releases](https://github.com/squarewave-studio/glor-na-si/releases).
2. Connect the Simple Touch to your computer with a USB data cable. On the Daisy Seed, hold **BOOT**, press and release **RESET**, then release **BOOT**.
3. In a WebUSB-capable browser such as Chrome, open the [Daisy Web Programmer](https://electro-smith.github.io/Programmer/). Connect to the board in DFU mode, choose the Glór na Sí `.bin` and program it. When programming finishes, reset the board if it does not restart.
4. Connect the board’s audio output and start with your speakers or headphones at a low level.

## Place a Sound

Choose **Voice** with the right switch in the middle. Move **Source** up towards the chamber and hold **P05 Aah**, the centre sound pad. Move **Listen** down towards the entrance while the note sounds. The note stays where you placed it. Loops remember where each sound started, so you can walk past sounds recorded at different points in the passage.

## K1.1 Faceplate

Every feature in v0.9.0 works with nothing soldered to the faceplate. Use the original touch pads as usual. The entrance stone below the name can be wired to P01. Both places then play the same sound. In Voice, try P05 followed by P01 to hear Aah a fifth higher.

The opening above the door is for an optional light sensor. Firmware support is in development. The idea is to change the sound by shading the opening with your hand.

[KiCad files and fit proof](../hardware/faceplate/) · [Watch the layers change](https://squarewave-studio.github.io/glor-na-si/faceplate-k1-1.mp4)

## Knobs, Faders and Switches

<img src="../web/plate-front.png" width="460" alt="K1.1 faceplate with Pitch, Time, Character and Level above Motion and Speed">

| Where | Control | What It Does |
| --- | --- | --- |
| Left fader, S36 | Source | Places your next sound along the route from outside to the chamber. |
| Right fader, S37 | Listen | Moves the listening position along the same route. |
| Top row, first, S31 | Pitch | Drum tuning, Voice pitch or Material size. |
| Top row, second, S32 | Time | Drum and Material decay, or Voice swell and release. |
| Top row, third, S33 | Character | Drum hardness, Voice drift or Material force. |
| Top row, fourth, S34 | Level | Volume for the selected layer, including its loop. |
| Bottom left, S30 | Motion | Neutral at noon. Left sweeps lower or darker, right sweeps higher or brighter. It moves drum tuning and hardness, voice pitch and level or material size and force. |
| Bottom right, S35 | Speed | The selected layer’s playback speed from 25% to 400%, with 100% at noon. Changes timing without transposing the sounds. |
| Left switch, S09/S10 | Motion Rate | Down Slow, middle Medium and up Fast. The rate applies across layers. |
| Right switch, S07/S08 | Layer | Down Drum, middle Voice and up Material. Other layers keep playing. |

On both faders, slide up from the sunrise outside, through the passage and into the chamber marked by the mound. The two switches sit on the touch plate below the knobs. Each layer remembers its knob settings. After changing layers, turn a knob through its stored position to pick up that setting. Both faders follow the physical controls directly.

## Sound Pads

| Pad | Drum | Voice | Material |
| --- | --- | --- | --- |
| P00 | Hoop Click | Fourth Up | Twig |
| P01 | Rimshot | Fifth Up | Wood |
| P02 | Hoop Knock | Octave Up | Bones |
| P03 | Edge Skin | Hmm | Seed Shake |
| P04 | Mid Skin | Ooh | Stone Taps |
| P05 | Centre | Aah | Clap |
| P06 | Inner Skin | Hoo | Scrape |
| P07 | Outer Skin | Aww | Brush |
| P08 | Edge Stick | Undertone | Small Roarer |
| P09 | Hard Stick | Head Voice | Large Roarer |

The five pitched Voice pads reuse the last vowel you played. Hold either roarer pad in Material to swing it, with **Source** outside or in the chamber.

## Latch, Record and Erase

| To Do This | On Simple Touch |
| --- | --- |
| Latch a sound | With the layer empty and unarmed, hold **P10**, tap a sound pad and release **P10**. A vowel or roarer sustains. A drum or material strike repeats about twice a second at normal Speed. |
| Stop a latch | Hold **P10** for about 0.6 seconds on the layer you latched. |
| Record a loop | Tap **P10** on an empty layer to arm. Your first sound starts recording. Tap **P10** again to close the loop. Each layer has its own loop length. |
| Add to a loop | Tap **P10** while the loop is playing to overdub. Tap again to finish. |
| Mute and unmute | On a playing loop, hold **P10** for about 0.6 seconds to mute. Tap **P10** to bring it back. |
| Erase a pad’s events | Hold **P11** and the sound pad as its events come round. Hold through a full cycle to erase every occurrence. |
| Clear the selected layer | Tap and release **P11**. Within two seconds, press it again and hold for about three seconds until the rapid LED blink ends. This also works during overdub. |

The LED alternates dim and bright when armed, stays bright during recording with dips on captured hits and glows between hits during playback. A rapid blink indicates an armed clear. Loops are kept in memory until power off.

## Sí Phrases

In Voice, hold **P10 + P11** for about two seconds, then tap a sound pad to play a phrase. Hold the pair again to return to the vowels. With **Character** high, a held Voice sound placed inside the mound can also bring in phrases while you play.

## Play in the Browser

Choose **Sound** to play or **Tour** to build a scene through Drum, Voice and Material. Follow the highlighted controls to place and record each layer, then move **Listen** through the passage. Finish Tour to keep your new mix playing. Stop Tour restores your earlier session. The browser’s Manual button opens the sound pad map and a guide to all the controls. It uses dedicated buttons for muting, clearing and Sí Phrases. The P10 latch gesture above is specific to the hardware.
