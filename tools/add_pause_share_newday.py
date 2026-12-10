"""Neuer Tag -> Startscreen mit frischem Rätsel; Pause-Knopf neben „Neues Spiel“; Teilen-Screen mit QR-Code.
Aufruf: python3 tools/add_pause_share_newday.py <datei>  (ändert die Datei an Ort und Stelle)
qr_path.txt: QR-Code für https://myselfandai.github.io/brain-gym/ erste Zeile Rastergröße, zweite Zeile SVG-Pfad;
erzeugt mit: osascript -l JavaScript tools/make_qr.js <url>"""
import os, sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
QR_N, QR = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qr_path.txt')).read().strip().split('\n')

def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:70], s.count(old))
    s = s.replace(old, new)

# ---------- CSS ----------
rep('.lang {\n', '''/* ---- Pause und Teilen ---- */
/* Pause und „Neues Spiel“ bleiben als Paar zusammen, auch wenn die Zeile umbricht */
.levels .game-actions { margin-left: auto; display: flex; gap: 6px; }
.levels .pause { padding: 0; width: 38px; display: grid; place-items: center; }
.levels .pause svg { width: 13px; height: 13px; fill: var(--accent); }
.levels .pause:disabled { opacity: .35; cursor: default; }
.record-word .lp { font-size: min(21vw, 15vh, 8rem); margin-right: .18em; }
.record-word .lsh { font-size: min(15vw, 10vh, 5.5rem); margin-right: .18em; }
.record-word.jf .line span { font-family: "Dela Gothic One", sans-serif; -webkit-text-stroke: .012em var(--r-face); }
.share-btn {
  position: absolute; top: max(22px, calc(env(safe-area-inset-top, 0px) + 10px)); left: 50%; translate: -50% 0;
  display: flex; align-items: center; gap: 7px; cursor: pointer;
  font: 700 0.92rem/1 var(--body); letter-spacing: .08em; text-transform: uppercase; color: var(--r-plum);
  background: none; border: 2px solid var(--r-plum); border-radius: 999px; padding: 8px 13px 7px 10px;
}
.share-btn svg { width: 17px; height: 17px; fill: var(--r-plum); }
.share-btn:focus { outline: none; }
.share-btn:focus-visible { outline: 3px solid var(--r-plum); outline-offset: 3px; }
#share { z-index: 51; } /* liegt auch über dem Pause-Screen */
.share-inner { gap: 26px; }
.qr-card {
  width: min(64vw, 36vh, 250px); padding: 12px; background: #fff; line-height: 0;
  border: 3px solid var(--r-plum); border-radius: 18px; box-shadow: 6px 6px 0 var(--r-side);
}
.qr-card svg { width: 100%; height: auto; display: block; }
.record.play .qr-card { animation: rise .5s ease-out .3s both; }
.share-link { padding: 12px 26px 9px; }
.share-link b { font-size: 1.5rem; }
html:lang(ja) .share-link b { font-family: "Dela Gothic One", sans-serif; font-size: 1.25rem; }
.lang {
''')

# ---------- Markup ----------
rep('    <button class="new" id="new" data-t="newGame">Neues Spiel</button>',
    '    <span class="game-actions">\n'
    '      <button class="pause" id="pause" type="button" aria-label="Pause" title="Pause (P)" data-t-aria="pause" data-t-title="pauseTitle">'
    '<svg viewBox="0 0 12 12" aria-hidden="true"><rect x="1" y="0" width="3.6" height="12" rx="1"/><rect x="7.4" y="0" width="3.6" height="12" rx="1"/></svg></button>\n'
    '      <button class="new" id="new" data-t="newGame">Neues Spiel</button>\n'
    '    </span>')

rep('''    <p class="start-info" id="start-info"></p>
  </div>
''', '''    <p class="start-info" id="start-info"></p>
  </div>
  <button class="share-btn" id="share-btn" type="button">
    <svg viewBox="0 0 16 16" aria-hidden="true"><path d="M0 0h7v7H0zM2 2v3h3V2zM9 0h7v7H9zM11 2v3h3V2zM0 9h7v7H0zM2 11v3h3v-3zM9 9h3v3H9zM12 12h4v4h-4zM14 9h2v2h-2zM9 13h2v3H9z" fill-rule="evenodd"/></svg>
    <span data-t="share">Teilen</span>
  </button>
''')

