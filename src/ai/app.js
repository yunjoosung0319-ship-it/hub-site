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

// 전체 목록 (/ai/all/)
(function () {
  var list = document.getElementById('dlist'); if (!list) return;
  var q = document.getElementById('dq'), more = document.getElementById('dmore'), note = document.getElementById('dnote');
  var data = null, tab = 'o', limit = 60, noteO = note.innerHTML;
  function esc(s) { return String(s).replace(/[&<>"]/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]; }); }
  function fmt(n) { return n >= 100000 ? Math.round(n / 10000) + '만' : n >= 10000 ? (n / 10000).toFixed(1) + '만' : n.toLocaleString(); }
  function render() {
    var v = (q.value || '').toLowerCase().trim(), ws = v ? v.split(/\s+/) : [];
    var rows = (tab === 'o' ? data.o : data.c).filter(function (r) {
      var k = (r[0] + ' ' + r[1] + ' ' + (tab === 'o' ? r[2] : '')).toLowerCase();
      return ws.every(function (w) { return k.indexOf(w) >= 0; });
    });
    list.innerHTML = rows.slice(0, limit).map(function (r) {
      var slug = tab === 'o' ? r[5] : r[3], n = tab === 'o' ? r[4] : 0, url = tab === 'o' ? r[3] : r[2];
      return '<li><a href="' + (slug ? '/ai/tools/' + slug + '/' : esc(url)) + '"' + (slug ? '' : ' rel="noopener nofollow"') + '><b>' + esc(r[0]) + '</b>' +
        (slug ? '<span class="vd vd-rec">확인함</span>' : '') + (n ? '<span class="n">' + fmt(n) + '</span>' : '') + '<small>' + esc(r[1]) + '</small></a></li>';
    }).join('') || '<li class="qn">찾는 플러그인이 없어요.</li>';
    more.hidden = rows.length <= limit;
    more.textContent = '더 보기 (' + (rows.length - limit) + '개 남음)';
  }
  function load(cb) { if (data) return cb(); fetch('/ai/all.json').then(function (r) { return r.json(); }).then(function (d) { data = d; cb(); }); }
  q.addEventListener('input', function () { limit = 60; load(render); });
  more.addEventListener('click', function () { limit += 100; load(render); });
  document.querySelectorAll('.chip[data-d]').forEach(function (c) {
    c.addEventListener('click', function () {
      tab = c.dataset.d; limit = 60;
      document.querySelectorAll('.chip[data-d]').forEach(function (x) { x.classList.toggle('on', x === c); });
      note.innerHTML = tab === 'o' ? noteO : '커뮤니티 마켓 목록이에요. 이름 순이고 설치 수는 공개되지 않아요. <b>주성AI가 확인하지 않은 원문</b>이니 깔기 전에 꼭 직접 확인하세요.';
      load(render);
    });
  });
})();
