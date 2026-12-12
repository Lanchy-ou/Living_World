interface TimerExtension { TIME_ELAPSED_EXT: number; GPU_DISJOINT_EXT: number }

// The bare page owns the context during this pass. Never use animation callback
// intervals as a proxy for work completed by the GPU.
export async function benchmark(gl: WebGL2RenderingContext, draw: () => void) {
  const timer: TimerExtension | null = gl.getExtension("EXT_disjoint_timer_query_webgl2");
  const pixel = new Uint8Array(4);
  const sync = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
  const samples: number[] = [];
  const queries = timer ? Array.from({ length: 16 }, () => gl.createQuery()!) : [];
  let discarded = 0;
  const channel = new MessageChannel();
  const yieldTask = () => new Promise<void>(resolve => {
    channel.port1.onmessage = () => resolve();
    channel.port2.postMessage(0);
  });
  try {
    // Compile, upload, and drain any prior work before opening this row's window.
    for (let i = 0; i < 8; i++) draw();
    sync();
    if (timer) gl.getParameter(timer.GPU_DISJOINT_EXT);
    const start = performance.now();
    let frames = 0;
    do {
      if (timer) {
        for (const query of queries) {
          gl.beginQuery(timer.TIME_ELAPSED_EXT, query);
          draw();
          gl.endQuery(timer.TIME_ELAPSED_EXT);
        }
        gl.flush();
        // WebGL only exposes results after returning to the event loop. Bound
        // outstanding work to this batch and wait for its last frame to finish.
        do {
          await yieldTask();
          if (gl.isContextLost()) throw Error("WebGL context lost during timing");
        } while (!gl.getQueryParameter(queries[queries.length - 1], gl.QUERY_RESULT_AVAILABLE));
        frames += queries.length;
        if (gl.getParameter(timer.GPU_DISJOINT_EXT)) {
          discarded += queries.length;
          continue;
        }
        for (const query of queries) samples.push(gl.getQueryParameter(query, gl.QUERY_RESULT) / 1e6);
      } else {
        for (let i = 0; i < 16; i++) {
          const before = performance.now();
          draw();
          sync();
          samples.push(performance.now() - before);
          frames++;
        }
        await yieldTask();
        if (gl.isContextLost()) throw Error("WebGL context lost during readback");
      }
    } while (performance.now() - start < 6000);
    const elapsedMs = performance.now() - start;
    if (!samples.length) throw Error("No valid timer samples after GPU disjoint events");
    samples.sort((a, b) => a - b);
    const frameMs = samples.reduce((sum, n) => sum + n, 0) / samples.length;
    return {
      method: timer ? "EXT_disjoint_timer_query_webgl2" : "readPixels",
      shadows: "redrawn every frame",
      frames, elapsedMs, validSamples: samples.length, discarded,
      frameMs, gpuMs: timer ? frameMs : null, p95Ms: samples[Math.floor(samples.length * 0.95)],
      fps: frames * 1000 / elapsedMs,
    };
  } finally {
    for (const query of queries) gl.deleteQuery(query);
    channel.port1.close();
    channel.port2.close();
  }
}
