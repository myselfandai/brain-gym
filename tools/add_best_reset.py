"""Bestzeiten zurücksetzen: lange auf „Bestzeit“ drücken -> Sicherheitsabfrage im Retro-Look.
Aufruf: python3 tools/add_best_reset.py <datei>  (ändert die Datei an Ort und Stelle)"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:70], s.count(old))
    s = s.replace(old, new)

# ---------- CSS ----------
rep('.lang {\n', '''/* ---- Bestzeiten zurücksetzen ---- */
.stat.best-hold { cursor: pointer; -webkit-user-select: none; user-select: none; -webkit-touch-callout: none; touch-action: manipulation; }
.stat.best-hold.holding { transition: transform .7s ease-in; transform: scale(.9); }
.stat.best-hold.holding b, .stat.best-hold.holding .label { color: var(--error); transition: color .7s ease-in; }
.reset-inner { gap: 22px; max-width: 340px; }
.reset-q { margin: 0; font-family: var(--r-block); font-size: 2.3rem; line-height: 1.05; color: var(--r-plum); text-wrap: balance; }
html:lang(ja) .reset-q { font-family: "Dela Gothic One", sans-serif; font-size: 1.6rem; line-height: 1.35; }
.reset-inner .start-tag { line-height: 1.4; text-wrap: balance; }
.reset-actions { display: flex; flex-direction: column; align-items: center; gap: 12px; margin-top: 6px; }
.reset-no {
  font: 700 0.92rem/1 var(--body); letter-spacing: .08em; text-transform: uppercase; color: var(--r-ink);
  background: none; border: 0; border-radius: 999px; padding: 10px 16px; cursor: pointer;
}
.reset-no:focus { outline: none; }
.reset-no:focus-visible { outline: 3px solid var(--r-plum); outline-offset: 3px; }
.lang {
''')

# ---------- Markup ----------
rep('      <div class="stat"><span class="label" data-t="best">Bestzeit</span><b id="best">–</b></div>',
    '      <div class="stat best-hold" id="best-stat" title="Lange drücken zum Zurücksetzen" data-t-title="bestTitle"><span class="label" data-t="best">Bestzeit</span><b id="best">–</b></div>')

rep('<div class="record" id="daily" hidden', '''<div class="record" id="reset" hidden role="alertdialog" aria-labelledby="reset-q" aria-describedby="reset-info">
  <div class="record-inner reset-inner">
    <p class="reset-q" id="reset-q" data-t="resetQ">Alle Bestzeiten löschen?</p>
    <p class="start-tag" id="reset-info" data-t="resetInfo"></p>
    <div class="reset-actions">
      <button class="start-btn" id="reset-yes" type="button"><b data-t="resetYes">Löschen</b></button>
      <button class="reset-no" id="reset-no" type="button" data-t="resetNo">Abbrechen</button>
    </div>
  </div>
</div>

<div class="record" id="daily" hidden''')

# ---------- Texte ----------
T = {
  'de': ("'Alle Bestzeiten löschen?'", "'Das gilt für alle vier Level und lässt sich nicht rückgängig machen.'", "'Löschen'", "'Abbrechen'",
         "'Bestzeiten gelöscht.'", "'Lange drücken zum Zurücksetzen'"),
  'en': ("'Delete all best times?'", "'This applies to all four levels and can’t be undone.'", "'Delete'", "'Cancel'",
         "'Best times deleted.'", "'Long-press to reset'"),
  'it': ("'Cancellare tutti i record?'", "'Vale per tutti e quattro i livelli e non si può annullare.'", "'Cancella'", "'Annulla'",
         "'Record cancellati.'", "'Tieni premuto per azzerare'"),
  'ja': ("'ベストタイムをすべて消去しますか？'", "'4つのレベルすべてが対象で、元に戻せません。'", "'消去'", "'キャンセル'",
         "'ベストタイムを消去しました。'", "'長押しでリセット'"),
}
for l, (q, info, yes, no, done, title) in T.items():
    add = f"resetQ: {q}, resetInfo: {info}, resetYes: {yes}, resetNo: {no}, resetDone: {done}, bestTitle: {title},\n      "
    head = f"\n    {l}: {{\n      "
    assert s.count(head) == 1, l
    i = s.index(head) + len(head)
    s = s[:i] + add + s[i:]

# Timer steht, solange die Abfrage offen ist
rep("|| !$('pause-screen').hidden) return; S.seconds++;", "|| !$('pause-screen').hidden || !$('reset').hidden) return; S.seconds++;")
# Tastatur geht nicht ins Raster, solange die Abfrage offen ist (Esc bricht ab)
rep("    if (!$('pause-screen').hidden) {",
    "    if (!$('reset').hidden) { if (e.key === 'Escape') closeReset(); return; }\n    if (!$('pause-screen').hidden) {")

# ---------- Logik ----------
rep("  // ---------- Wiring ----------", """  // ---------- Bestzeiten zurücksetzen ----------
  // Lange drücken (0,7 s) auf „Bestzeit“ öffnet die Abfrage; kurzes Tippen tut nichts.
  const resetEl = $('reset'), bestStat = $('best-stat');
  let holdTimer = null;
  const endHold = () => { clearTimeout(holdTimer); holdTimer = null; bestStat.classList.remove('holding'); };
  bestStat.addEventListener('pointerdown', e => {
    if (e.button > 0) return;
    endHold(); bestStat.classList.add('holding');
    holdTimer = setTimeout(() => { endHold(); openReset(); }, 700);
  });
  ['pointerup', 'pointerleave', 'pointercancel'].forEach(t => bestStat.addEventListener(t, endHold));
  bestStat.addEventListener('contextmenu', e => e.preventDefault());
  function openReset() { resetEl.hidden = false; replay(resetEl); $('reset-no').focus(); }
  function closeReset() { resetEl.hidden = true; resetEl.classList.remove('play'); }
  resetEl.addEventListener('click', closeReset);
  $('reset-no').addEventListener('click', e => { e.stopPropagation(); closeReset(); });
  $('reset-yes').addEventListener('click', e => {
    e.stopPropagation();
    try { localStorage.removeItem('sudoku-best'); } catch {}
    closeReset(); render(); toast(tr().resetDone);
  });

  // ---------- Wiring ----------""")

open(p, 'w', encoding='utf-8').write(s)
print('ok')
