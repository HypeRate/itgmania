/* Local, synthetic demonstration. No sensors, network or personal readings. */
export function samplePulse(seconds) {
  return 138 + 18 * Math.sin(2 * Math.PI * (seconds + 12) / 96)
    + 3 * Math.sin(2 * Math.PI * (seconds + 5) / 24);
}

export function pulseFrame(seconds) {
  const bpm = Math.round(samplePulse(seconds));
  const change = bpm - Math.round(samplePulse(seconds - 30));
  const points = Array.from({ length: 61 }, (_, i) => {
    const value = samplePulse(seconds - 60 + i);
    // Fixed 110–170 range keeps changes visually comparable throughout the loop.
    return `${(i * 3).toFixed(1)} ${(36 - (value - 110) / 60 * 34).toFixed(1)}`;
  });
  return { bpm, change, trace: `M${points.join(' L')}` };
}

if (typeof document !== 'undefined') {
  for (const preview of document.querySelectorAll('[data-pulse-preview]')) {
    const toggle = preview.querySelector('.motion-toggle');
    if (!toggle) continue;
    const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
    let playing = !reducedMotion.matches;
    let inView = true;
    let active = false;
    let elapsed = 0;
    let startedAt = 0;
    let timer;
    const bpm = preview.querySelector('[data-preview-bpm]');
    const change = preview.querySelector('[data-preview-change]');
    const trace = preview.querySelector('[data-preview-trace]');

    function render(seconds) {
      const frame = pulseFrame(seconds);
      bpm.textContent = frame.bpm;
      change.textContent = `${frame.change > 0 ? '+' : frame.change < 0 ? '−' : ''}${Math.abs(frame.change)}`;
      trace.setAttribute('d', frame.trace);
      preview.style.setProperty('--heartbeat', `${60 / frame.bpm}s`);
    }

    function updateActivity() {
      const next = playing && inView && !document.hidden;
      if (next !== active) {
        if (active) elapsed += (performance.now() - startedAt) / 1000;
        active = next;
        clearInterval(timer);
        if (active) {
          startedAt = performance.now();
          timer = setInterval(() => render(elapsed + (performance.now() - startedAt) / 1000), 1000);
        }
      }
      preview.classList.toggle('motion-running', active);
      toggle.textContent = playing ? 'Pause' : 'Play';
      toggle.setAttribute('aria-label', playing ? `Pause ${preview.classList.contains('arcade') ? 'game' : 'OBS overlay'} animation` : `Play ${preview.classList.contains('arcade') ? 'game' : 'OBS overlay'} animation`);
    }

    toggle.hidden = false;
    preview.classList.add('motion-ready');
    render(0);
    updateActivity();
    toggle.addEventListener('click', () => {
      playing = !playing;
      preview.classList.toggle('motion-opt-in', playing && reducedMotion.matches);
      updateActivity();
    });
    reducedMotion.addEventListener('change', () => {
      playing = !reducedMotion.matches;
      preview.classList.remove('motion-opt-in');
      updateActivity();
    });
    document.addEventListener('visibilitychange', updateActivity);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([entry]) => {
        inView = entry.isIntersecting;
        updateActivity();
      }, { threshold: 0 }).observe(preview);
    }
  }
}
