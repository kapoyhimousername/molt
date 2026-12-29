const B = '/_blob/';
const ACT = {
  off: { verb: 'Turn off', will: 'Will turn off', is: 'Off', c: 'c-blue' },
  limit: { verb: 'Limit', will: 'Will be limited', is: 'Limited', c: 'c-blue' },
  quiet: { verb: 'Silence', will: 'Will be silenced', is: 'Silent', c: 'c-green' },
  gone: { verb: 'Uninstall', will: 'Will be uninstalled', is: 'Not installed', c: 'c-orange' },
};
// colors: name, swatch, picture, light behind the device
const DEV = [
  { id: 'pad', tab: 1, name: 'OnePlus Pad Pro', model: 'OPD2404', rom: 'ColorOS 17', android: 17, set: 'oplus', pad: '10px 0', used: 214, size: 512, bat: '81%, 29 °C', last: '28 December, 3 changes', step: 9, colors: [['Khaki green', '#8FAE8B', '6843515284a2dead33e58a2f7109d2cc', '#79A878'], ['Space grey', '#8D9296', '52f8bc5a4b0b36047c3f42d081575c10', '#5F87A8']] },
  { id: 'x300', name: 'vivo X300 Ultra', model: 'V2547A', rom: 'OriginOS 7', android: 17, set: 'vivo', pad: '0', used: 388, size: 1024, bat: '64%, 31 °C', last: '28 December, 3 changes', step: 9, colors: [['White', '#F1F1EF', 'f356cdac2f3a2440d3d9807c0a3c5b2b', '#8E9CB4'], ['Black', '#2E3032', '5d3b5ae83da356b2efffd0b9526a598e', '#6A7385'], ['Green', '#CDD8B7', '13a8ca98f24e51bf32a9f7faa7db43d3', '#9BAF72']] },
  { id: 'mi14', name: 'Xiaomi 14', model: '23127PN0CC', rom: 'HyperOS', android: 16, set: 'xiaomi', pad: '0', used: 131, size: 256, bat: '92%, 27 °C', last: 'Never', step: 9, colors: [['Black', '#24262B', '113d828516913a0e049edddc51e21b41', '#7C82A6']] },
  { id: 'k70', name: 'Redmi K70 Pro', model: '23117RK66C', rom: 'HyperOS', android: 16, set: 'xiaomi', pad: '0', used: 176, size: 512, bat: '47%, 30 °C', last: 'Never', step: 2, colors: [['Black', '#1D1F21', 'cff6674b8400e438b263d31010c7953c', '#5E93B8']] },
  { id: 'x100', name: 'vivo X100s Pro', model: 'Read from the device', rom: 'OriginOS', android: 16, set: 'vivo', pad: '0', used: 240, size: 512, bat: '73%, 28 °C', last: 'Never', step: 9, colors: [['Titanium', '#B5AFA6', '5f067754cc4be8e19754318a973743a2', '#B08E6E'], ['Black', '#2B2E36', '18009c2a7a7d37922b5960bfc3447270', '#6A7385'], ['White', '#F1F1EF', 'fad58e1f36e1fc1117c26752ab6662d1', '#8E9CB4']] },
  { id: 'mi13', name: 'Xiaomi 13', model: 'Read from the device', rom: 'HyperOS', android: 16, set: 'xiaomi', pad: '0', used: 98, size: 256, bat: '58%, 27 °C', last: 'Never', step: 9, colors: [['Green', '#B9CDB9', '2e8201150dd84de338f03902de371619', '#79A88C']] },
  { id: 'anyp', name: 'Other phone', model: 'Read from the device', rom: 'Android 16', android: 16, set: 'any', pad: '0', used: 60, size: 128, bat: '70%, 28 °C', last: 'Never', step: 9, colors: [['Drawing', '#6B727A', 'a1bc2aad66cc67fdb5470b5257d418c6', '#6D8BD0']] },
  { id: 'anyt', tab: 1, name: 'Other tablet', model: 'Read from the device', rom: 'Android 15', android: 15, set: 'any', pad: '10px 0', used: 44, size: 128, bat: '88%, 26 °C', last: 'Never', step: 0, colors: [['Drawing', '#6B727A', '494e4986312ddfbf5bcd535fd5376dc1', '#6D8BD0']] },
];
const G = { ads: 'Ads and news', store: 'App stores', rec: 'Leftovers', dl: 'Preinstalled by partners', opt: 'You may be using these' };
const P = {
  pic: 'M4 6.5A2.5 2.5 0 0 1 6.5 4h11A2.5 2.5 0 0 1 20 6.5v11a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 17.5zM4.5 17l4.8-5 3.6 3.7 2.4-2.4 4.2 4M15 8.7h.01',
  ad: 'M4 10v4h3l8 4.5v-13L7 10zM18.5 9.5a4 4 0 0 1 0 5M8 14.5V19',
  bag: 'M5.5 8.5h13l.8 11.5H4.7zM8.5 8.500V7a3.5 3.5 0 0 1 7 0v1.5',
  game: 'M7 7.500h10a4.500 4.500 0 0 1 4.300 5.800l-.8 2.500a2.400 2.400 0 0 1-4.200.700L15 14.500H9l-1.300 2a2.400 2.400 0 0 1-4.200-.700l-.8-2.500A4.500 4.500 0 0 1 7 7.500zM7.500 10v2.500M6.250 11.250h2.500M16.500 11.200h.01',
  web: 'M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17zM3.5 12h17M12 3.5c2.5 2.400 3.700 5.200 3.700 8.500s-1.200 6.100-3.700 8.500c-2.500-2.400-3.700-5.200-3.700-8.500s1.200-6.100 3.700-8.500',
  shop: 'M4.5 10v9.5h15V10M3 9l1.8-4.5h14.4L21 9a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0zM10 19.5V15h4v4.5',
  bug: 'M8 9.5a4 4 0 0 1 8 0v5a4 4 0 0 1-8 0zM8 12H4M20 12h-4M8.5 16 5 18.5M15.5 16l3.5 2.5M8.7 8 5.5 5.5M15.3 8l3.2-2.5',
  bars: 'M5 19v-6M10 19V9M15 19v-8M20 19V5',
  note: 'M9 17.5V6l10-2v11.5M9 17.5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0zM19 15.5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z',
  cart: 'M3 4.5h2.5l2 10.5h10l2-7.5H6.3M9 19.5h.01M16 19.5h.01',
  mic: 'M9 6.5a3 3 0 0 1 6 0V12a3 3 0 0 1-6 0zM5.500 11.5a6.5 6.5 0 0 0 13 0M12 18v3',
  file: 'M6 3.5h8l4.5 4.5v12.5H6zM13.5 4v4.5H18M9 13h6M9 16.5h4',
  poll: 'M4.5 5h15v11h-8l-4 3.5V16h-3zM8.5 9h7M8.5 12h4',
  cell: 'M5 20v-4M9.7 20v-7M14.3 20V9.5M19 20V5',
  heart: 'M12 20S4 15.4 4 9.7A4.200 4.200 0 0 1 12 7.800a4.200 4.200 0 0 1 8 1.900C20 15.400 12 20 12 20z',
  swap: 'M4 8.5h14M14.5 5 18 8.5 14.5 12M20 15.5H6M9.5 12 6 15.5 9.5 19',
  bolt: 'M13 3 5.5 13.5H11L10 21l8-11h-5.5z',
  page: 'M4 5h16v14H4zM9.5 5v14M12.5 9H17M12.5 12.5H17',
  ask: 'M9 9.2a3.100 3.100 0 1 1 4.300 2.900c-.9.4-1.300 1-1.300 2v.4M12 18h.01',
  box: 'M4 8l8-4 8 4v8l-8 4-8-4zM4 8l8 4 8-4M12 12v8',
  load: 'M12 4v10M8 10.5l4 4 4-4M5 19.5h14',
};
const C2 = { teal: ['#5CC7A7', '#1F8F8A'], amber: ['#FFB45E', '#EE7A24'], blue: ['#5EA2FF', '#2B62E3'], violet: ['#8E7BFF', '#5A3FE0'], white: ['#FFFFFF', '#E3EBF8', '#2B6CE8'], green: ['#3DBB6C', '#12874A'], slate: ['#98A2AE', '#626C78'], ink: ['#2F313A', '#0E0F14'], orange: ['#FF9145', '#F45512'], sky: ['#62D3F2', '#2C8FE0'], indigo: ['#74B4FF', '#3E67E8'], gold: ['#F4C04E', '#DD9317'], red: ['#F2554E', '#CB221F'], mint: ['#44C6A4', '#168C78'], coral: ['#FFA867', '#EC5F4B'], navy: ['#6C8FF0', '#3A57C4'], grey: ['#7C8694', '#525C69'] };
const paint = (c) => ({ g1: `linear-gradient(160deg,${C2[c][0]},${C2[c][1]})`, fg: C2[c][2] || '#fff' });
const A = (g, name, does, lose, act, lv, ev, pkg, glyph, c, cur) => ({ g, name, does, lose, act, lv, ev, pkg, glyph: P[glyph], ...paint(c), cur: cur || '' });
const partner = (n, pkg, gl, c, cur) => A('dl', n, 'Came with the device.', 'The app and everything saved in it.', 'gone', 0, GL, pkg, gl, c, cur);
const CN = 'Tested on a Chinese ROM', GL = 'Tested on other ROMs', RT = 'The public UAD-ng list';
const WALL = 'Your own wallpaper stays.', STORE = 'Its notifications. Updates still work.';
const APPS = {
  oplus: [
    A('ads', 'Lock Screen Magazine', 'News and ads on the lock screen.', 'The magazine. ' + WALL, 'off', 1, CN, 'com.heytap.pictorial', 'pic', 'teal', 'back'),
    A('ads', 'OPPO ad service', 'Shows ads and installs promoted apps.', 'Nothing you would notice.', 'off', 1, CN, 'com.opos.ads', 'ad', 'amber'),
    A('store', 'App Market', 'Second app store. Sends offers.', STORE, 'quiet', 1, CN, 'com.heytap.market', 'bag', 'blue'),
    A('store', 'Game Center', 'Game store. Sends offers.', 'Its notifications.', 'quiet', 1, CN, 'com.nearme.gamecenter', 'game', 'violet', 'old'),
    A('rec', 'OPPO Browser', 'Browser with a news feed.', 'This browser. Your default one stays.', 'off', 2, GL, 'com.heytap.browser', 'web', 'white'),
    A('rec', 'OPPO Store', 'The maker\u2019s own shop.', 'The shop app.', 'off', 2, GL, 'com.heytap.store', 'shop', 'green', 'you'),
    A('rec', 'Crash reports', 'Sends error reports to OPPO.', 'Nothing.', 'off', 2, CN, 'com.oplus.crashbox', 'bug', 'slate', 'molt'),
    A('rec', 'Usage statistics', 'Sends usage data to OPPO.', 'Nothing.', 'off', 2, CN, 'com.oplus.statistics.rom', 'bars', 'slate', 'back'),
    partner('Douyin', 'com.ss.android.ugc.aweme', 'note', 'ink'), partner('Taobao', 'com.taobao.taobao', 'cart', 'orange', 'na'),
    A('opt', 'Breeno', 'Voice assistant.', 'Voice commands and the assistant button.', 'off', 0, RT, 'com.heytap.speechassist', 'mic', 'sky')],
  vivo: [
    A('ads', 'Lock-screen Poster', 'News and ads on the lock screen.', 'The posters. ' + WALL, 'off', 1, CN, 'com.vivo.magazine', 'pic', 'indigo', 'back'),
    A('store', 'V-Appstore', 'Second app store. Sends offers.', STORE, 'quiet', 1, CN, 'com.vivo.appstore', 'bag', 'blue'),
    A('rec', 'vivo Browser', 'Browser with a news feed.', 'This browser. Your default one stays.', 'off', 2, GL, 'com.vivo.browser', 'web', 'white'),
    A('rec', 'System log upload', 'Collects logs for vivo.', 'Trial versions of system updates.', 'off', 2, CN, 'com.bbk.iqoo.logsystem', 'file', 'slate'),
    A('rec', 'Surveys', 'Sends usage data and asks for ratings.', 'Nothing.', 'off', 2, CN, 'com.vivo.nps', 'poll', 'gold', 'molt'),
    A('rec', 'Network data', 'Sends connection data to vivo.', 'Nothing.', 'off', 2, CN, 'com.vivo.networkimprove', 'cell', 'slate', 'back'),
    partner('Douyin', 'com.ss.android.ugc.aweme', 'note', 'ink'), partner('Pinduoduo', 'com.xunmeng.pinduoduo', 'heart', 'red', 'na'),
    A('opt', 'Game Center', 'Game store and game news.', 'The game store.', 'off', 0, GL, 'com.vivo.game', 'game', 'violet'),
    A('opt', 'EasyShare', 'Moves your data to a new phone.', 'The transfer app.', 'off', 0, GL, 'com.vivo.easyshare', 'swap', 'mint')],
  xiaomi: [
    A('ads', 'Wallpaper Carousel', 'News and ads on the lock screen.', 'The carousel. ' + WALL, 'off', 1, GL, 'com.miui.android.fashiongallery', 'pic', 'coral'),
    A('ads', 'System ads (msa)', 'Shows ads in Xiaomi\u2019s own apps.', 'Nothing you would notice.', 'off', 1, GL, 'com.miui.msa.global', 'ad', 'amber'),
    A('ads', 'Quick Apps', 'Opens web apps with ads.', 'Quick apps.', 'off', 1, GL, 'com.miui.hybrid', 'bolt', 'sky', 'you'),
    A('store', 'GetApps', 'Second app store. Sends offers.', STORE, 'quiet', 1, GL, 'com.xiaomi.mipicks', 'bag', 'blue'),
    A('rec', 'Facebook App Manager', 'Installs and updates Facebook in the background.', 'Nothing.', 'off', 2, GL, 'com.facebook.appmanager', 'load', 'navy'),
    partner('JD', 'com.jingdong.app.mall', 'box', 'red'),
    A('opt', 'App Vault', 'The page left of the home screen.', 'That page.', 'off', 0, GL, 'com.mi.android.globalminusscreen', 'page', 'green')],
  any: [
    A('ads', 'Glance', 'News and ads on the lock screen.', 'The feed. ' + WALL, 'off', 1, 'Recognized by its name', 'com.glance.internet', 'pic', 'coral'),
    A('rec', 'Facebook App Manager', 'Installs and updates Facebook in the background.', 'Nothing.', 'off', 2, RT, 'com.facebook.appmanager', 'load', 'navy'),
    A('rec', 'Facebook Services', 'Runs in the background for Facebook.', 'Nothing.', 'off', 2, RT, 'com.facebook.services', 'load', 'navy', 'you')],
};
const UNK = [['u1', 'com.example.oem.helper', 'Accessory helper', 'Pairs the maker\u2019s accessories.'], ['u2', 'com.example.oem.sync', 'Offer sync', 'Loads offers for the maker\u2019s shop.']];
const ASK = { ...paint('grey'), glyph: P.ask };
// group, id, name, text, only on, text while on, command that reads it
const TW = [
  ['Games', 'fi', 'Frame interpolation', 'Smoother motion in supported games', 'vivo'],
  ['Games', 'sr', 'Super resolution', 'Sharper picture in supported games', 'vivo'],
  ['Games', 'fps', 'Frame rate counter', 'Off', '', 'On'],
  ['Look', 'clock', 'Lock screen clocks', 'More clock faces and colors', 'vivo'],
  ['Look', 'blur', 'Blur and glass widgets', 'Effects on the home screen', 'vivo'],
  ['Look', 'sec', 'Seconds in the status bar', 'Off', '', 'On', 'secure clock_seconds'],
  ['Controls', 'cts', 'Circle to Search', 'Hold the navigation bar and draw a circle', 'vivo'],
  ['Controls', 'rot', 'Rotation button', 'Off', '', 'On, set on the device', 'secure show_rotation_suggestions'],
  ['Screen and radio', 'hz', 'Refresh rate per app', 'The device decides', '', '120 Hz for 3 apps'],
  ['Screen and radio', 'wifi', 'No Wi-Fi scanning while Wi-Fi is off', 'Off. Location is less exact with it on', '', 'On', 'global wifi_scan_always_enabled'],
];
const PAGES = ['device', 'apps', 'tweaks', 'repair', 'undo', 'setup'];
class Component extends DCLogic {
  constructor(p) {
    super(p);
    this.root = { current: null }; this.mainRef = { current: null }; this.logRef = { current: null };
    this.t = []; this.clock = 5 * 3600 + 43 * 60 + 12;
    this.state = { theme: this.props?.startTheme ?? 'dark', screen: this.props?.startScreen ?? 'device', from: '14px', dev: 0, col: {}, conn: 'usb', menu: false, about: false, prog: {}, way: 'usb', level: 'minimal', sel: null, applied: {}, open: {}, unk: {}, learned: false, copied: false, ans: false, busy: false, wave: false, run: -1, tw: { hz: true, rot: true }, got: {}, toast: '', query: '', log: [], logOpen: this.props?.logOpen ?? false, src: 'adb', lq: '', lw: false, pick: -1 };
    this.state.log = this.boot(0);
  }
  reduced() { return typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches; }
  later(fn, ms) { this.t.push(setTimeout(fn, this.reduced() ? Math.min(ms, 60) : ms)); }
  componentWillUnmount() { this.t.forEach(clearTimeout); }
  componentDidUpdate() { const e = this.logRef.current; if (e && this.stick) { e.scrollTop = e.scrollHeight; this.stick = false; } }
  // log lines in the format of "adb logcat -v threadtime"
  stamp() { this.k = ((this.k || 7) * 31 + 11) % 97; this.clock += .037 + this.k / 400; const s = this.clock, z = (n, w = 2) => String(Math.floor(n)).padStart(w, '0'); return `12-30 ${z(s / 3600)}:${z(s / 60 % 60)}:${z(s % 60)}.${z((s % 1) * 1000, 3)}`; }
  line(src, lv, tag, msg, out) { return { src, lv, out, msg, t: `${this.stamp()}  4312  4312 ${lv} ${tag.padEnd(8)}: ${msg}` }; }
  cmd(c, out, lv) { return [this.line('adb', 'I', 'adb', c), ...(out ? [this.line('adb', lv || 'I', 'adb', out, 1)] : [])]; }
  boot(i) { const D = DEV[i]; return [...this.cmd('adb devices -l', `(serial hidden)        device product:${D.id} model:${D.model.replace(/ /g, '_')} transport_id:1`), ...this.cmd('adb shell getprop ro.build.version.sdk', String(D.android + 20))]; }
  add(L) { this.stick = true; this.setState({ log: [...this.state.log, ...L].slice(-240) }); }
  apps(dev = this.state.dev) { const D = DEV[dev], stuck = D.set === 'vivo' && D.android === 17; return APPS[D.set].map((a, i) => ({ ...a, id: 'a' + i, cur: D.last === 'Never' && ['molt', 'old', 'back'].includes(a.cur) ? '' : a.cur, act: stuck && a.act === 'off' && /^com\.(vivo|bbk)\./.test(a.pkg) ? 'limit' : a.act })); }
  was(a) { const x = this.state.applied[DEV[this.state.dev].id]?.[a.id]; return x ?? ['molt', 'old', 'you'].includes(a.cur); }
  picks(level, dev) { const n = { none: 0, minimal: 1, recommended: 2 }[level], o = {}; this.apps(dev).forEach((a) => { if (a.cur !== 'na' && (this.was(a) || (a.lv && a.lv <= n))) o[a.id] = true; }); return o; }
  sel() { return this.state.sel ?? this.picks('minimal'); }
  ready() { const D = DEV[this.state.dev]; return (this.state.prog[D.id] ?? D.step) >= 5; }
  live() { return this.state.conn === 'usb' || this.state.conn === 'wifi'; }
  el(q) { return this.root.current ? this.root.current.querySelector(q) : null; }
  squish(name, tall) { const e = this.el(`[data-thumb="${name}"]`); if (!e || this.reduced() || !e.animate) return; const a = tall ? '.96 1.18' : '1.12 .85', b = tall ? '1.02 .96' : '.98 1.04'; e.animate([{ scale: '1 1' }, { scale: a, offset: .3 }, { scale: b, offset: .62 }, { scale: '1 1' }], { duration: 480, easing: 'ease-out' }); }
  nudge(id, delay) {
    if (this.reduced()) return;
    const e = this.el(`[data-row="${id}"]`), i = this.el(`[data-row="s-${id}"]`), o = { duration: 440, delay, easing: 'ease-out' };
    e?.animate?.([{ translate: '0 0' }, { translate: '5px 0', offset: .22 }, { translate: '-2px 0', offset: .55 }, { translate: '0 0' }], o);
    i?.animate?.([{ rotate: '0deg', scale: 1 }, { rotate: '-9deg', scale: 1.1, offset: .3 }, { rotate: '5deg', scale: .97, offset: .62 }, { rotate: '0deg', scale: 1 }], o);
  }
  go(screen) {
    if (screen === this.state.screen) return;
    const D = DEV[this.state.dev], open = ['device', 'setup'].includes(screen);
    if (!open && !this.ready()) { this.say(`Set up ${D.set === 'any' ? 'this ' + (D.tab ? 'tablet' : 'phone') : 'the ' + D.name} first`); screen = 'setup'; } else if (!open && !this.live()) { this.say('Connect the device first'); screen = 'device'; }
    this.squish('nav', true);
    const a = PAGES.indexOf(this.state.screen), b = PAGES.indexOf(screen);
    this.setState({ screen, from: a >= 0 && b >= 0 && b < a ? '-14px' : '14px', run: -1, wave: false, menu: false, about: false });
    this.mainRef.current?.scrollTo?.(0, 0);
  }
  say(toast) { this.setState({ toast }); clearTimeout(this.tt); this.tt = setTimeout(() => this.setState({ toast: '' }), 2600); }
  copy(text, done) { try { navigator.clipboard.writeText(text).catch(() => {}); } catch (e) {} this.say(done); }
  setLevel(level) { const before = this.sel(), after = this.picks(level); this.squish('level'); this.setState({ level, sel: after, wave: true }); let n = 0; this.apps().forEach((a) => { if (!!before[a.id] !== !!after[a.id]) this.nudge(a.id, 60 + 34 * n++); }); this.later(() => this.setState({ wave: false }), 900); }
  setDev(i) { this.stick = true; this.setState({ dev: i, conn: 'usb', sel: null, level: 'minimal', open: {}, unk: {}, learned: false, copied: false, ans: false, query: '', log: [...this.state.log, ...this.boot(i)].slice(-240) }); }
  setConn(conn, L) { this.setState({ conn, menu: false }); this.add(L); }
  changes() {
    const s = this.sel(), out = this.apps().filter((a) => a.cur !== 'na' && !!s[a.id] !== !!this.was(a)).map((a) => ({ ...a, revert: !!this.was(a) }));
    UNK.forEach(([id, pkg, name]) => { const k = this.state.unk[id]; if (k) out.push({ ...ASK, id, pkg, name: this.state.learned ? name : pkg, act: k === 1 ? 'limit' : 'off', unknown: true, lose: 'Not known.' }); });
    return out;
  }
  find() {
    if (this.state.busy) return;
    const a = this.apps(), off = a.find((x) => this.was(x));
    this.setState({ busy: true });
    [this.cmd('adb shell dumpsys device_policy', 'Device Owner Type: -1'), this.cmd('adb shell pm list packages -f --user 0'), this.cmd('adb shell pm list packages -d --user 0', off && 'package:' + off.pkg), this.cmd('adb shell dumpsys package packages'), this.cmd(`adb shell cmd appops get --user 0 ${a[0].pkg} RUN_ANY_IN_BACKGROUND`, 'RUN_ANY_IN_BACKGROUND: allow'), this.cmd('adb shell settings get global wifi_scan_always_enabled', '1')].forEach((L, i) => this.later(() => this.add(L), 210 * i));
    this.later(() => { this.setState({ busy: false }); this.go('apps'); }, 1420);
  }
  shell(c) {
    const p = c.pkg, u = '--user 0', ops = [...this.cmd(`adb shell cmd appops set ${u} ${p} RUN_ANY_IN_BACKGROUND ignore`), ...this.cmd(`adb shell cmd appops get ${u} ${p} RUN_ANY_IN_BACKGROUND`, 'RUN_ANY_IN_BACKGROUND: ignore')];
    if (c.revert) return this.cmd(`adb shell pm enable ${u} ${p}`, `Package ${p} new state: enabled`);
    if (c.act === 'gone') return this.cmd(`adb shell pm uninstall ${u} ${p}`, 'Success');
    if (c.act === 'quiet') return this.cmd(`adb shell pm revoke ${u} ${p} android.permission.POST_NOTIFICATIONS`);
    if (c.act === 'limit') return c.unknown ? ops : [...this.cmd(`adb shell pm disable-user ${u} ${p}`, `Cannot disable ${p} no root permission`, 'W'), ...ops];
    return this.cmd(`adb shell pm disable-user ${u} ${p}`, `Package ${p} new state: disabled-user`);
  }
  apply() {
    const C = this.changes(), n = C.length, id = DEV[this.state.dev].id;
    this.setState({ run: 0 });
    C.forEach((c, i) => this.later(() => { this.add([...this.shell(c), this.line('cat', 'I', 'ActivityManager', `Force stopping ${c.pkg} appid=${10120 + i} user=0: from pid 4312`)]); this.setState({ run: i + 1 }); }, 440 * (i + 1)));
    this.later(() => { this.add(this.cmd('adb reboot')); this.setState({ run: n + 1 }); }, 440 * n + 520);
    this.later(() => { this.add([...this.cmd('adb wait-for-device shell getprop sys.boot_completed', '1'), ...this.cmd('adb shell pm list packages -d --user 0')]); const ap = { ...(this.state.applied[id] || {}) }; C.forEach((c) => { if (!c.unknown) ap[c.id] = !c.revert; }); this.setState({ screen: 'done', run: -1, doneN: n, unk: {}, applied: { ...this.state.applied, [id]: ap } }); }, 440 * n + 2500);
  }
  prompt() { const D = DEV[this.state.dev]; return `Look up these Android packages. Device: ${D.name} (${D.model}), ${D.rom}, Android ${D.android}.\nSearch in English and Chinese. Do not guess: use "unknown" when no source explains a package.\nAnswer with this JSON only:\n[{"package":"","name":"","does":"","lose":"","kind":"feed | ads | store | leftover | feature | system | unknown","safe":"yes | no | unknown","source":""}]\n\n${UNK.map((u) => u[1]).join('\n')}`; }
  sample() { return '[' + UNK.map((u) => JSON.stringify({ package: u[1], name: u[2], does: u[3], safe: 'unknown' })).join(',\n ') + ']'; }
  renderVals() {
    const s = this.state, D = DEV[s.dev], sel = this.sel(), dark = s.theme === 'dark', apps = this.apps(), ch = this.changes(), kind = D.tab ? 'tablet' : 'phone', ready = this.ready(), live = this.live();
    const set = (o) => () => this.setState(o), flags = (l, v) => Object.fromEntries(l.map((k) => [k, k === v ? 'on' : ''])), ci = (i) => s.col[DEV[i].id] ?? 0, img = (i) => B + DEV[i].colors[ci(i)][2];
    const cn = { usb: ['Connected', 'Connected by cable', 'c-green', 'Switch to Wi-Fi to unplug it.'], wifi: ['Connected, Wi-Fi', 'Connected by Wi-Fi', 'c-green', `The PC and the ${kind} must stay on the same network.`], unauth: ['Not authorized', 'Not authorized', 'c-orange', `Unlock the ${kind} and tap Allow (允许).`], offline: ['Offline', 'Offline', 'c-orange', 'Unplug the cable and plug it in again.'], none: ['Not connected', 'Not connected', 'c-plain', 'Plug in the cable, or use Wi-Fi.'] }[s.conn];
    let wi = 0;
    const how = (a) => a.act === 'gone' ? 'Molt removes the app and its data. Only an app store can install it again.' : a.act === 'quiet' ? 'Molt blocks its notifications. The app stays and opens normally.' : a.act === 'limit' ? 'OriginOS 7 does not let a PC turn this app off. Molt stops its background work and notifications.' : `Molt turns the app off. If the ${kind} refuses, Molt stops its background work.`;
    const row = (a) => {
      const X = ACT[a.act], on = !!sel[a.id], was = !!this.was(a), na = a.cur === 'na', fresh = this.state.applied[D.id]?.[a.id];
      return { ...a, on, fixed: na, na: na ? 'na' : '', cls: (on ? 'on ' : '') + X.c, d: s.wave ? Math.min(34 * wi++, 300) + 'ms' : '0ms', peel: on || na ? 'peel ' + a.act : '', state: na ? 'Not installed' : on ? (was ? X.is : X.will) : was ? 'Will turn on again' : 'On', now: na ? `Not on this ${kind}` : !was ? (a.cur === 'back' && fresh === undefined ? 'On again since the last system update' : 'On') : fresh ? `${X.is}, changed by Molt today` : `${X.is}, ${a.cur === 'you' ? 'changed outside Molt' : `changed by Molt on ${a.cur === 'old' ? 12 : 28} December`}`, how: how(a), open: s.open[a.id] ? 'open' : '', openP: !!s.open[a.id], swLabel: `${X.verb} ${a.name}`, moreLabel: 'Details of ' + a.name, toggle: () => { this.nudge(a.id, 0); this.setState({ sel: { ...sel, [a.id]: !on }, level: 'own', wave: false }); }, toggleOpen: set({ open: { ...s.open, [a.id]: !s.open[a.id] } }) };
    };
    const q = s.query.trim().toLowerCase(), rows = apps.map(row), hit = (r) => !q || (r.name + r.pkg).toLowerCase().includes(q);
    const groups = Object.keys(G).map((k) => ({ title: G[k], rows: rows.filter((r) => r.g === k && hit(r)) })).filter((g) => g.rows.length).map((g) => ({ ...g, tally: `${g.rows.filter((r) => r.on).length} of ${g.rows.length}` }));
    const kin = (a, k) => k === 'off' ? a.act === 'off' || a.act === 'limit' : a.act === k, count = (k) => ch.filter((c) => !c.revert && kin(c, k)).length, max = (k) => Math.max(1, apps.filter((a) => !a.cur && kin(a, k)).length), frac = (n, m) => `calc(4px + (100% - 54px) * ${Math.min(1, m ? n / m : 0)})`;
    const show = (id) => () => { this.el(`[data-row="${id}"]`)?.scrollIntoView({ block: 'center', behavior: this.reduced() ? 'auto' : 'smooth' }); this.nudge(id, 180); };
    const total = ch.length, cur = s.screen === 'review' || s.screen === 'done' ? 'apps' : s.screen, n = s.run, running = n >= 0, step = s.prog[D.id] ?? D.step, wifi = s.way === 'wifi', ap = s.applied[D.id] || {}, side = ['apps', 'review', 'repair', 'undo'].includes(s.screen), dr = apps.filter((a) => a.cur === 'back' && ap[a.id] === undefined), some = dr.length > 0;
    const hist = [['Today', (a) => (a.act !== 'gone' && !['molt', 'old', 'you'].includes(a.cur) && a.id in ap)], ['28 December', (a) => a.cur === 'molt'], ['12 December', (a) => a.cur === 'old']].map(([t, f]) => [t, apps.filter(f)]).filter((r) => r[1].length);
    const undo = (l) => { this.add(l.flatMap((a) => this.shell({ ...a, revert: true }))); l.forEach((a) => this.nudge(a.id, 0)); this.setState({ sel: null, level: 'minimal', applied: { ...s.applied, [D.id]: { ...ap, ...Object.fromEntries(l.map((a) => [a.id, false])) } } }); };
    const steps = [
      ['Get ADB', ['Molt downloads it from Google and checks the file.', 'Read Google\u2019s license before you accept it.'], 'Accept and download'],
      wifi ? ['Connect by Wi-Fi', [`Put the PC and the ${kind} on the same Wi-Fi network.`, ...(D.android >= 13 ? [] : ['Android 12 and older ask again after every restart.'])], 'Next'] : ['Connect the cable', ['Use a cable that carries data, not only power.', `On the ${kind}, choose *File transfer* (传输文件).`], 'Next'],
      [wifi ? 'Turn on Wireless debugging' : 'Turn on USB debugging', [`In *Settings*, open *About ${kind}* and tap *Version number* (版本号) seven times.`, `Open *Developer options* (开发者选项) and turn on *${wifi ? 'Wireless debugging* (无线调试)' : 'USB debugging* (USB 调试)'}.`], 'Next'],
      wifi ? ['Pair this PC', ['Tap *Pair device with pairing code* (使用配对码配对设备).', 'Type what the device shows.'], 'Pair'] : ['Allow this PC', [`Unlock the ${kind}, tick *Always allow from this computer* and tap *Allow* (允许).`], 'Next'],
      ['Read the current state', ['Molt checks who manages the device and which changes it accepts.', 'It also reads what is already off, limited or silent.'], 'Read'],
    ];
    const L = s.log.filter((l) => l.src === s.src && (!s.lw || l.lv !== 'I') && (!s.lq || l.t.toLowerCase().includes(s.lq.toLowerCase()))), pk = L[s.pick];
    return {
      root: this.root, mainRef: this.mainRef, logRef: this.logRef, from: s.from, dev: D.colors[ci(s.dev)][3], kind,
      theme: dark ? 'dark' : 'light', aboutOpen: s.about, aboutUpd: () => { this.setState({ about: false }); this.say('Molt 2.0 is the newest version'); }, aboutSrc: () => { this.setState({ about: false }); this.say('Opens GitHub in the browser'); }, aboutLic: () => { this.setState({ about: false }); this.say('Opens the list of licenses'); },
      lit: ['device', 'done'].includes(s.screen) ? 'lit' : '', themeLabel: dark ? 'Light theme' : 'Dark theme', flipTheme: set({ theme: dark ? 'light' : 'dark' }), sunTurn: dark ? '-90deg' : '0deg', sunS: dark ? '.4' : '1', sunO: dark ? '0' : '1', moonTurn: dark ? '0deg' : '90deg', moonS: dark ? '1' : '.4', moonO: dark ? '1' : '0',
      is: { list: side, ...Object.fromEntries([...PAGES, 'review', 'done'].map((k) => [k, k === s.screen])) }, n: flags(PAGES, cur), navY: PAGES.indexOf(cur) * 42 + 'px', navC: { device: 'c-blue', apps: 'c-orange', tweaks: 'c-blue', repair: 'c-green', undo: 'c-green', setup: 'c-orange' }[cur], lk: ready && live ? '' : 'lock', setupTag: ready ? '' : `${step} of 5`,
      goDevice: () => this.go('device'), goApps: () => this.go('apps'), goTweaks: () => this.go('tweaks'), goRepair: () => this.go('repair'), goUndo: () => this.go('undo'), goSetup: () => this.go('setup'), goReview: () => this.go('review'), about: set({ about: !s.about, menu: false }),
      menuOpen: s.menu, toggleMenu: set({ menu: !s.menu, about: false }), cn: { short: cn[0], long: cn[1], c: cn[2], help: cn[3], live: live ? 'live' : '', gray: live ? '' : 'gray', usb: s.conn === 'usb' ? 'cur' : '', wifi: s.conn === 'wifi' ? 'cur' : '' },
      useUsb: () => this.setConn('usb', this.boot(s.dev).slice(0, 2)), useWifi: () => this.setConn('wifi', [...this.cmd('adb mdns services', '(serial hidden)        _adb-tls-connect._tcp        192.168.1.24:37313'), ...this.cmd('adb connect 192.168.1.24:37313', 'connected to 192.168.1.24:37313')]),
      unplug: () => this.setConn('none', this.cmd('adb shell true', 'adb: no devices/emulators found', 'E')), showUnauth: () => this.setConn('unauth', this.cmd('adb shell true', 'adb: device unauthorized.', 'E')), showOffline: () => this.setConn('offline', this.cmd('adb shell true', 'adb: device offline', 'E')),
      d: { ...D, os: D.set === 'any' ? D.rom : `${D.rom} on Android ${D.android}`, img: img(s.dev), pct: Math.round(100 * D.used / D.size) + '%', colors: D.colors.length > 1 ? D.colors.map((c, i) => ({ label: c[0], hex: c[1], ring: i === ci(s.dev) ? '0 0 0 2.5px var(--bg), 0 0 0 4.5px var(--tx)' : 'inset 0 0 0 1px rgba(128,128,128,.5)', pick: set({ col: { ...s.col, [D.id]: i } }) })) : [] },
      stack: DEV.flatMap((v, i) => v.colors.map((c, j) => ({ img: B + c[2], alt: `${v.name}, ${c[0].toLowerCase()}`, pad: v.pad, cls: i === s.dev && j === ci(i) ? (live ? 'on' : 'on gray') : i < s.dev || (i === s.dev && j < ci(i)) ? 'past' : '' }))),
      devices: DEV.map((v, i) => ({ name: v.name, img: img(i), cls: i === s.dev ? 'on' : '', pick: () => this.setDev(i) })),
      canRead: live, canRun: ready && live, noRun: !(ready && live), noRunText: !live ? cn[3] : `This ${kind} is not set up yet.`, noRunLabel: !live ? 'Try again' : step ? 'Continue setup' : 'Set up', noRunGo: () => live ? this.go('setup') : this.setConn('usb', this.boot(s.dev).slice(0, 2)),
      find: () => this.find(), findLabel: s.busy ? 'Reading the device' : 'Check for bloat',
      query: s.query, typeQuery: (e) => this.setState({ query: e.target.value }), groups, showUnk: !q, sideW: D.tab ? '400px' : '308px', sideH: `calc(100vh - ${s.logOpen ? 288 : 76}px)`,
      scr: D.tab ? { box: 'width: 100%; max-width: 380px; aspect-ratio: 7 / 5', r: '20px', cols: 5, ic: '42px' } : { box: 'height: min(100%, 460px); aspect-ratio: 9 / 18.4', r: '32px', cols: 3, ic: '44px' },
      icons: [...rows.map((r) => ({ ...r, peel: ['repair', 'undo'].includes(s.screen) ? (this.was(r) ? 'peel ' + r.act : '') : r.peel, d: s.wave ? r.d : '0ms', key: 's-' + r.id, o: r.cur === 'na' ? 0 : r.on && r.act === 'gone' ? .4 : 1, show: show(r.id) })), ...UNK.map(([id, pkg]) => ({ ...ASK, key: 's-' + id, name: pkg, peel: s.unk[id] ? 'peel' : '', d: '0ms', o: 1, show: show(id) }))],
      lv: flags(['none', 'minimal', 'recommended'], s.level), lvP: { none: s.level === 'none', minimal: s.level === 'minimal', recommended: s.level === 'recommended' }, levelX: { none: '0%', minimal: '100%', recommended: '200%' }[s.level] ?? '100%', levelO: s.level === 'own' ? 0 : 1, setNone: () => this.setLevel('none'), setMinimal: () => this.setLevel('minimal'), setRecommended: () => this.setLevel('recommended'),
      levelText: { none: 'Keeps the device as it is now', minimal: 'Lock screen ads, ad services and store offers', recommended: 'Minimal and the leftovers', own: 'Your own selection' }[s.level],
      unk: { count: String(UNK.length), copyLabel: s.copied ? 'Copied' : 'Copy question', importLabel: s.learned ? 'Answer added' : 'Paste answer', promptO: s.copied && !s.learned ? 'open' : '', ansO: s.ans ? 'open' : '', ansP: s.ans, prompt: this.prompt(), answer: s.answer ?? this.sample(), rows: UNK.map(([id, pkg, name, does]) => { const k = s.unk[id] ?? 0, pick = (v) => () => { this.squish(id); this.nudge(id, 0); const o = v === 2 ? Object.fromEntries(Object.entries(s.unk).map(([a, b]) => [a, b === 2 ? 1 : b])) : s.unk; this.setState({ unk: { ...o, [id]: v } }); }; return { ...ASK, id, pkg, name: s.learned ? name : pkg, does: s.learned ? does : 'No description', peel: k ? (k === 1 ? 'peel quiet' : 'peel') : '', x: k * 100 + '%', k0: k === 0 ? 'on' : '', k1: k === 1 ? 'on' : '', k2: k === 2 ? 'on' : '', s0: pick(0), s1: pick(1), s2: pick(2), warn: k === 2 ? 'open' : '', cls: k ? 'on c-blue' : '' }; }) },
      copyPrompt: () => { this.setState({ copied: true, ans: false }); this.copy(this.prompt(), 'Question copied'); }, openAnswer: () => { if (!s.learned) this.setState({ ans: !s.ans, copied: false }); }, typeAnswer: (e) => this.setState({ answer: e.target.value }), addAnswer: () => { this.setState({ learned: true, ans: false }); UNK.forEach(([id], i) => this.nudge(id, 90 * i)); this.say('2 apps added to your library'); },
      total, totalWord: total === 1 ? 'change' : 'changes', digits: String(total).padStart(2, '0').split('').map((c, i) => ({ y: -c + 'em', w: i === 0 && total < 10 ? '0em' : '.62em' })), noneSel: total === 0,
      meters: [[D.set === 'vivo' && D.android === 17 ? 'Limit' : 'Turn off', 'off', 'c-blue'], ['Silence', 'quiet', 'c-green'], ['Uninstall', 'gone', 'c-orange']].map(([t, k, c]) => ({ t, c, n: count(k), x: frac(count(k), max(k)) })),
      rv: { title: total === 1 ? '1 change' : total + ' changes', sub: `The ${kind} restarts once at the end. Unlock it when it is back.`, rows: ch.map((c, i) => ({ ...c, peel: c.revert ? '' : 'peel ' + c.act, c: c.revert ? 'c-green' : ACT[c.act].c, verb: c.revert ? 'Turn on again' : ACT[c.act].verb, note: c.unknown ? 'No description' : c.revert ? 'Back to how it was' : c.does, gone: running && i < n ? 'gone' : '' })), running, idle: !running, step: n > total ? `Restarting. Unlock the ${kind} when it is back.` : `Change ${Math.min(n + 1, total)} of ${total}`, pct: Math.min(100, Math.round(100 * Math.max(0, n) / (total + 1))) + '%', x: frac(Math.max(0, n), total + 1) },
      apply: () => this.apply(), dn: { title: s.doneN === 1 ? '1 change made' : `${s.doneN ?? 3} changes made`, sub: `Molt read the ${kind} again after the restart. Every change is in place.` },
      tweakGroups: [...new Set(TW.map((t) => t[0]))].map((g) => ({ title: g, rows: TW.filter((t) => t[0] === g).map(([, id, name, t, only, onText, key]) => { const off = only === 'vivo' && D.set !== 'vivo', on = !!s.tw[id] && !off; return { id, name, off, on, na: off ? 'na' : '', s: off ? 'Only on vivo' : on ? (s.tw[id] === 1 ? 'On' : onText || t) : t, cls: (on ? 'on ' : '') + 'c-blue', toggle: () => { this.nudge(id, 0); this.setState({ tw: { ...s.tw, [id]: on ? false : 1 } }); if (key) this.add(this.cmd(`adb shell settings put ${key} ${on === (id === 'wifi') ? 1 : 0}`)); } }; }) })),
      official: [['SolCube', 'Gestures and overlays'], ['otweak', 'Clocks and glass effects'], ['OriginOS Toolkit', 'Widgets and small tweaks']].map(([name, t], i) => { const off = D.set !== 'vivo', has = i === 0 && !off; return { name, na: off ? 'na' : '', off: off || has || !!s.got[name], s: off ? 'Only on vivo' : t, label: s.got[name] ?? (has ? 'Installed' : 'Install'), get: () => { this.setState({ got: { ...s.got, [name]: 'Checking' } }); this.add(this.cmd(`adb install ${name.replace(/ /g, '-').toLowerCase()}.apk`, 'Performing Streamed Install')); this.later(() => { this.add([this.line('adb', 'I', 'adb', 'Success', 1)]); this.setState({ got: { ...this.state.got, [name]: 'Installed' } }); this.say(name + ' installed'); }, 1200); } }; }),
      rp: { title: some ? `The update brought ${dr.length} apps back` : 'Nothing to repair', some, none: !some, noneText: D.last === 'Never' && !Object.keys(ap).length ? `Molt has not changed anything on this ${kind} yet.` : 'Every app is as you left it.', go: () => { dr.forEach((x, i) => this.nudge(x.id, 90 * i)); this.add(dr.flatMap((a) => this.shell(a))); this.setState({ sel: null, level: 'minimal', applied: { ...s.applied, [D.id]: { ...ap, ...Object.fromEntries(dr.map((a) => [a.id, true])) } } }); this.say(dr.length + ' apps repaired'); }, rows: dr.map((a) => ({ ...a, peel: '', s: a.act === 'quiet' ? 'Can send notifications again' : 'On again', b: '', c: 'c-green', cls: '' })) },
      noRuns: !hist.length, runs: hist.map(([t, l]) => ({ t, many: l.filter((a) => this.was(a)).length > 1, all: () => { undo(l.filter((a) => this.was(a))); this.say(l.length === 1 ? l[0].name + ' is back' : l.length + ' apps are back'); }, rows: l.map((a) => { const off = this.was(a); return { ...a, peel: off ? 'peel ' + a.act : '', v: off ? ACT[a.act].is : 'On', gone: off ? '' : 'gone', back: () => { undo([a]); this.say(a.name + ' is back'); } }; }) })),
      sp: { title: ready ? `${D.name} is set up` : D.set === 'any' ? `Set up this ${kind}` : `Set up the ${D.name}`, sub: ready ? 'Molt remembers this for each device.' : 'Once per device. The other pages open after the last step.' }, way: flags(['usb', 'wifi'], s.way), wayX: wifi ? '100%' : '0%', wayUsb: () => { this.squish('way'); this.setState({ way: 'usb' }); }, wayWifi: () => { this.squish('way'); this.setState({ way: 'wifi' }); },
      steps: steps.map(([t, x, l], i) => { const dn = i < step, now = i === step; return { id: 'p' + i, n: dn ? '✓' : i + 1, t, l, way: i === 1, code: wifi && i === 3, q: x.map((z) => ({ parts: z.split('*').map((w, j) => ({ t: w, w: j % 2 ? 650 : 400, c: j % 2 ? 'var(--tx)' : 'var(--tx2)' })) })), b: dn ? 'Done' : '', nb: dn ? 'color-mix(in oklab, var(--green) 24%, transparent)' : now ? 'var(--act)' : 'var(--well)', nc: dn ? 'var(--green)' : now ? '#fff' : 'var(--tx2)', open: now ? 'open' : '', go: () => { this.nudge('p' + i, 0); this.setState({ prog: { ...s.prog, [D.id]: i + 1 } }); this.add([this.cmd('adb version', 'Android Debug Bridge version 1.0.41'), this.cmd('adb devices -l', 'List of devices attached'), this.cmd('adb devices -l', '(serial hidden)        unauthorized', 'W'), wifi ? this.cmd('adb pair 192.168.1.24:41235', 'Successfully paired to 192.168.1.24:41235') : this.boot(s.dev), this.cmd('adb shell dumpsys device_policy', 'Device Owner Type: -1')][i]); if (i === 3 && wifi) this.setState({ conn: 'wifi' }); if (i === 4) { this.say(`${D.name} is ready`); this.later(() => this.go('device'), 900); } } }; }),
      lg: { open: s.logOpen ? 'open' : '', isOpen: s.logOpen, isShut: !s.logOpen, toggle: () => { this.stick = true; this.setState({ logOpen: !s.logOpen }); }, last: s.log.length ? s.log[s.log.length - 1].t : '', srcX: s.src === 'adb' ? '0%' : '100%', s0: s.src === 'adb' ? 'on' : '', s1: s.src === 'cat' ? 'on' : '', adb: () => { this.squish('src'); this.stick = true; this.setState({ src: 'adb', pick: -1 }); }, cat: () => { this.squish('src'); const seen = s.log.some((l) => l.k); this.stick = true; this.setState({ src: 'cat', pick: -1 }); if (!seen) this.add([this.line('cat', 'I', 'ActivityManager', `Start proc 21877:${dr[1].pkg}/u0a120 for broadcast`), this.line('cat', 'W', 'ActivityManager', `Background start not allowed: service Intent { cmp=${dr[0].pkg}/.PushService } from pid=21904 uid=10122`), this.line('cat', 'E', 'AndroidRuntime', 'java.lang.SecurityException: Permission Denial: not allowed to send broadcast')].map((l) => ({ ...l, k: 1 }))); }, q: s.lq, type: (e) => this.setState({ lq: e.target.value, pick: -1 }), w: s.lw, wc: s.lw ? 'c-orange' : 'c-plain', wbg: s.lw ? 'color-mix(in oklab, var(--orange) 18%, transparent)' : 'transparent', warn: set({ lw: !s.lw, pick: -1 }), has: !!pk, url: pk ? 'https://www.google.com/search?q=' + encodeURIComponent('android ' + pk.msg) : '#', copy: () => this.copy((pk ? [pk] : L).map((l) => l.t).join('\n'), pk ? 'Line copied' : 'Log copied'), clear: set({ log: [], pick: -1 }), lines: L.map((l, i) => ({ t: l.t, c: `${l.lv} ${l.out ? 'O' : ''} ${i === s.pick ? 'sel' : ''}`, pick: set({ pick: i === s.pick ? -1 : i }) })) },
      toast: s.toast || ' ', toastC: s.toast ? 'show' : '',
    };
  }
}
