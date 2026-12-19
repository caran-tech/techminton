#!/usr/bin/env python3
"""태전테크민턴 홈페이지 렌더링 점검 (로컬/라이브 공용)

사용: python3 tools/verify.py <url> <screenshot_dir> <label>

- 데스크톱(1280×800) · 모바일(390×844) 렌더링, 콘솔/요청 오류, 가로 넘침
- robots meta(noindex, nofollow), robots.txt 차단 확인
- 무료 체험 ON/OFF 스위치: window.TM.setFreeTrial(false) 로 숨김 상태 검증 + 스크린샷
- 영상 자동 재생 · 이미지 로드 · 주요 버튼(href=tel:053-312-7747) 확인
"""
import sys, json
from playwright.sync_api import sync_playwright

url = sys.argv[1]
out = sys.argv[2]
label = sys.argv[3] if len(sys.argv) > 3 else 'run'

viewports = {
    'desktop': {'width': 1280, 'height': 800},
    'mobile': {'width': 390, 'height': 844},
    'mobile-sm': {'width': 360, 'height': 780},
}

report = {'url': url, 'errors': [], 'console': [], 'failed_requests': [], 'views': {}}

INFO_JS = r'''() => {
  const imgs = [...document.images].map(i => ({src: i.currentSrc || i.src, w: i.naturalWidth, h: i.naturalHeight, alt: i.alt}));
  const links = [...document.querySelectorAll('a[href]')].map(a => ({href: a.getAttribute('href'), text: a.textContent.trim().replace(/\s+/g,' ').slice(0,40)}));
  const visible = el => { if(!el) return false; const cs = getComputedStyle(el); if(cs.display==='none'||cs.visibility==='hidden'||cs.opacity==='0') return false; const r = el.getBoundingClientRect(); return r.width>0 && r.height>0; };
  const ft = [...document.querySelectorAll('[data-free-trial]:not(html)')].map(el => ({cls: el.className, text: el.textContent.trim().replace(/\s+/g,' ').slice(0,30), visible: visible(el), href: el.getAttribute('href')}));
  const rect = el => { if(!el) return null; const r = el.getBoundingClientRect(); return {w: Math.round(r.width), h: Math.round(r.height), l: Math.round(r.left), r: Math.round(r.right), top: Math.round(r.top + window.scrollY), bottom: Math.round(r.bottom + window.scrollY)}; };
  const header = document.querySelector('.header-inner');
  const brand = document.querySelector('.brand');
  const nav = document.querySelector('.nav__list');
  const actions = document.querySelector('.nav__actions');
  // 화면 밖으로 넘치는 보이는 요소 (헤더/quickbar 등 fixed 제외한 본문 기준)
  const over = [];
  const vw = window.innerWidth;
  document.querySelectorAll('main *, footer *').forEach(el => {
    if (!visible(el)) return;
    const r = el.getBoundingClientRect();
    if (r.width === 0) return;
    if (r.right > vw + 1 || r.left < -1) {
      // 가로 스크롤 컨테이너(compare) 안쪽은 제외
      if (el.closest('.compare')) return;
      over.push({tag: el.tagName, cls: (el.className||'').toString().slice(0,40), l: Math.round(r.left), r: Math.round(r.right)});
    }
  });
  const sections = [...document.querySelectorAll('main section[id]')].map(s => s.id);
  const compare = (() => {
    const box = document.querySelector('.compare');
    if (!box) return null;
    const table = box.querySelector('table');
    const thead = box.querySelector('thead');
    const rows = [...box.querySelectorAll('tbody tr')];
    const rowHeads = [...box.querySelectorAll('tbody th[scope=row]')];
    const cells = [...box.querySelectorAll('tbody td')];
    const labels = [...box.querySelectorAll('.compare__col')];
    const br = box.getBoundingClientRect();
    const firstCells = rows[0] ? [...rows[0].children].map(c => rect(c)) : [];
    return {
      box: rect(box), boxScrollW: box.scrollWidth, boxClientW: box.clientWidth,
      boxOverflowX: box.scrollWidth - box.clientWidth,
      table: rect(table), tableScrollW: table.scrollWidth, tableClientW: table.clientWidth,
      theadDisplay: thead ? getComputedStyle(thead).display : null,
      rowDisplay: rows[0] ? getComputedStyle(rows[0]).display : null,
      gridCols: rows[0] ? getComputedStyle(rows[0]).gridTemplateColumns : null,
      rows: rows.length,
      rowHeads: rowHeads.map(e => ({text: e.textContent.trim(), ...rect(e)})),
      firstRowCells: firstCells,
      twoColsSideBySide: firstCells.length >= 3 ? (Math.abs(firstCells[1].top - firstCells[2].top) < 2 && firstCells[2].l > firstCells[1].l) : null,
      labelTexts: labels.map(e => ({text: e.textContent, display: getComputedStyle(e).display})),
      cellTextOverflow: cells.filter(c => c.scrollWidth > c.clientWidth + 1 || c.scrollHeight > c.clientHeight + 1).length,
      cellsOutside: cells.filter(c => { const r = c.getBoundingClientRect(); return r.right > br.right + 1 || r.left < br.left - 1; }).length,
      bodyOverflow: document.body.scrollWidth - window.innerWidth,
    };
  })();
  return {
    compare,
    title: document.title,
    robots: document.querySelector('meta[name=robots]') ? document.querySelector('meta[name=robots]').content : '',
    h1: [...document.querySelectorAll('h1')].map(e => e.textContent.replace(/\s+/g,' ').trim()),
    docHeight: document.body.scrollHeight,
    horizontalOverflow: document.documentElement.scrollWidth - window.innerWidth,
    freeTrialAttr: document.documentElement.getAttribute('data-free-trial'),
    freeTrialVisible: ft.filter(x => x.visible).length,
    freeTrialTotal: ft.length,
    freeTrial: ft,
    heroCta: rect(document.querySelector('.hero__cta')),
    ctaBandBtns: rect(document.querySelector('.cta-band__btns')),
    quickbar: rect(document.querySelector('.quickbar')),
    quickbarButtons: [...document.querySelectorAll('.quickbar__btn')].map(b => ({text: b.textContent.trim(), ...rect(b), visible: visible(b)})),
    header: {inner: rect(header), brand: rect(brand), navList: rect(nav), actions: rect(actions),
             overflow: header ? header.scrollWidth - header.clientWidth : null,
             navRight: nav ? Math.round(nav.getBoundingClientRect().right) : null,
             actionsRight: actions ? Math.round(actions.getBoundingClientRect().right) : null},
    overflowEls: over.slice(0, 12),
    overflowCount: over.length,
    videos: [...document.querySelectorAll('video')].map(v => ({
      src: (v.currentSrc || v.src).split('/').pop(), paused: v.paused, muted: v.muted,
      loop: v.loop, autoplay: v.autoplay, readyState: v.readyState,
      duration: Math.round(v.duration * 10) / 10, w: v.videoWidth, h: v.videoHeight, box: rect(v),
    })),
    imgTotal: imgs.length,
    imgBroken: imgs.filter(i => !i.w || !i.h),
    sections,
    links,
    bodyText: document.body.innerText,
  };
}'''

