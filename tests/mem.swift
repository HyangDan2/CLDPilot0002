// mem <page.html>: real WebKit, 390x700 at 3x, off screen. Prints the memory of the page process and the GPU process scene by scene.
import Cocoa
import WebKit
func mb(_ p: Int32) -> Int { var i = rusage_info_v4(); let r = withUnsafeMutablePointer(to: &i) { $0.withMemoryRebound(to: rusage_info_t?.self, capacity: 1) { proc_pid_rusage(p, RUSAGE_INFO_V4, $0) } }; return r == 0 ? Int(i.ri_phys_footprint / 1_000_000) : -1 }
let all: [(String, String, Double)] = [
 ("main screen", "1", 3), ("talk", "document.getElementById('begin').click()", 2), ("game, cover", "start();m.next=99", 2),
 ("shooting", "window.hog=setInterval(()=>{m.hp=m.guard=100},50);input.x=.5;input.y=.3;input.hold=true", 4), ("reload", "input.hold=false;input.load=true", 3),
 ("busy play 20 s", "m.next=0;m.time=30;window.sw=setInterval(()=>{const f=foes.find(f=>!f.gone);if(f){const p=at(f);input.x=p[0]/W;input.y=p[1]/H}input.hold=!!f&&m.ammo>0;if(m.ammo<1)input.load=true},120)", 20),
 ("boss 10 s", "m.time=59.9", 10), ("game over", "clearInterval(window.sw);clearInterval(window.hog);input.hold=false;m.guard=0;m.hp=1;m.hp=0;try{finish(false);scene('fall')}catch(e){}", 4), ("second game", "start();m.next=0", 5)]
// JS=<code>: run first, to try a change. WHO=c: through the choice screen and a game with Chunhyang, with her skill
let hers: [(String, String, Double)] = [
 ("main screen", "1", 3), ("talk", "document.getElementById('begin').click()", 2), ("choice", "openPick()", 3), ("sliding", "window.sl=setInterval(()=>slide(1-P.to),700)", 4),
 ("she stands up", "clearInterval(window.sl);slide(1);pick('c')", 2), ("game, cover", "goOut();m.next=99", 2),
 ("shooting", "window.hog=setInterval(()=>{m.hp=m.guard=100},50);input.x=.5;input.y=.3;input.hold=true", 4), ("reload", "input.hold=false;m.ammo=3;input.load=true", 3),
 ("busy play 20 s", "m.next=0;m.time=30;window.sw=setInterval(()=>{const f=foes.find(f=>!f.gone);if(f){const p=at(f);input.x=p[0]/W;input.y=p[1]/H}input.hold=!!f&&m.ammo>0;if(m.ammo<1)input.load=true},120)", 20),
 ("sniping 9 s", "window.sn=setInterval(()=>{const f=foes.find(f=>!f.gone&&!f.K.item);if(f&&!m.scope){const p=at(f);m.sp=100;input.skill=[p[0]/W,p[1]/H]}},300)", 9),
 ("boss 10 s", "clearInterval(window.sn);m.time=59.9", 10), ("game over", "clearInterval(window.sw);clearInterval(window.hog);input.hold=false;m.guard=0;m.hp=1;m.hp=0;try{finish(false);scene('fall')}catch(e){}", 4), ("stage done", "start();m.next=99;finish(true);scene('greet')", 4),
 ("choice again", "home();openPick()", 3), ("with Hyangdan", "slide(0);pick('h');setTimeout(goOut,900)", 5),
 ("6 rounds of all", "window.n=0;window.rr=setInterval(()=>{const k='ch'[n%2];n++;home();openPick();setTimeout(()=>pick(k),700);setTimeout(goOut,1700);setTimeout(()=>{m.guard=0;m.hp=1;m.s='T0';land({dmg:9,X:9,Y:9})},2600)},5500)", 33)]
