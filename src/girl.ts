// The girl of the main, greeting and result screens: the real engine and motions on a clear canvas over the game.
// Only the pictures a screen needs are in memory, and none of them during the game.
import { validateManifest, buildArtwork } from '../../engine/artwork';
import { loadAction } from '../../engine/action';
import { createBlink } from '../../engine/blink';
import { IdleScene } from '../../engine/renderer';
export type Show = 'idle' | 'greet' | 'fall';
type Kind = 'greet' | 'fall';
type View = [number, number, number, number];
/** Seated: she wipes a tear, rests, wipes again. Seconds of the fall. */
type Loop = { sit: number; back: number; rest: number };

async function load(id: string, files: Record<string, string>, kind: Kind, loop: Loop) {
  const resolve = (p: string) => files[p], at = (d: string) => (p: string) => files[d + p];
  const manifest = validateManifest(await (await fetch(files['idle/manifest.json'])).json());
  const own = files[kind + '/motion.json'];   // without a greeting of her own she stands there and breathes
  const [artwork, action, ...moves] = await Promise.all([buildArtwork(manifest, at('idle/')), loadAction(manifest.motion!, at('idle/'), manifest),
    ...(own ? [loadAction(kind + '/motion.json', resolve, manifest)] : [])] as const);
  return () => {
    const canvas = document.getElementById(id) as HTMLCanvasElement;
    const scene = IdleScene.create(canvas, artwork, { action, moves });
    // The graphics card has them now.
    for (const { images } of [artwork, action, ...moves]) for (const image of images.values()) image.removeAttribute('src');
    scene.breath = scene.hair = 1; scene.actionTime = 0;
    const blink = createBlink(scene, artwork.manifest.rig.blink);
    let now: Show | null = null, rest = 0, last = 0, on = false;
    scene.onFrame = t => { blink.update(t); const dt = t - last; last = t;
      if (now !== 'fall' || !scene.move) return;
      if (scene.move.time >= loop.back) { scene.move.time = loop.sit; rest = loop.rest; }
      else if (rest > 0) { rest -= dt; scene.move.time = loop.sit; } };
    return { scene, get now() { return now; },
      show(what: Show, view: View) { now = what; rest = 0; scene.move = null; scene.actionTime = 0; scene.view = view; canvas.hidden = false; scene.resize(); if (what !== 'idle' && own) scene.play(what); scene.draw(); if (!on) scene.start(); on = true; },
      place(view: View) { scene.view = view; if (now) scene.resize(); },
      // The screen buffers go first. A canvas closed at full size keeps 70 MB until the browser cleans up, and every new
      // screen adds as much. So it is shown at one pixel for a few frames, until nothing of the large picture is in use.
      end() {
        scene.stop(); const fresh = canvas.cloneNode() as HTMLCanvasElement, gl = canvas.getContext('webgl2'); fresh.width = fresh.height = 1; fresh.hidden = true;
        canvas.removeAttribute('id'); canvas.style.cssText = 'position:absolute;left:0;top:0;width:1px;height:1px;animation:none;pointer-events:none'; canvas.width = canvas.height = 1; canvas.before(fresh);
        let left = 4; const shrink = () => { gl?.clear(0x4000); if (left--) requestAnimationFrame(shrink); else { scene.dispose(); canvas.remove(); } }; shrink();
      } };
  };
}

export function openGirl(id: string, files: Record<string, string>, loop: Loop = { sit: 1.0, back: 1.97, rest: 1.1 }) {
  let real: ReturnType<Awaited<ReturnType<typeof load>>> | null = null, kind: Kind | null = null, turn = 0;
  let job: Promise<boolean> | null = null, want: { what: Show; view: View } | null = null;
  const drop = () => { turn++; real?.end(); real = job = kind = null; };
  /** Loads the pictures of a screen ahead of time. */
  const prepare = (next: Kind): Promise<boolean> => {
    if (job && kind === next) return job;
    drop(); kind = next; const mine = turn;
    const mount = async () => { const make = await load(id, files, next, loop); if (mine !== turn) return false; real = make(); return true; };
    return job = mount().catch(error => { if (mine === turn) drop(); throw error; });
  };
  return { prepare, get scene() { return real?.scene; }, get now() { return real?.now ?? null; }, get kind() { return kind; },
    /** True when she shows at once, else a promise of whether she did. */
    show(what: Show, view: View): true | Promise<boolean> {
      want = { what, view }; const next = what === 'fall' ? 'fall' : 'greet', mine = want;
      if (real && kind === next) { real.show(what, view); return true; }
      return prepare(next).then(ok => { if (!ok || want !== mine) return false; real!.show(what, mine.view); return true; });
    },
    place(view: View) { if (want) want.view = view; real?.place(view); },
    hide() { want = null; drop(); } };
}