with sync_playwright() as p:
    browser = p.chromium.launch()
    for name, vp in viewports.items():
        ctx = browser.new_context(
            viewport=vp, device_scale_factor=2 if name == 'mobile' else 1,
            is_mobile=(name == 'mobile'), has_touch=(name == 'mobile'),
            user_agent=('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 '
                        '(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1') if name == 'mobile' else None)
        page = ctx.new_page()
        console = []
        page.on('console', lambda m: console.append({'type': m.type, 'text': m.text}) if m.type in ('error', 'warning') else None)
        page.on('pageerror', lambda e: report['errors'].append(str(e)))
        page.on('requestfailed', lambda r: report['failed_requests'].append({'url': r.url, 'error': str(r.failure)}))
        page.on('response', lambda r: report['failed_requests'].append({'url': r.url, 'status': r.status}) if r.status >= 400 else None)

        page.goto(url, wait_until='networkidle', timeout=60000)
        page.wait_for_timeout(1200)
        h = page.evaluate('document.body.scrollHeight')
        y = 0
        while y < h:
            page.evaluate(f'window.scrollTo(0,{y})')
            page.wait_for_timeout(160)
            y += 600
            h = page.evaluate('document.body.scrollHeight')
        page.evaluate('window.scrollTo(0,0)')
        page.wait_for_timeout(600)

        info = page.evaluate(INFO_JS)

        before = page.evaluate("[...document.querySelectorAll('video')].map(v=>v.currentTime)")
        page.wait_for_timeout(1400)
        after = page.evaluate("[...document.querySelectorAll('video')].map(v=>v.currentTime)")
        info['playback'] = [{'before': round(b, 2), 'after': round(a, 2), 'advanced': a > b or (a < b and b > 3)} for b, a in zip(before, after)]

        # --- 무료 체험 ON 상태 스크린샷 ---
        page.evaluate('window.scrollTo(0,0)')
        page.wait_for_timeout(300)
        page.screenshot(path=f'{out}/{label}-{name}-top.png')
        page.screenshot(path=f'{out}/{label}-{name}-full.png', full_page=True)

        # 섹션별 스크린샷 (고정 헤더·퀵바·스킵링크는 화면 캡처에서 숨김)
        page.evaluate("document.querySelectorAll('.site-header,.skip-link,.quickbar').forEach(e=>e.style.visibility='hidden')")
        for sel, tag in (('#growth', 'growth'), ('#field', 'field'), ('#about', 'about'), ('#techminton', 'techminton'), ('#curriculum', 'curriculum'), ('#schedule', 'schedule'), ('#location', 'location')):
            el = page.query_selector(sel)
            if el:
                el.scroll_into_view_if_needed()
                page.wait_for_timeout(500)
                el.screenshot(path=f'{out}/{label}-{name}-{tag}.png')
        page.evaluate("document.querySelectorAll('.site-header,.skip-link,.quickbar').forEach(e=>e.style.visibility='')")

        # --- 무료 체험 OFF 스위치 검증 ---
        page.evaluate('window.scrollTo(0,0)')
        page.wait_for_timeout(200)
        page.evaluate('window.TM && window.TM.setFreeTrial(false)')
        page.wait_for_timeout(300)
        off = page.evaluate('''() => {
            const visible = el => { if(!el) return false; const cs = getComputedStyle(el); if(cs.display==='none'||cs.visibility==='hidden'||cs.opacity==='0') return false; const r = el.getBoundingClientRect(); return r.width>0 && r.height>0; };
            const ft = [...document.querySelectorAll('[data-free-trial]:not(html)')].map(el => visible(el));
            const qb = document.querySelector('.quickbar');
            const qbConsult = document.querySelector('.quickbar__btn--consult');
            const cta = document.querySelector('.cta-band__btns');
            const ctaPrimary = document.querySelector('.cta-band__btns .btn--primary');
            const heroCta = document.querySelector('.hero__cta');
            const heroPrimary = document.querySelector('.hero__cta .btn--primary');
            const r = el => { if(!el) return null; const x = el.getBoundingClientRect(); return {w: Math.round(x.width), h: Math.round(x.height)}; };
            return {
                attr: document.documentElement.getAttribute('data-free-trial'),
                visibleFreeTrial: ft.filter(Boolean).length,
                hiddenFreeTrial: ft.filter(x => !x).length,
                horizontalOverflow: document.documentElement.scrollWidth - window.innerWidth,
                quickbar: r(qb), quickbarConsult: r(qbConsult), qbConsultWidth: qbConsult && qb ? Math.round(qbConsult.getBoundingClientRect().width / qb.getBoundingClientRect().width * 100) : null,
                ctaBtns: r(cta), ctaPrimary: r(ctaPrimary),
                heroCta: r(heroCta), heroPrimary: r(heroPrimary),
                headerActionsVisible: [...document.querySelectorAll('.nav__actions .btn')].filter(visible).map(b => b.textContent.trim()),
            };
        }''')
        info['offState'] = off
        page.screenshot(path=f'{out}/{label}-off-{name}-top.png')
        el = page.query_selector('#location')
        if el:
            page.evaluate("document.querySelectorAll('.site-header,.skip-link,.quickbar').forEach(e=>e.style.visibility='hidden')")
            el.scroll_into_view_if_needed()
            page.wait_for_timeout(500)
            el.screenshot(path=f'{out}/{label}-off-{name}-location.png')
            page.evaluate("document.querySelectorAll('.site-header,.skip-link,.quickbar').forEach(e=>e.style.visibility='')")
        if name == 'mobile':
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            page.wait_for_timeout(400)
            page.screenshot(path=f'{out}/{label}-off-{name}-bottom.png')
        page.evaluate('window.TM && window.TM.setFreeTrial(true)')
        page.wait_for_timeout(100)

        report['views'][name] = info
        report['console'].extend([dict(c, view=name) for c in console])
        ctx.close()
    browser.close()

