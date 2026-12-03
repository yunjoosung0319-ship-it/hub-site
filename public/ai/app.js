// 판정·분야 필터, 검색, 명령어 복사
(function () {
  var sel = { v: 'all', c: 'all' };
  var list = document.getElementById('tlist');
  function apply() {
    if (!list) return;
    var shown = 0;
    list.querySelectorAll('li').forEach(function (li) {
      var ok = (sel.v === 'all' || li.dataset.v === sel.v) && (sel.c === 'all' || li.dataset.c === sel.c);
      li.hidden = !ok; if (ok) shown++;
    });
    var em = document.getElementById('tempty'); if (em) em.hidden = shown > 0;
  }
  document.querySelectorAll('.chip').forEach(function (c) {
    c.addEventListener('click', function () {
      var a = c.dataset.a; sel[a] = c.dataset.f;
      document.querySelectorAll('.chip[data-a="' + a + '"]').forEach(function (x) { x.classList.toggle('on', x === c); });
      apply();
    });
  });

  var q = document.getElementById('q'), res = document.getElementById('qres'), idx = null;
  function norm(s) { return (s || '').toLowerCase().replace(/\s+/g, ' '); }
  function esc(s) { return s.replace(/[&<>"]/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]; }); }
  function run() {
    var v = norm(q.value).trim();
    if (!v) { res.hidden = true; res.innerHTML = ''; return; }
    var words = v.split(' ');
    var hits = idx.map(function (it) {
      var name = norm(it.n), body = norm(it.k + ' ' + it.d), score = 0;
      for (var i = 0; i < words.length; i++) {
        var w = words[i];
        if (name.indexOf(w) >= 0) score += 3; else if (body.indexOf(w) >= 0) score += 1; else return null;
      }
      return { it: it, s: score };
    }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }).slice(0, 8);
    res.innerHTML = hits.length ? hits.map(function (h) {
      return '<li><a href="' + h.it.u + '"><b><span class="qt">' + esc(h.it.t) + '</span>' + esc(h.it.n) + '</b><small>' + esc(h.it.d) + '</small></a></li>';
    }).join('') : '<li class="qn">찾는 결과가 없어요. 다른 말로 검색해 보세요.</li>';
    res.hidden = false;
  }
  if (q && res) {
    q.addEventListener('input', function () {
      if (idx) return run();
      fetch('/ai/search.json').then(function (r) { return r.json(); }).then(function (d) { idx = d; run(); }).catch(function () {});
    });
    q.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter') { var a = res.querySelector('a'); if (a) location.href = a.href; }
      if (ev.key === 'Escape') { q.value = ''; run(); }
    });
  }

  document.querySelectorAll('.copy').forEach(function (b) {
    b.addEventListener('click', function () {
      var t = b.parentNode.querySelector('code').textContent;
      var done = function () { b.textContent = '복사됨'; setTimeout(function () { b.textContent = '복사'; }, 1400); };
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(done, function () {});
    });
  });
})();