rep('<div class="record" id="daily" hidden', f'''<div class="record" id="share" hidden role="dialog" aria-label="Teilen" data-t-aria="share">
  <div class="record-inner share-inner">
    <div class="record-word" id="share-word" aria-hidden="true"></div>
    <div class="qr-card"><svg viewBox="0 0 {QR_N} {QR_N}" shape-rendering="crispEdges" role="img" aria-label="QR-Code"><rect width="{QR_N}" height="{QR_N}" fill="#fff"/><path fill="#2c1a33" d="{QR}"/></svg></div>
    <button class="start-btn share-link" id="share-link" type="button"><b data-t="shareLink">Link teilen</b></button>
    <p class="record-close" id="share-msg"></p>
  </div>
</div>

<div class="record" id="pause-screen" hidden role="dialog" aria-label="Pause" data-t-aria="pause">
  <div class="record-inner">
    <div class="record-word" id="pause-word" aria-hidden="true"></div>
    <div class="record-time"><b id="pause-time">00:00</b><span id="pause-lv"></span></div>
    <p class="record-close" data-t="tapResume">Tippen zum Weiterspielen</p>
  </div>
  <button class="share-btn" id="share-btn-pause" type="button">
    <svg viewBox="0 0 16 16" aria-hidden="true"><path d="M0 0h7v7H0zM2 2v3h3V2zM9 0h7v7H9zM11 2v3h3V2zM0 9h7v7H0zM2 11v3h3v-3zM9 9h3v3H9zM12 12h4v4h-4zM14 9h2v2h-2zM9 13h2v3H9z" fill-rule="evenodd"/></svg>
    <span data-t="share">Teilen</span>
  </button>
</div>

<div class="record" id="daily" hidden''')

# ---------- Texte ----------
T = {
  'de': ("B für Bombe.", "B für Bombe, P für Pause.", "'Pause'", "'Pause (P)'", "'Tippen zum Weiterspielen'", "'Teilen'", "'Link teilen'",
         "'Mit der Handykamera scannen'", "'Link kopiert!'", "'Brain Gym – drei Sudokus am Tag'", "'PAUSE'", "'TEILEN!'"),
  'en': ("B for bomb.", "B for bomb, P for pause.", "'Pause'", "'Pause (P)'", "'Tap to resume'", "'Share'", "'Share link'",
         "'Scan with your phone camera'", "'Link copied!'", "'Brain Gym – three sudokus a day'", "'PAUSE'", "'SHARE!'"),
  'it': ("B per la bomba.", "B per la bomba, P per la pausa.", "'Pausa'", "'Pausa (P)'", "'Tocca per riprendere'", "'Condividi'", "'Condividi link'",
         "'Inquadra con la fotocamera'", "'Link copiato!'", "'Brain Gym – tre sudoku al giorno'", "'PAUSA'", "'CONDIVIDI!'"),
  'ja': ("B でボム。", "B でボム、P で一時停止。", "'一時停止'", "'一時停止 (P)'", "'タップして再開'", "'シェア'", "'リンクをシェア'",
         "'スマホのカメラで読み取ってね'", "'リンクをコピーしました！'", "'Brain Gym – 1日3問の数独'", "'ポーズ'", "'シェア！'"),
}
for l, (ko, kn, pa, pt, tr_, sh, sl, sc, cp, stx, pw, sw) in T.items():
    assert ko in s, ko
    s = s.replace(ko, kn)  # auch der Vorgabetext im HTML
    add = (f"pause: {pa}, pauseTitle: {pt}, tapResume: {tr_}, share: {sh}, shareLink: {sl}, scan: {sc}, copied: {cp},\n      "
           f"shareText: {stx}, pauseWord: {pw}, shareWord: {sw},\n      ")
    head = f"\n    {l}: {{\n      "
    assert s.count(head) == 1, l
    i = s.index(head) + len(head)
    s = s[:i] + add + s[i:]

# ---------- Logik ----------
# Rätsel merken sich ihren Tag
rep("hints: 0, bombs: BOMBS, seconds: 0, history: [], solved: false, counted: false };",
    "hints: 0, bombs: BOMBS, seconds: 0, history: [], solved: false, counted: false, day: today() };")

# Schriftzüge für Pause und Teilen
rep("    if (S) { render(); updateStart(); }\n  }\n  function setLang",
    """    setWord($('pause-word'), T.pauseWord, 'lp');
    setWord($('share-word'), T.shareWord, 'lsh');
    if (S) { render(); updateStart(); }
  }
  // 3D-Schriftzug aus einzelnen Buchstaben, leicht verkippt wie die übrigen Screens
  function setWord(el, text, cls) {
    const tilt = ['rotate:-4deg', 'translate:0 6px', '', 'translate:0 -6px', '', 'translate:0 4px', '', 'translate:0 -4px', ''];
    const chars = [...text], last = chars.length - 1;
    el.className = 'record-word' + (lang === 'ja' ? ' jf' : '');
    el.innerHTML = `<div class="line ${cls}">` +
      chars.map((ch, k) => `<span style="--i:${k}; ${k === last && last > 2 ? 'rotate:6deg' : tilt[k] || ''}">${ch}</span>`).join('') + '</div>';
  }
  function setLang""")

