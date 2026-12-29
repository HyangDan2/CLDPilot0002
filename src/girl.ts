// The girl of the main, greeting and result screens: the real engine and motions on a clear canvas over the game.
import { validateManifest, buildArtwork } from '../../engine/artwork';
import { loadAction } from '../../engine/action';
import { createBlink } from '../../engine/blink';
import { IdleScene } from '../../engine/renderer';
export type Show = 'idle' | 'greet' | 'fall';
const SIT = 1.0, BACK = 1.97, REST = 1.1;   // seated: she wipes a tear, rests, wipes again
export async function openGirl(canvas: HTMLCanvasElement, files: Record<string, string>) {
  const resolve = (p: string) => files[p], at = (d: string) => (p: string) => files[d + p];
  const manifest = validateManifest(await (await fetch(files['idle/manifest.json'])).json());
  const [artwork, action, ...moves] = await Promise.all([buildArtwork(manifest, at('idle/')), loadAction(manifest.motion!, at('idle/'), manifest),
    loadAction('greet/motion.json', resolve, manifest), loadAction('fall/motion.json', resolve, manifest)] as const);
  const scene = IdleScene.create(canvas, artwork, { action, moves });
  scene.breath = scene.hair = 1; scene.actionTime = 0;
  const blink = createBlink(scene, artwork.manifest.rig.blink);
  let now: Show | null = null, rest = 0, last = 0, on = false;
  scene.onFrame = t => { blink.update(t); const dt = t - last; last = t;
    if (now !== 'fall' || !scene.move) return;
    if (scene.move.time >= BACK) { scene.move.time = SIT; rest = REST; }
    else if (rest > 0) { rest -= dt; scene.move.time = SIT; } };
  return { scene, get now() { return now; },
    show(what: Show, view: [number, number, number, number]) { now = what; rest = 0; scene.move = null; scene.actionTime = 0; scene.view = view; canvas.hidden = false; scene.resize(); if (what !== 'idle') scene.play(what); scene.draw(); if (!on) scene.start(); on = true; },
    place(view: [number, number, number, number]) { scene.view = view; if (now) scene.resize(); },
    hide() { now = null; canvas.hidden = true; if (on) scene.stop(); on = false; } };
}
