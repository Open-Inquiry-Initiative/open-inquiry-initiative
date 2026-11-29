// Adapter for the pinned local Hydra controller. No model or network use.
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { resolve } from 'node:path';
const run = promisify(execFile);
const [controller, python, artifact, digest] = process.argv.slice(2);
const { execute, budget } = await import(pathToFileURL(resolve(controller)));
const validator = fileURLToPath(new URL('./vortex.py', import.meta.url));
const result = await execute({
  task: { id: 'ksi-vortex', prompt: 'Verify local Taylor–Green evidence',
    category: 'scientific-verification', answer: 'PASS' },
  models: [{ id: 'ksi-vortex-v1', provider: 'ksi', digest, local: true,
    capabilities: ['completion'], estimatedBytes: 1, context: null,
    profile: { role: 'specialist', categories: ['scientific-verification'], prior: 1 } }],
  providers: new Map([['ksi', { async generate(_model, _task, _limits, signal) {
    const start = performance.now();
    const argv = ['-B', validator, 'verify', artifact, '--digest', digest];
    let answer;
    try {
      answer = (await run(python, argv, { signal })).stdout.trim();
    } catch (error) {
      if (![1, 2].includes(error.code) || !['FAIL', 'BLOCKED'].includes(error.stdout.trim())) {
        throw error;
      }
      answer = error.stdout.trim();
    }
    return { answer, metrics: { wallMs: performance.now() - start, stopReason: 'exit' } };
  } }]]),
  limits: { ...budget, attempts: 1, timeoutMs: 10000, threads: 1 },
});
console.log(JSON.stringify({ outcome: result.record.outcome, verdict: result.output,
  attempts: result.record.attempts.length, duration_ms: result.record.durationMs }));
