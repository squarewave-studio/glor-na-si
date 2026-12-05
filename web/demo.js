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
];