let pick = ProcessInfo.processInfo.environment["STEPS"].map { $0.split(separator: ",").compactMap { Int($0) } }
let list = ProcessInfo.processInfo.environment["WHO"] == "c" ? hers : all
let steps = pick != nil ? pick!.map { list[$0] } : CommandLine.arguments.count > 2 ? [all[2], all[3], (all[5].0, all[5].1, 7.0)] : list
class A: NSObject, NSApplicationDelegate, WKNavigationDelegate { var w: NSWindow!, v: WKWebView!, peak = 0
 func applicationDidFinishLaunching(_ n: Notification) {
  let c = WKWebViewConfiguration(); let s = WKUserScript(source: "window.errs=[];window.fr=[];(function f(t){fr.push(t);requestAnimationFrame(f)})(performance.now());addEventListener('error',e=>errs.push(e.message))", injectionTime: .atDocumentStart, forMainFrameOnly: true); c.userContentController.addUserScript(s)
  v = WKWebView(frame: NSRect(x: 0, y: 0, width: 390, height: 700), configuration: c); v.navigationDelegate = self
  w = NSWindow(contentRect: NSRect(x: -3000, y: 100, width: 390, height: 700), styleMask: [.borderless], backing: .buffered, defer: false); w.contentView = v; w.orderBack(nil)
  typealias F = @convention(c) (AnyObject, Selector, CGFloat) -> Void; typealias B = @convention(c) (AnyObject, Selector, Bool) -> Void
  let a = NSSelectorFromString("_setOverrideDeviceScaleFactor:"); if v.responds(to: a) { unsafeBitCast(v.method(for: a), to: F.self)(v, a, 3) } else { print("no scale override") }
  let b = NSSelectorFromString("_setWindowOcclusionDetectionEnabled:"); if v.responds(to: b) { unsafeBitCast(v.method(for: b), to: B.self)(v, b, false) }
  let u = URL(fileURLWithPath: CommandLine.arguments[1]); if CommandLine.arguments[1].hasPrefix("http") { v.load(URLRequest(url: URL(string: CommandLine.arguments[1])!)) } else { v.loadFileURL(u, allowingReadAccessTo: u.deletingLastPathComponent()) } }
 func webView(_ v: WKWebView, didFinish n: WKNavigation!) { run(0) }
 func webViewWebContentProcessDidTerminate(_ v: WKWebView) { print("PAGE PROCESS DIED"); exit(1) }
 func run(_ k: Int) { if k == steps.count { v.evaluateJavaScript("JSON.stringify([devicePixelRatio,errs])") { r, _ in print("dpr, errors", r ?? "?", "peak", self.peak); exit(0) }; return }
  let (n, j, t) = steps[k], js = k == 0 ? ProcessInfo.processInfo.environment["JS"] ?? j : j; v.evaluateJavaScript(js + ";0") { _, e in if let e = e { print("js", e.localizedDescription) } }
  var top = 0; let tm = Timer.scheduledTimer(withTimeInterval: 0.1, repeats: true) { _ in top = max(top, self.now().0 + self.now().1) }
  DispatchQueue.main.asyncAfter(deadline: .now() + t) { tm.invalidate(); let x = self.now(); let v = self.v!; if CommandLine.arguments.count > 3 && k == 1 { let p = Process(); p.executableURL = URL(fileURLWithPath: "/usr/bin/footprint"); p.arguments = ["\((v.value(forKey: "_webProcessIdentifier") as? Int32) ?? 0)"]; try? p.run(); p.waitUntilExit(); let z = Process(); z.executableURL = URL(fileURLWithPath: "/usr/bin/vmmap"); z.arguments = ["-summary", p.arguments![0]]; try? z.run(); z.waitUntilExit() }; self.peak = max(self.peak, top); print(n.padding(toLength: 16, withPad: " ", startingAt: 0), "page", x.0, "gpu", x.1, "top sum", top); fflush(stdout); v.evaluateJavaScript("(()=>{const d=fr.slice(1).map((t,i)=>t-fr[i]).sort((a,b)=>a-b);fr=[];return '   fps '+Math.round(1000*d.length/d.reduce((a,b)=>a+b,0))+', slowest 5% '+d[Math.floor(d.length*.95)].toFixed(0)+' ms'})()") { r, _ in print(r ?? ""); fflush(stdout); self.run(k + 1) } } }
 func now() -> (Int, Int) { let a = (v.value(forKey: "_webProcessIdentifier") as? Int32) ?? 0, g = (v.value(forKey: "_gpuProcessIdentifier") as? Int32) ?? 0; return (mb(a), g > 0 ? mb(g) : 0) } }
let app = NSApplication.shared; app.setActivationPolicy(.accessory); let d = A(); app.delegate = d; app.run()
