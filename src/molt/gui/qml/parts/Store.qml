pragma Singleton
import QtQuick

// What the window knows and what it asks the engine to do.
QtObject {
    id: s
    property var backend: null
    property bool keys: false                   // the keyboard is in use, so focus rings show
    property Item under: null                   // what lies under the floating panes of glass
    property real below: 0                      // height of the bar that floats over the lower end of a page
    property string page: "home"
    property string sheet: ""                   // intro, about, keyboard, connection, managed
    property string lastSheet: ""
    property int introStep: 0                   // the page of the introduction
    // However the introduction is closed, it counts as seen and does not open by itself again.
    onSheetChanged: { if (lastSheet === "intro" && sheet !== "intro") backend.save("onboarded", "1"); lastSheet = sheet }
    function intro(step) { introStep = step; adbError = ""; sheet = "intro" }
    property string toast: ""
    property var pending: ({})
    property int next: 1

    // the start. "opening" is the splash screen, and "booted" says that the engine answered. The splash screen stays longer than the engine needs,
    // so whatever depends on the engine has to ask for "booted".
    property bool opening: true
    property bool booted: false
    property bool splashOver: false
    property var boot: ({ files: { state: "wait", text: "" }, adb: { state: "wait", text: "" }, device: { state: "wait", text: "" } })
    property string fatal: ""
    property string version: ""
    property string home: ""
    property bool windows: true

    // the device
    property string adb: ""
    property string adbFrom: ""              // where it comes from, in words
    property string adbError: ""             // why the last installation failed
    property var conn: ({ state: "none", serials: 0 })
    property var device: null                   // the connected one
    property var known: []
    property string viewed: ""                  // id of the device that the first page shows
    property var pictures: ({ devices: [] })
    property bool reading: false
    property string phase: ""
    property string before: ""                  // the phase before the device disappeared
    property int phaseCount: 0
    readonly property bool live: conn.state === "usb" || conn.state === "wifi"
    readonly property bool ready: live && !!device && device.ready
    readonly property var shown: device && (viewed === "" || viewed === device.id) ? device : (known.find(k => k.id === viewed) || known[0] || null)
    readonly property bool isLive: live && !!device && !!shown && shown.id === device.id
    readonly property string kind: shown && shown.form === "tablet" ? "tablet" : "phone"
    readonly property string named: shown ? shown.name : "Device"

    // apps
    property var apps: []
    property var locked: []
    property var byPkg: ({})
    property var titles: ({})
    property string prompt: ""
    property string limits: ""
    property var sel: ({})                      // package -> action
    property int rev: 0                         // goes up with every change of the choice
    property int level: 1                       // 0 to 3, or -1 for an own choice
    property string query: ""
    property bool wave: false                   // several rows change together
    property var order: ({})                    // package -> place in the wave
    readonly property var levelNames: ["none", "minimal", "recommended", "thorough"]
    signal moved(string pkg)                    // an app changed: its icon hops
    signal listed()
    signal rowWanted(string pkg)                // the list scrolls to this app
    function showRow(pkg) { rowWanted(pkg); moved(pkg) }

    // the run
    property var review: null
    property string run: ""                     // "", going, done
    property int total: 0
    property int at: 0
    property var statusOf: ({})
    property var result: null
    property bool interrupted: false

    property var drift: null
    property var history: []
    property bool historyRead: false
    property var tweaks: []
    property var tweakSets: []
    property var official: []
    property var guide: ({ steps: [], brands: [], works: [], after: [] })
    property string brand: "oplus"
    property var marked: ({})
    property string limitsState: ""
    property var managed: null
    property var boards: null
    property var manual: ({ chapters: [], pages: {} })
    property string helpAt: ""                  // the chapter that the page Help opens next
    property int helpPart: 0                    // 0 the manual, 1 the tools
    property var busy: ({})

    // the log
    property bool logOpen: false
    property string logSource: "adb"
    signal logged(string source, string text)

    // ---------------------------------------------------------------- talking to the engine
    function call(name, data, done, wrong) {
        var id = next++
        pending[id] = { done: done, wrong: wrong, name: name }
        setBusy(name, true)
        backend.call(name, id, JSON.stringify(data || {}))
    }
    function setBusy(name, on) { var b = Object.assign({}, busy); b[name] = on; busy = b }
    function replied(id, ok, data) {
        var p = pending[id]
        if (!p) return
        delete pending[id]
        setBusy(p.name, false)
        if (ok) { if (p.done) p.done(data) }
        else if (p.wrong) p.wrong(data)
        else say(data, true)
    }
    function event(kind, d) {
        if (kind === "log") logged(d.source, d.line)
        else if (kind === "boot") { var b = Object.assign({}, boot); b[d.name] = d; boot = b }
        else if (kind === "connection") connected(d)
        else if (kind === "test") tested(d)
        else if (kind === "download") setGetting(d.id, Math.round(100 * d.now / d.whole) + "%")
        else if (kind === "phase") { if (d.name === "reconnect" && phase !== "replug") before = phase; if (d.name === "back") { phase = before; return } phase = d.name; phaseCount = d.count || 0; if (run === "going" && (d.name === "restart" || d.name === "check")) at = total }
        else if (run !== "going") return
        else if (kind === "plan") { total = d.total; at = 0; statusOf = ({}) }
        else if (kind === "item") { at = d.index; var m = Object.assign({}, statusOf); m[d.package] = d.status || "done"; statusOf = m }
    }
    property Timer toastTimer: Timer { interval: 4200; onTriggered: s.toast = "" }
    property bool toastBad: false
    property var held: null                     // a message from the time of the splash screen. It appears afterwards
    function say(text, bad) { if (opening && fatal === "") { held = [text, bad]; return } toast = String(text).split("\n")[0]; toastBad = !!bad; toastTimer.interval = Math.max(3200, toast.length * 70); toastTimer.restart() }
    function copy(text, done) { backend.copy(text); say(done) }

    // ---------------------------------------------------------------- start and connection
    function start() {
        splash.start()
        call("boot", {}, d => {
            version = d.version; adb = d.adb; adbFrom = d.adb_from || ""; known = d.known; pictures = d.pictures; home = d.home; windows = d.windows; conn = d.connection
            if (d.device) setDevice(d.device)
            else { viewed = known.length ? known[0].id : ""; loadGuide() }
            call("help", {}, m => { manual = m })
            booted = true
            linger.restart()
        }, e => { fatal = e })
    }
    // The splash screen stays for at least 3 seconds after the first picture of the window, and the last check for 0.65 seconds.
    // The time starts in start() already, so a system that never reports a picture does not keep the window closed.
    property Timer splash: Timer { interval: 3000; onTriggered: { s.splashOver = true; s.closeOpening() } }
    property Timer linger: Timer { interval: Motion.on ? 650 : 1; onTriggered: s.closeOpening() }
    function firstPicture() { if (!splashOver) splash.restart() }
    function closeOpening() {
        if (!opening || !booted || !splashOver || linger.running) return
        opening = false
        if (!backend.onboarded && !known.some(k => k.ready)) intro(0)
        if (held) { say(held[0], held[1]); held = null }
    }
    function connected(d) {
        var was = live, before = conn.state
        conn = d
        if (!booted) return
        if (testing) return                     // the test restarts the device itself
        // A cable that joins a Wi-Fi connection counts as a new connection. Before 2.0.1 nothing happened then, so the window showed no message,
        // did not synchronize, and kept the old device when the cable belonged to another one (OnePlus Pad Pro, 2027-01-01).
        if (live && (!was || before !== d.state) && run !== "going") { syncTell = true; readDevice(); say(d.state === "wifi" ? "Connected by Wi-Fi" : "Connected by cable") }
        else if (!live && was && run !== "going") say("The " + kind + " is not connected any more", true)
        if (!live && needy.indexOf(page) >= 0 && run === "" ) page = "device"
        if (before !== d.state) limitsState = ""
    }
    function readDevice(then) {
        reading = true
        call("device", {}, d => { reading = false; setDevice(d); if (then) then() }, e => { reading = false; say(e, true) })
    }
    function setDevice(d) {
        if (!device || device.id !== d.id) { apps = []; locked = []; byPkg = ({}); sel = ({}); drift = null; history = []; historyRead = false; tweaks = []; official = []; boards = null; run = ""; review = null; listed() }
        device = d; viewed = d.id
        limitsState = d.limits || ""
        var k = known.filter(x => x.id !== d.id)
        k.unshift({ id: d.id, name: d.name, model: d.model, form: d.form, color: d.color, ready: d.ready })
        known = k
        brand = ["oplus", "vivo", "xiaomi", "samsung"].indexOf(d.brand) >= 0 ? d.brand : "any"
        loadGuide()
        if (d.ready) { syncTries = 0; syncSoon.interval = 1800; syncSoon.restart() }
    }
    function loadGuide() { call("setup", { brand: brand, sdk: device ? device.sdk : 0, locale: device ? device.locale : "" }, d => { guide = d }) }

    function picturesOf(d) {
        if (!d) return null
        var hit = pictures.devices.find(p => (p.models || []).indexOf(d.model) >= 0) || pictures.devices.find(p => p.name === d.name)
        if (hit && hit.colors && hit.colors.some(c => c.file)) return hit
        return null
    }
    function colorsOf(d) { var p = picturesOf(d); return p ? p.colors.filter(c => c.file) : [] }
    function pictureOf(d) { var c = colorsOf(d); if (!c.length) return ""; return "../../../data/" + c[Math.min(d.color || 0, c.length - 1)].file }
    function lightOf(d) { var c = colorsOf(d); return c.length ? c[Math.min(d.color || 0, c.length - 1)].light || "#6D8BD0" : "#6D8BD0" }
    function setColor(i) {
        var id = shown.id
        call("color", { id: id, color: i })
        known = known.map(k => k.id === id ? Object.assign({}, k, { color: i }) : k)
        if (device && device.id === id) device = Object.assign({}, device, { color: i })
    }
    function go(p) {
        if (testing) { say("The test is still running"); sheet = "test"; return }
        if (needy.indexOf(p) >= 0) {
            if (!live) { say("Connect the device first"); p = conn.state === "noadb" ? "setup" : "device" }
            else if (!ready) { say(device ? "Set up the " + device.name + " first" : "The device is still being read"); p = "setup" }
        }
        if (run === "going" && p !== "review") { say("Molt is still working on the " + kind); return }
        if (run === "done" && p !== "review") { run = ""; review = null }
        sheet = ""
        if (p === "help") { helpPart = 0; if (page !== "help") { var from = manual.pages[page] || ""; page = p; helpAt = from } return }
        page = p
        if (p === "repair") checkRepair()
        if (p === "undo") loadHistory()
        if (p === "tweaks") loadTweaks()
        if (p === "get") loadOfficial()
        if (p === "apps" && !apps.length && !busy.check) readApps()
    }

    // ---------------------------------------------------------------- apps
    function useState(file) {
        var go = () => call("import", { path: file }, d => { sel = d.choices; level = -1; rev++; sheet = ""; page = "apps"; say(Object.keys(d.choices).length + " changes selected. " + d.skipped.length + " apps are not on this device or protected.") })
        if (apps.length) go(); else call("check", {}, d => { setApps(d); go() })
    }
    function readApps() {
        page = "apps"
        call("check", {}, d => setApps(d))
    }
    function setApps(d) {
        apps = d.apps; locked = d.locked; titles = d.titles; prompt = d.prompt; limits = d.limits || ""
        var m = {}
        apps.forEach(a => m[a.package] = a)
        byPkg = m
        level = 1
        sel = picks(1)
        rev++
        listed()
    }
    function fits(a) { return a.options.length > 0 && !a.needs }
    function picks(n) { var o = {}; apps.forEach(a => { if (a.level > 0 && a.level <= n && fits(a) && a.state === "on") o[a.package] = a.action }); return o }
    function setLevel(n) {
        var before = sel, after = picks(n), k = 0, ord = {}
        apps.forEach(a => { if ((before[a.package] || "") !== (after[a.package] || "")) ord[a.package] = k++ })
        order = ord; wave = true; level = n; sel = after; rev++
        for (var p in ord) if (ord[p] < 30) moved(p)
        waveEnd.restart()
    }
    property Timer waveEnd: Timer { interval: 1100; onTriggered: { s.wave = false; s.order = ({}) } }
    function waitOf(pkg) { return wave && Motion.on ? Math.min(order[pkg] || 0, 14) * Motion.wave : 0 }
    function choose(pkg, action) {
        var o = Object.assign({}, sel)
        if (action) o[pkg] = action; else delete o[pkg]
        sel = o; level = -1; rev++
        moved(pkg)
    }
    function count(words) { var n = 0; for (var p in sel) if (words.indexOf(sel[p]) >= 0) n++; return n }
    readonly property int chosen: { rev; return Object.keys(sel).length }
    readonly property var verbs: ({ uninstall: "Uninstall", disable: "Turn off", suspend: "Suspend", mute: "Silence", restrict_overlay: "No pop-ups", bg_restrict: "Limit" })
    readonly property var wills: ({ uninstall: "Will be uninstalled", disable: "Will turn off", suspend: "Will be suspended", mute: "Will be silenced", restrict_overlay: "No pop-ups", bg_restrict: "Will be limited" })
    readonly property var tones: ({ uninstall: "orange", disable: "blue", suspend: "blue", mute: "green", restrict_overlay: "green", bg_restrict: "blue" })
    function how(action) {
        return { uninstall: "Molt removes the app and its data for you. The install file stays on the system partition, so Undo can bring most system apps back. If the " + kind + " refuses, Molt turns the app off.",
                 disable: "Molt turns the app off. If the " + kind + " refuses, Molt suspends the app or limits it.",
                 suspend: "The icon turns grey. The app does not open and does not send notifications.",
                 mute: "Molt blocks its notifications. The app stays and opens normally.",
                 restrict_overlay: "The app may not draw over other apps.",
                 bg_restrict: "Molt stops its background work. The app stays and opens normally." }[action] || ""
    }
    function addAnswer(text, done) { call("answer", { text: text }, d => { setApps(d.apps); say("Answer added"); if (done) done() }) }

    // ---------------------------------------------------------------- the run
    function makeReview() { review = null; run = ""; page = "review"; call("review", { choices: sel, settings: [] }, d => { review = d }, e => { page = "apps"; say(e, true) }) }
    function apply() {
        run = "going"; at = 0; total = review.total; phase = "changes"; interrupted = false
        call("apply", { run: review.run }, finished, e => { interrupted = true; run = "stopped"; say(e, true) })
    }
    function finish() { run = "going"; phase = "restart"; interrupted = false; call("finish", { run: review.run }, finished, e => { interrupted = true; run = "stopped"; say(e, true) }) }
    function finished(d) { result = d; run = "done"; sel = ({}); apps = []; rev++; listed(); history = []; historyRead = false; drift = null; look(); readDevice(); backend.attention() }
    function look() { call("look", {}, d => { conn = d }) }

    // ---------------------------------------------------------------- repair, undo, tweaks
    function checkRepair() { drift = null; call("repair_check", {}, d => { drift = d }, e => { drift = { never: true, items: [], "new": [], change: "none", error: e } }) }
    function repair() { run = "going"; total = drift.items.length; at = 0; review = { run: "", items: [], total: total }; page = "review"; phase = "changes"; call("repair", {}, finished, e => { run = "stopped"; say(e, true) }) }
    function loadHistory() { call("history", {}, d => { history = d; historyRead = true }) }
    property var undoing: ({})
    function undo(list) {
        var u = Object.assign({}, undoing); list.forEach(p => u[p] = true); undoing = u
        call("undo", { packages: list }, d => {
            var v = Object.assign({}, undoing); list.forEach(p => delete v[p]); undoing = v
            history = d.history; historyRead = true; apps = []; listed()
            if (d.failed.length) say(d.failed[0].why, true)
            else say(d.done.length === 1 ? "Undone" : d.done.length + " changes undone")
        }, e => { undoing = ({}); say(e, true) })
    }
    function loadTweaks() { if (!tweaks.length) { call("tweak_sets", {}, d => { tweakSets = d }); call("tweaks", {}, d => { tweaks = d }) } }
    function loadOfficial() { if (!official.length) call("official", {}, d => { official = d }) }
    function setTweak(id, value) {
        call("tweak", { id: id, value: value }, d => {
            tweaks = tweaks.map(t => t.id === id ? Object.assign({}, t, { now: d.now, mine: d.status === "done" || t.mine }) : t)
            if (d.status !== "done" && d.status !== "already") say(d.notes[0] || "The device kept the old value", true)
        })
    }
    function useSet(s) {
        call("tweak_set", { id: s.id }, d => {
            tweaks = d.tweaks
            if (d.failed.length) say("The " + kind + " refused " + d.failed.join(" and "), true)
            else say(s.name + ": " + (d.done.length === 1 ? "1 tweak is set" : d.done.length + " tweaks are set"))
        })
    }
    function undoTweak(id) { call("tweak_undo", { id: id }, d => { tweaks = d.tweaks; if (d.status === "done") say("Undone"); else say((d.notes || [])[0] || "Not undone", true) }) }
    property var getting: ({})
    function setGetting(id, text) { var g = Object.assign({}, getting); g[id] = text; getting = g }
    function getOfficial(id) {
        setGetting(id, "Loading")
        call("official_get", { id: id }, d => {
            if (d.check.confirm) { setGetting(id, ""); trust = d; sheet = "trust"; return }
            putOfficial(d, "")
        }, e => { setGetting(id, ""); say(e, true) })
    }
    property var trust: null
    function putOfficial(d, accept) {
        var id = d.release.id
        setGetting(id, "Installing")
        call("official_install", { id: id, apk: d.apk, accept: accept }, x => { setGetting(id, ""); official = official.map(o => o.id === id ? Object.assign({}, o, { installed: d.release.version }) : o); say("Installed") }, e => { setGetting(id, ""); say(e, true) })
    }

    function startOfficial(id) { call("official_start", { id: id }, () => say("Shizuku is running"), e => say(e, true)) }

    // ---------------------------------------------------------------- the device test, import and synchronization
    readonly property var needy: ["apps", "tweaks", "get", "repair", "undo", "review"]
    property bool testing: false
    property var testSteps: []
    property var testLines: []
    property var testResult: null
    property string testError: ""
    function tested(d) {
        if (d.name) {
            var l = testSteps.slice(), i = l.findIndex(x => x.name === d.name)
            if (i < 0) l.push(d); else l[i] = d
            testSteps = l
        } else if (d.text) testLines = testLines.concat([d.text]).slice(-60)
    }
    function startTest(restart) {
        testSteps = []; testLines = []; testResult = null; testError = ""; testing = true; phase = ""
        call("test", { changes: true, restart: restart }, d => { testing = false; testResult = d; apps = []; listed(); look(); readDevice(); backend.attention() }, e => { testing = false; testError = e; look() })
    }
    function saveTest(path) { call("test_save", { path: path, id: testResult.id, device_id: testResult.device_id }, () => { say("Saved"); sheet = "" }) }
    function importData(path) {
        call("import_data", { path: path }, d => {
            if (d["new"] === 0) say("Molt has this data already")
            else say("Imported: " + (d.names.join(", ") || "no device") + (d.entries ? ", and " + d.entries + (d.entries === 1 ? " new description" : " new descriptions") : ""))
            if (d.entries && apps.length) call("apps", {}, x => setApps(x))
        })
    }
    property bool syncTell: true                // after a new connection the user gets the result also when nothing was new
    property int syncTries: 0
    property var synced: null                   // when both sides had the same data, and the device
    // The result page of a run ("done") does not stop the synchronization. Before, the result of a run reached the app only at the next connection.
    property Timer syncSoon: Timer { interval: 1800; onTriggered: if (s.ready && s.run !== "going" && !s.testing) s.call("sync", {}, d => {
        if (d.state === "silent") { s.syncLater(); return }
        if (d.state === "done") s.say("Synchronized with Molt on the " + s.kind)
        else if (d.state === "same" && s.syncTell) s.say("Molt on the " + s.kind + " has the same data")
        s.syncTell = false
        if (d.state === "done" || d.state === "same") s.readSynced()
        if (d.got && d.got.entries && s.apps.length) s.call("apps", {}, x => s.setApps(x))
    }, e => s.syncLater()) }
    // The app gives no answer while the device is locked after a restart, while it starts, and while it works. So Molt asks again three times.
    function syncLater() { if (syncTries < 3) { syncSoon.interval = [15000, 60000, 180000][syncTries++]; syncSoon.restart() } }
    function readSynced() { call("synced", {}, d => { synced = d }, e => {}) }
    property var lifting: null                  // the locked app that the sheet asks about
    function lift(pkg) { call("lift", { package: pkg }, d => { var keep = sel; setApps(d); sel = keep; level = -1; rev++; sheet = ""; say("Allowed. It is under Unknown apps now"); rowWanted(pkg) }) }

    // ---------------------------------------------------------------- setup
    function mark(id) { var m = Object.assign({}, marked); m[id] = true; marked = m }
    function stepState(id) {
        var seen = conn.state !== "none" && conn.state !== "noadb"
        if (id === "adb") return adb !== "" && conn.state !== "noadb" ? "done" : "open"
        if (id === "unlock" || id === "debug" || id === "cable") return seen || marked[id] ? "done" : "open"
        if (id === "allow") return live ? "done" : "open"
        if (id === "limits") return limitsState === "accepted" ? "done" : limitsState === "refused" ? "bad" : (marked[id] || live) ? "done" : "open"
        if (id === "read") return ready ? "done" : "open"
        if (id === "wifi") return conn.state === "wifi" ? "done" : "option"
        return "open"
    }
    readonly property string current: { conn; marked; adb; device; limitsState; for (var i = 0; i < guide.steps.length; i++) { var x = stepState(guide.steps[i].id); if (x === "open" || x === "bad") return guide.steps[i].id } return "" }
    readonly property int stepsDone: { conn; marked; adb; device; limitsState; return guide.steps.filter(x => !x.optional && stepState(x.id) === "done").length }
    readonly property int stepsAll: guide.steps.filter(x => !x.optional).length
    function installAdb() { adbError = ""; call("adb_install", {}, d => { adb = d.version; adbFrom = d.adb_from; say("ADB " + d.version + " is ready"); look() }, e => { adbError = e; say(e, true) }) }
    function doctor() { call("doctor", {}, checked) }
    function checked(d) {
        if (d.managed) { managed = d.managed; sheet = "managed"; return }
        sheet = sheet === "managed" ? "" : sheet
        setDevice(d.device); limitsState = d.device.limits || ""
        if (limitsState === "refused") say("The device is ready, but it refuses limits", true)
        else say(d.device.name + " is ready")
    }
    function loadBoards() { boards = null; call("keyboards", {}, d => { boards = d }) }
}