rep("    $('bomb-n').textContent = S.bombs;", "    $('pause').disabled = S.solved;\n    $('bomb-n').textContent = S.bombs;")

# Timer läuft nicht während der Pause
rep("if (document.hidden || !$('start').hidden) return; S.seconds++;",
    "if (document.hidden || !$('start').hidden || !$('pause-screen').hidden) return; S.seconds++;")

# Tasten: P pausiert, in der Pause setzen P/Leertaste/Enter/Esc fort
rep("    const k = e.key;\n    if ((e.ctrlKey",
    "    if (!$('pause-screen').hidden) { if (/^(p|P| |Enter|Escape)$/.test(e.key)) { e.preventDefault(); resume(); } return; }\n"
    "    const k = e.key;\n    if ((e.ctrlKey")
rep("    if (k === 'b' || k === 'B') { bomb(); return; }",
    "    if (k === 'b' || k === 'B') { bomb(); return; }\n    if (k === 'p' || k === 'P') { pause(); return; }")

rep("  // ---------- Wiring ----------", """  // ---------- Pause ----------
  const pauseEl = $('pause-screen');
  const replay = el => { el.classList.remove('play'); void el.offsetWidth; el.classList.add('play'); };
  function pause() {
    if (S.solved || !$('start').hidden) return;
    $('pause-time').textContent = fmt(S.seconds);
    $('pause-lv').textContent = label(S.level);
    pauseEl.hidden = false; replay(pauseEl); save();
  }
  function resume() { pauseEl.hidden = true; pauseEl.classList.remove('play'); }
  $('pause').addEventListener('click', pause);
  pauseEl.addEventListener('click', resume);

  // ---------- Teilen ----------
  const APP_URL = 'https://myselfandai.github.io/brain-gym/';
  const shareEl = $('share');
  document.querySelectorAll('.share-btn').forEach(b => b.addEventListener('click', e => {
    e.stopPropagation();
    $('share-msg').textContent = tr().scan;
    shareEl.hidden = false; replay(shareEl);
  }));
  shareEl.addEventListener('click', () => { shareEl.hidden = true; shareEl.classList.remove('play'); });
  $('share-link').addEventListener('click', async e => {
    e.stopPropagation();
    if (navigator.share) { try { await navigator.share({ title: 'Brain Gym', text: tr().shareText, url: APP_URL }); } catch {} return; }
    try { await navigator.clipboard.writeText(APP_URL); $('share-msg').textContent = tr().copied; }
    catch { $('share-msg').textContent = APP_URL; }
  });

  // ---------- Neuer Tag ----------
  // Ein Rätsel von gestern wird nicht fortgesetzt: neuer Tag heißt Startscreen mit frischem Rätsel.
  function isNewDay() {
    if (S.day) return S.day !== today();
    try { const v = JSON.parse(localStorage.getItem('sudoku-daily') || 'null'); return !!v && v.date !== today(); } catch { return false; }
  }
  function showStart() {
    resume(); shareEl.hidden = true;
    const el = $('start'); el.hidden = false; replay(el); updateStart();
  }
  function checkNewDay() {
    if (!S || !isNewDay()) return false;
    newGame(S.level || 'mittel'); showStart();
    return true;
  }
  // iPhone-Web-App bleibt oft im Hintergrund offen: beim Zurückkehren erneut prüfen
  document.addEventListener('visibilitychange', () => { if (!document.hidden) checkNewDay(); });
  window.addEventListener('pageshow', () => checkNewDay());

  // ---------- Wiring ----------""")

rep("      S = saved; if (S.bombs === undefined) S.bombs = BOMBS; delete S.jokers; delete S.jokerCell; render(); startTimer();",
    "      S = saved; if (S.bombs === undefined) S.bombs = BOMBS; delete S.jokers; delete S.jokerCell;\n"
    "      if (isNewDay()) newGame(S.level || 'mittel');\n"
    "      else { if (!S.day) { S.day = today(); save(); } render(); startTimer(); }")

open(p, 'w', encoding='utf-8').write(s)
print('ok')
