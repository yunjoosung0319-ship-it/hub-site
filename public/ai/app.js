// 대상·판정 필터, 태그(q) 필터, 검색, 명령어 복사
(function () {
  var P = new URLSearchParams(location.search);
  var sel = { v: 'all', a: P.get('a') || 'all' };
  var tq = (P.get('q') || '').toLowerCase().trim();
  var list = document.getElementById('tlist');
  function apply() {
    if (!list) return;
    var shown = 0;
    list.querySelectorAll('li').forEach(function (li) {
      var ok = (sel.v === 'all' || li.dataset.v === sel.v) &&
               (sel.a === 'all' || (' ' + li.dataset.a + ' ').indexOf(' ' + sel.a + ' ') >= 0) &&
               (!tq || tq.split(/\s+/).every(function (w) { return li.dataset.k.indexOf(w) >= 0; }));
      li.hidden = !ok; if (ok) shown++;
    });
    var em = document.getElementById('tempty'); if (em) em.hidden = shown > 0;
    var qi = document.getElementById('qinfo');
    if (qi) {
      qi.hidden = !tq;
      if (tq) qi.innerHTML = '태그 <b>#' + esc(tq) + '</b> 도구 ' + shown + '개 · <a href="?">전체 보기</a>';
    }
  }
  function esc(s) { return s.replace(/[&<>"]/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]; }); }
  document.querySelectorAll('.chip').forEach(function (c) {
    var a = c.dataset.a;
    if (sel[a] !== undefined) c.classList.toggle('on', c.dataset.f === sel[a]);
    c.addEventListener('click', function () {
      sel[a] = c.dataset.f;
      document.querySelectorAll('.chip[data-a="' + a + '"]').forEach(function (x) { x.classList.toggle('on', x === c); });
      apply();
    });
  });
  apply();

  var q = document.getElementById('q'), res = document.getElementById('qres'), idx = null;
  function norm(s) { return (s || '').toLowerCase().replace(/\s+/g, ' '); }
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
    }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }).slice(0, 10);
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
