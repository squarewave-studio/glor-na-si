const layers = [
  {
    layer: 'Drum',
    place: 'near the entrance (0 m)',
    range: [-1.5, 1.5],
    record: 'Play Centre, Rimshot, Centre and Edge Stick for a beat, or try your own pattern.',
  },
  {
    layer: 'Voice',
    place: 'in the chamber',
    range: [19, 22],
    record: 'Hold Aah or Ooh for a moment, then try Fifth Up. The drum loop keeps playing.',
  },
  {
    layer: 'Material',
    place: 'partway along the passage (around 9 m)',
    range: [7, 11],
    record: 'Try Stone Taps, Twig and Clap to add texture over your drum and voice loops.',
  },
];

export const tourSteps = [
  ...layers.flatMap(({ layer, place, range, record }) => [
    { type: 'layer', title: layer, layer, cue: `Choose ${layer} on the Layer switch.` },
    { type: 'place', title: `Place the ${layer}`, range, cue: `Move Play From ${place}. Look for the diamond on the drawing.` },
    { type: 'record', title: `Record a ${layer} Loop`, record },
  ]),
  {
    type: 'listen', title: 'Walk Into the Chamber', range: [19, 22],
    cue: 'Move Listen slowly from the entrance through the passage. Hear how your three loops change as you approach the chamber.',
  },
  {
    type: 'control', title: 'Balance the Layers', target: '[data-control="S31"]',
    cue: 'Choose a layer and turn Level to bring it forward or tuck it into the mix. The other layers keep playing.',
  },
  {
    type: 'control', title: 'Shape a Sound', target: '[data-control="S32"]',
    cue: 'Try Swell on Voice for a slower entrance or Decay on Drum and Material for a longer tail. The bottom-left knob changes Tuning, Pitch or Size. Hardness, Drift and Force change the character of each layer.',
  },
  {
    type: 'control', title: 'Add Motion', target: '[data-control="S34"]',
    cue: 'Start at noon. Turn left for lower or darker movement, or right for higher or brighter movement. Try another Motion Rate while the loop plays.',
  },
  {
    type: 'control', title: 'Change the Loop Speed', target: '[data-control="S35"]',
    cue: 'Turn Loop Speed to stretch or speed up the selected layer. Its notes keep their pitch. Switch layers to hear the other loops at their own speeds.',
  },
  {
    type: 'control', title: 'Keep Playing', target: '.sequence-controls',
    cue: 'Finish Tour to keep this mix. Then use P10 Sequence to add notes and P11 Erase Pads to remove a sound from the loop. The Manual has the full pad map for each layer.',
  },
];
