"""Verstecktes Tageslimit: lange auf „Heute“ drücken schaltet „max. 3 Rätsel am Tag“ aus oder wieder ein.
Baut auf add_best_reset.py auf: dieselbe Abfrage wird für beide Aktionen benutzt.
Aufruf: python3 tools/add_unlimited.py <datei>  (ändert die Datei an Ort und Stelle)"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()

def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:70], s.count(old))
    s = s.replace(old, new)

# ---------- Markup: „Heute“ wird wie „Bestzeit“ lang drückbar ----------
rep('<div class="stat"><span class="label" data-t="today">Heute</span><b id="today">1 / 3</b></div>',
    '<div class="stat best-hold" id="today-stat"><span class="label" data-t="today">Heute</span><b id="today">1 / 3</b></div>')

# ---------- Texte ----------
T = {
  'de': ("'Tageslimit für heute aufheben?'", "'Dann kannst du heute beliebig viele Rätsel spielen. Ab morgen gilt wieder: drei am Tag.'", "'Aufheben'",
         "'Tageslimit wieder einschalten?'", "'Dann sind wieder höchstens drei Rätsel am Tag möglich.'", "'Einschalten'",
         "'Tageslimit für heute aufgehoben.'", "'Tageslimit wieder an.'"),
  'en': ("'Remove today’s limit?'", "'You can play as many puzzles as you like today. From tomorrow it’s three a day again.'", "'Remove'",
         "'Turn the daily limit back on?'", "'You’ll be back to at most three puzzles a day.'", "'Turn on'",
         "'Limit removed for today.'", "'Daily limit back on.'"),
  'it': ("'Togliere il limite per oggi?'", "'Oggi potrai giocare tutti i puzzle che vuoi. Da domani si torna a tre al giorno.'", "'Togli'",
         "'Riattivare il limite giornaliero?'", "'Tornerai a un massimo di tre puzzle al giorno.'", "'Riattiva'",
         "'Limite tolto per oggi.'", "'Limite giornaliero riattivato.'"),
  'ja': ("'今日だけ上限を解除しますか？'", "'今日は何問でも遊べます。明日からはまた1日3問です。'", "'解除'",
         "'1日の上限を戻しますか？'", "'また1日3問までになります。'", "'戻す'",
         "'今日の上限を解除しました。'", "'1日の上限を戻しました。'"),
}
for l, (oq, oi, oy, nq, ni, ny, od, nd) in T.items():
    add = (f"limitOffQ: {oq}, limitOffInfo: {oi}, limitOffYes: {oy},\n      "
           f"limitOnQ: {nq}, limitOnInfo: {ni}, limitOnYes: {ny}, limitOffDone: {od}, limitOnDone: {nd},\n      ")
    head = f"\n    {l}: {{\n      "
    assert s.count(head) == 1, l
    i = s.index(head) + len(head)
    s = s[:i] + add + s[i:]

# ---------- Limit ----------
rep("  const limitReached = () => daily().count >= LIMIT;",
    """  // Verstecktes Ausschalten des Tageslimits (lange auf „Heute“ drücken), gilt nur für den Tag, an dem es aktiviert wurde
  const unlimited = () => { try { return localStorage.getItem('brain-gym-unlimited') === today(); } catch { return false; } };
  const limitLabel = () => unlimited() ? '∞' : LIMIT;
  const limitReached = () => !unlimited() && daily().count >= LIMIT;""")
rep("  const puzzleNo = () => Math.min(Math.max(daily().count + (S && S.counted === false ? 1 : 0), 1), LIMIT);",
    "  const puzzleNo = () => { const n = Math.max(daily().count + (S && S.counted === false ? 1 : 0), 1); return unlimited() ? n : Math.min(n, LIMIT); };")
rep("    $('today').textContent = `${puzzleNo()} / ${LIMIT}`;", "    $('today').textContent = `${puzzleNo()} / ${limitLabel()}`;")
rep("tr().startInfo(puzzleNo(), LIMIT);", "tr().startInfo(puzzleNo(), limitLabel());")

# ---------- Abfrage für beide Aktionen ----------
old_block = s[s.index("  // ---------- Bestzeiten zurücksetzen ----------"):s.index("  // ---------- Wiring ----------")]
rep(old_block, """  // ---------- Versteckte Aktionen: lange drücken (0,7 s) -> Abfrage ----------
  // „Bestzeit“: alle Bestzeiten löschen. „Heute“: Tageslimit aus- bzw. wieder einschalten. Kurzes Tippen tut nichts.
  const resetEl = $('reset');
  let confirmAction = null;
  function longPress(el, fn) {
    let timer = null;
    const end = () => { clearTimeout(timer); timer = null; el.classList.remove('holding'); };
    el.addEventListener('pointerdown', e => {
      if (e.button > 0) return;
      end(); el.classList.add('holding');
      timer = setTimeout(() => { end(); fn(); }, 700);
    });
    ['pointerup', 'pointerleave', 'pointercancel'].forEach(t => el.addEventListener(t, end));
    el.addEventListener('contextmenu', e => e.preventDefault());
  }
  function ask(q, info, yes, action) {
    $('reset-q').textContent = q; $('reset-info').textContent = info; $('reset-yes').querySelector('b').textContent = yes;
    confirmAction = action;
    resetEl.hidden = false; replay(resetEl); $('reset-no').focus();
  }
  function closeReset() { resetEl.hidden = true; resetEl.classList.remove('play'); confirmAction = null; }
  resetEl.addEventListener('click', closeReset);
  $('reset-no').addEventListener('click', e => { e.stopPropagation(); closeReset(); });
  $('reset-yes').addEventListener('click', e => {
    e.stopPropagation();
    const action = confirmAction; closeReset(); if (action) action();
  });

  longPress($('best-stat'), () => { const T = tr(); ask(T.resetQ, T.resetInfo, T.resetYes, () => {
    try { localStorage.removeItem('sudoku-best'); } catch {}
    render(); toast(tr().resetDone);
  }); });

  longPress($('today-stat'), () => {
    const T = tr(), off = !unlimited();
    ask(off ? T.limitOffQ : T.limitOnQ, off ? T.limitOffInfo : T.limitOnInfo, off ? T.limitOffYes : T.limitOnYes, () => {
      try { if (off) localStorage.setItem('brain-gym-unlimited', today()); else localStorage.removeItem('brain-gym-unlimited'); } catch {}
      render(); updateStart(); toast(off ? tr().limitOffDone : tr().limitOnDone);
    });
  });

""")

open(p, 'w', encoding='utf-8').write(s)
print('ok')
