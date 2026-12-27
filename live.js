let context;
let graph;

const edges = [20,32,40,50,63,80,100,125,160,200,250,315,400,500,630,800,
               1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000,20000];
let selected;
const columns = edges.slice(1).map((end, i) => {
  const button = document.createElement('button');
  button.type = 'button';
  button.title = edges[i] + '–' + end + ' Hz';
  button.setAttribute('aria-label', button.title);
  button.setAttribute('aria-pressed', 'false');
  button.innerHTML = '<i></i>';
  if (i % 3 === 0) {
    const hz = edges[i];
    button.insertAdjacentHTML('beforeend', '<span>' + (hz >= 1000 ? hz/1000+'k' : hz) + '</span>');
  }
  button.onclick = () => {
    selected?.setAttribute('aria-pressed', 'false');
    selected = selected === button ? null : button;
    selected?.setAttribute('aria-pressed', 'true');
    document.getElementById('reading').value = selected?.title || 'Đỉnh toàn phổ';
  };
  document.getElementById('plot').append(button);
  return button;
});

function drawSpectrum() {
  const {meter, bins} = graph;
  meter.getFloatFrequencyData(bins);
  const step = context.sampleRate / meter.fftSize;
  let strongest = -Infinity;
  let label = 'Chưa có tín hiệu';
  columns.forEach((button, i) => {
    let peak = Math.ceil(edges[i] / step);
    for (let k = peak + 1; k * step < edges[i+1]; k++) {
      if (bins[k] > bins[peak]) peak = k;
    }
    const level = bins[peak];
    button.firstChild.style.height = Math.max(0, Math.min(100, (90 + level) / 0.9)) + '%';
    const detail = level > -90 ? Math.round(peak * step) + ' Hz · ' + Math.round(level) + ' dB' : '≤ −90 dB';
    button.title = button.getAttribute('aria-label') + ' | ' + detail;
    if (level > strongest && level > -90) {
      strongest = level;
      label = 'Đỉnh ≈ ' + detail;
    }
  });
  document.getElementById('reading').value = selected?.title || label;
}

function filter(type, frequency, q = 1) {
  const node = context.createBiquadFilter();
  node.type = type;
  node.frequency.value = frequency;
  node.Q.value = q;
  return node;
}

function smooth(param, value) {
  param.setTargetAtTime(value, context.currentTime, 0.018);
}

function disconnectAudio() {
  for (const button of columns) {
    button.firstChild.style.height = '0';
    button.title = button.getAttribute('aria-label');
  }
  get('reading').value = 'Phát để xem phổ';
  if (!graph) return;
  clearInterval(graph.timer);
  for (const node of graph.nodes) node.disconnect();
  graph = null;
}

function startAudio(media) {
  context ??= new AudioContext({sampleRate:48000});
  context.resume();
  if (graph) return;
  const input = context.createMediaElementSource(media);
  // Keep the long FFT for display separate from the low-latency noise control.
  const meter = context.createAnalyser();
  meter.fftSize = 16384;
  meter.smoothingTimeConstant = 0.45;
  const bins = new Float32Array(meter.frequencyBinCount);
  input.connect(meter);
  const dry = context.createGain();
  const wet = context.createGain();
  const analyser = context.createAnalyser();
  analyser.fftSize = 4096;
  analyser.smoothingTimeConstant = 0.55;
  const spectrum = new Float32Array(analyser.frequencyBinCount);
  const centers = [250, 500, 1000, 2000, 4000, 8000, 14000];
  const reducers = centers.map(hz => filter('peaking', hz, 1.4));
  const hiss = filter('highshelf', 4500);
  const bass = filter('lowshelf', 120);
  const mid = filter('peaking', 1000);
  const treble = filter('highshelf', 6000);
  const limiter = context.createDynamicsCompressor();
  limiter.threshold.value = -3;
  limiter.knee.value = 1;
  limiter.ratio.value = 20;
  limiter.attack.value = 0.001;
  limiter.release.value = 0.1;
  input.connect(dry).connect(context.destination);
  input.connect(analyser);
  const chain = [...reducers, hiss, bass, mid, treble, limiter, wet];
  for (let i = 1; i < chain.length; i++) chain[i-1].connect(chain[i]);
  wet.connect(context.destination);
  dry.gain.value = get('bypass').checked ? 1 : 0;
  wet.gain.value = 1 - dry.gain.value;

  // Reduce quiet bands gradually and leave strong musical peaks alone.
  const timer = setInterval(() => {
    if (media.paused) return;
    drawSpectrum();
    if (!graph.strength) return;
    analyser.getFloatFrequencyData(spectrum);
    centers.forEach((hz, index) => {
      const bin = hz * analyser.fftSize / context.sampleRate;
      let peak = -120;
      for (let i = Math.floor(bin / Math.SQRT2); i <= bin * Math.SQRT2; i++) {
        peak = Math.max(peak, spectrum[i]);
      }
      const attenuation = Math.min(16, Math.max(0, (-48 - peak) * 0.65));
      smooth(reducers[index].gain, -graph.strength * attenuation);
    });
  }, 40);
  graph = {dry, wet, analyser, reducers, hiss, bass, mid, treble, timer,
           meter, bins, nodes:[input, dry, analyser, meter, ...chain], notches:[]};
  updateAudio();
}

function updateAudio() {
  if (!graph) return;
  const bypass = get('bypass').checked;
  smooth(graph.dry.gain, bypass ? 1 : 0);
  smooth(graph.wet.gain, bypass ? 0 : 1);
  graph.strength = form.elements.noise.valueAsNumber / 100;
  smooth(graph.hiss.gain, -6 * graph.strength);
  if (!graph.strength) {
    for (const node of graph.reducers) smooth(node.gain, 0);
  }
  for (const key of Object.keys(bands)) {
    smooth(graph[key].gain, form.elements[key].valueAsNumber);
  }
  const values = get('enabled').checked ? get('freq').value.split(',').map(Number) : [];
  const valid = values.length <= 12 && values.every(n => Number.isInteger(n) && n >= 20 && n <= 20000);
  const frequencies = valid ? [...new Set(values)] : [];
  if (graph.signature === frequencies.join()) return;
  graph.signature = frequencies.join();
  graph.analyser.disconnect();
  for (const node of graph.notches) node.disconnect();
  graph.notches = frequencies.map(hz => filter('notch', hz, 30));
  let tail = graph.analyser;
  for (const node of graph.notches) tail = tail.connect(node);
  tail.connect(graph.reducers[0]);
}