with open(f'{out}/{label}-report.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=1)

summary = {'url': url, 'pageerrors': report['errors'],
           'consoleErrors': [c for c in report['console'] if c['type'] == 'error'],
           'consoleWarnings': [c for c in report['console'] if c['type'] == 'warning'],
           'failedRequests': report['failed_requests']}
for name, v in report['views'].items():
    bt = v['bodyText']
    summary[name] = {
        'viewport': vp,
        'robots': v['robots'],
        'h1': v['h1'],
        'horizontalOverflow': v['horizontalOverflow'],
        'overflowCount': v['overflowCount'],
        'overflowEls': v['overflowEls'],
        'headerOverflow': v['header']['overflow'],
        'header': v['header'],
        'sections': v['sections'],
        'freeTrialAttr': v['freeTrialAttr'],
        'freeTrialVisible': v['freeTrialVisible'],
        'freeTrialTotal': v['freeTrialTotal'],
        'freeTrial': v['freeTrial'],
        'quickbarButtons': v['quickbarButtons'],
        'offState': v['offState'],
        'videos': [{k: vid[k] for k in ('src', 'paused', 'muted', 'loop', 'autoplay', 'readyState', 'duration', 'w', 'h')} for vid in v['videos']],
        'playback': v['playback'],
        'brokenImages': len(v['imgBroken']),
        'images': v['imgTotal'],
        'compare': v.get('compare'),
        'mustHave': {
            'address': '칠곡중앙대로 200' in bt,
            'phone': '053-312-7747' in bt,
            'blog': 'blog.naver.com/techmt' in bt,
            'part1': '17:30' in bt, 'part2': '19:00' in bt, 'part3': '20:30' in bt,
            'shuttle': '셔틀' in bt, 'no_public_student_info': '개인정보를 게시하지 않습니다' in bt,
        },
    }
print(json.dumps(summary, ensure_ascii=False, indent=1))
