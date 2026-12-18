/* 태전테크민턴 홈페이지 — main.js
   외부 라이브러리 없이 동작합니다. */
(function () {
  'use strict';

  var header = document.getElementById('siteHeader');
  var nav = document.getElementById('primaryNav');
  var menuBtn = document.getElementById('menuBtn');
  var toast = document.getElementById('toast');
  var toastTimer = null;

  /* ---------- header state ---------- */
  function onScroll() {
    if (window.scrollY > 12) header.classList.add('is-scrolled');
    else header.classList.remove('is-scrolled');
  }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* ---------- mobile menu ---------- */
  function closeMenu() {
    nav.classList.remove('is-open');
    menuBtn.setAttribute('aria-expanded', 'false');
    menuBtn.setAttribute('aria-label', '메뉴 열기');
  }
  function openMenu() {
    nav.classList.add('is-open');
    menuBtn.setAttribute('aria-expanded', 'true');
    menuBtn.setAttribute('aria-label', '메뉴 닫기');
  }
  if (menuBtn) {
    menuBtn.addEventListener('click', function () {
      if (nav.classList.contains('is-open')) closeMenu();
      else openMenu();
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) closeMenu();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeMenu();
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 920) closeMenu();
    });
  }

  /* ---------- in-page anchors (헤더 높이 보정 + 이미지 로드 후 위치 재보정) ---------- */
  function headerOffset() {
    return (header ? header.offsetHeight : 64) + 10;
  }
  function alignTo(el, smooth) {
    var top = el.getBoundingClientRect().top + window.scrollY - headerOffset();
    window.scrollTo({ top: Math.max(0, top), behavior: smooth ? 'smooth' : 'auto' });
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (!a) return;
    var id = a.getAttribute('href').slice(1);
    var el = id ? document.getElementById(id) : null;
    if (!el) return;
    e.preventDefault();
    closeMenu();
    alignTo(el, true);
    if (history.replaceState) history.replaceState(null, '', '#' + id);
    // lazy 이미지·폰트 로드로 문서 높이가 늘어나면 위치를 한 번 더 맞춘다
    var tries = 0;
    var fix = setInterval(function () {
      tries++;
      var delta = el.getBoundingClientRect().top - headerOffset();
      if (Math.abs(delta) > 8) window.scrollBy(0, delta);
      if (tries >= 8) clearInterval(fix);
    }, 220);
    setTimeout(function () { clearInterval(fix); }, 2400);
  });

  /* ---------- active nav link ---------- */
  var links = Array.prototype.slice.call(document.querySelectorAll('.nav__link'));
  var sections = links
    .map(function (a) { return document.querySelector(a.getAttribute('href')); })
    .filter(Boolean);

  if ('IntersectionObserver' in window && sections.length) {
    var seen = {};
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        seen[en.target.id] = en.isIntersecting ? en.intersectionRatio : 0;
      });
      var bestId = null, best = 0;
      Object.keys(seen).forEach(function (id) {
        if (seen[id] > best) { best = seen[id]; bestId = id; }
      });
      links.forEach(function (a) {
        var on = bestId && a.getAttribute('href') === '#' + bestId;
        a.classList.toggle('is-active', !!on);
      });
    }, { rootMargin: '-45% 0px -45% 0px', threshold: [0, 0.2, 0.6, 1] });
    sections.forEach(function (s) { spy.observe(s); });
  }

  /* ---------- reveal on scroll ---------- */
  var revealEls = Array.prototype.slice.call(document.querySelectorAll('.reveal'));
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!('IntersectionObserver' in window) || reduce) {
    revealEls.forEach(function (el) { el.classList.add('is-in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('is-in');
          io.unobserve(en.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    revealEls.forEach(function (el, i) {
      el.style.transitionDelay = Math.min(i % 4, 3) * 60 + 'ms';
      io.observe(el);
    });
  }

  /* ---------- copy address ---------- */
  function showToast(msg) {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('is-on'); }, 2200);
  }

  var copyBtn = document.getElementById('copyAddr');
  if (copyBtn) {
    copyBtn.addEventListener('click', function () {
      var text = copyBtn.getAttribute('data-address') || '';
      var done = function () { showToast('주소를 복사했습니다'); };
      var fail = function () { showToast('주소: ' + text); };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done).catch(function () { legacyCopy(text) ? done() : fail(); });
      } else {
        legacyCopy(text) ? done() : fail();
      }
    });
  }
  function legacyCopy(text) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '-1000px';
      document.body.appendChild(ta);
      ta.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (e) { return false; }
  }

  /* ---------- 영상(첫 화면 비교 · 성장 변화): 소리 켜기/끄기 ---------- */
  var pageVideos = Array.prototype.slice.call(document.querySelectorAll('.cmp__video, .growth__video'));
  var muteBtns = Array.prototype.slice.call(document.querySelectorAll('[data-video-mute]'));

  function syncMuteUI() {
    muteBtns.forEach(function (btn) {
      var frame = btn.closest('.cmp__frame, .growth__frame');
      var v = frame ? frame.querySelector('video') : null;
      if (!v) return;
      var sound = !v.muted;
      btn.classList.toggle('is-on', sound);
      btn.setAttribute('aria-pressed', sound ? 'true' : 'false');
      btn.setAttribute('aria-label', sound ? '소리 끄기' : '소리 켜기');
      btn.setAttribute('title', sound ? '소리 끄기' : '소리 켜기');
    });
  }

  muteBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var frame = btn.closest('.cmp__frame, .growth__frame');
      var v = frame ? frame.querySelector('video') : null;
      if (!v) return;
      var wantSound = v.muted;            // 꺼져 있으면 소리를 켠다
      pageVideos.forEach(function (other) { other.muted = true; });  // 한 번에 하나만 소리
      v.muted = !wantSound;
      if (wantSound) {
        v.volume = 1;
        var pl = v.play();
        if (pl && pl.catch) pl.catch(function () {});
      }
      syncMuteUI();
    });
  });

  // 자동 재생이 막힌 환경에서는 사용자가 화면을 만질 때 한 번 더 시도한다
  function kickPlay() {
    pageVideos.forEach(function (v) {
      if (v.paused) { var pl = v.play(); if (pl && pl.catch) pl.catch(function () {}); }
    });
  }
  window.addEventListener('load', kickPlay);
  document.addEventListener('touchstart', kickPlay, { once: true, passive: true });

  /* ---------- year ---------- */
  var year = document.getElementById('year');
  if (year) year.textContent = String(new Date().getFullYear());
})();
