import { BOARD, SimpleTouch } from './runtime/simple-touch.js?v=mix';
import { createProcessor } from './runtime/lan-processor.js?v=mix';

const firmware = new URL('./glor-motion29.wasm', import.meta.url);
const positionPins = {
  S07_S08: { up: 7, down: 6 },
  S09_S10: { left: 8, right: 9 },
};

function switchMessages(ref, position) {
  return Object.entries(positionPins[ref]).map(([name, index]) =>
    ({ type: 'pin', index, level: name === position ? 0 : -1 }));
}

function instrumentControls(send) {
  return {
    setControl(ref, value) { send({ type: 'adc', index: BOARD.analog[ref], value }); },
    setPad(index, down, force) { send({ type: 'pad', index, down, force }); },
    setLayer(position, controls) {
      const adc = Object.entries(controls).map(([ref, value]) => ({ index: BOARD.analog[ref], value }));
      send({ type: 'layer', adc, pins: switchMessages('S07_S08', position) });
    },
    setMotionRate(position) {
      send({ type: 'layer', adc: [], pins: switchMessages('S09_S10', position) });
    },
    sequence(layer, command, pad) { send({ type: 'sequence-command', layer, command, pad }); },
  };
}

export async function startInstrument(controls, switches, report) {
  const Context = window.AudioContext || window.webkitAudioContext;
  if (!Context) throw new Error('This browser does not support Web Audio.');

  const context = new Context({ sampleRate: 48000, latencyHint: 'interactive' });
  try {
    // Start on the user's tap, before awaiting the firmware download.
    await context.resume();
    const limiter = context.createDynamicsCompressor();
    limiter.threshold.value = -9;
    limiter.knee.value = 0;
    limiter.ratio.value = 20;
    limiter.attack.value = 0.003;
    limiter.release.value = 0.12;
    limiter.connect(context.destination);

    let output;
    let api;
    if (context.audioWorklet && typeof AudioWorkletNode === 'function') {
      const instrument = await SimpleTouch.load(context, firmware, { controls, switches, oled: false });
      output = instrument.node;
      for (const type of ['sequence', 'error', 'meter']) instrument.on(type, report);
      output.connect(limiter);
      await instrument.ready;
      api = instrumentControls(message => instrument.node.port.postMessage(message));
    } else {
      // LAN IP addresses served over plain HTTP do not expose AudioWorklet.
      // Run the same WASM and processor in buffers through Web Audio for this preview.
      const response = await fetch(firmware);
      if (!response.ok) throw new Error('The firmware could not be loaded.');
      const adc = new Array(14).fill(0);
      for (const [ref, index] of Object.entries(BOARD.analog)) adc[index] = controls[ref] ?? 0.5;
      const pins = Object.fromEntries(Object.entries(switches)
        .flatMap(([ref, position]) => switchMessages(ref, position))
        .map(({index, level}) => [index, level]));
      let bootError;
      const processor = createProcessor(context.sampleRate,
        { wasm: await response.arrayBuffer(), adc, pins, flags: 0 }, message => {
          if (message.type === 'error') bootError = new Error(message.message);
          report(message);
        });
      if (bootError) throw bootError;
      output = context.createScriptProcessor(1024, 0, 2);
      output.onaudioprocess = ({ outputBuffer, playbackTime }) => {
        // The WASM bridge accepts 1024 frames and still runs the firmware's internal blocks.
        processor.render(outputBuffer.getChannelData(0), outputBuffer.getChannelData(1), playbackTime);
      };
      api = instrumentControls(message => processor.send(message));
      output.connect(limiter);
    }
    const onStateChange = () => report({ type: 'audio-state', state: context.state });
    context.addEventListener('statechange', onStateChange);
    return {
      api,
      get state() { return context.state; },
      pause() { return context.suspend(); },
      resume() { return context.resume(); },
      close() {
        context.removeEventListener('statechange', onStateChange);
        output.disconnect();
        limiter.disconnect();
        return context.close();
      },
    };
  } catch (error) {
    await context.close();
    throw error;
  }
}
