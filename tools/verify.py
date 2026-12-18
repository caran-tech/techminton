#!/usr/bin/env python3
"""로컬/라이브 페이지를 모바일·데스크톱으로 열어 렌더링·이미지·링크·콘솔 오류를 점검한다."""
import sys, json, re
from playwright.sync_api import sync_playwright

url = sys.argv[1]
out = sys.argv[2]
label = sys.argv[3] if len(sys.argv) > 3 else 'run'

viewports = {
    'desktop': {'width': 1280, 'height': 800},
    'mobile': {'width': 390, 'height': 844},
}

report = {'url': url, 'errors': [], 'console': [], 'failed_requests': [], 'views': {}}

with sync_playwright() as p:
    browser = p.chromium.launch()
    for name, vp in viewports.items():
        ctx = browser.new_context(viewport=vp, device_scale_factor=2 if name == 'mobile' else 1,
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
        # scroll through to trigger lazy images + reveals
        h = page.evaluate('document.body.scrollHeight')
        y = 0
        while y < h:
            page.evaluate(f'window.scrollTo(0,{y})')
            page.wait_for_timeout(180)
            y += 600
            h = page.evaluate('document.body.scrollHeight')
        page.evaluate('window.scrollTo(0,0)')
        page.wait_for_timeout(700)

        info = page.evaluate('''() => {
            const imgs = [...document.images].map(i => ({src: i.currentSrc || i.src, w: i.naturalWidth, h: i.naturalHeight, alt: i.alt}));
            const links = [...document.querySelectorAll('a[href]')].map(a => ({href: a.href, text: a.textContent.trim().slice(0,40)}));
            const foot = document.querySelector('.hero__foot');
            const cta = document.querySelector('.hero__cta');
            const rect = el => { if(!el) return null; const r = el.getBoundingClientRect(); return {w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top + window.scrollY), bottom: Math.round(r.bottom + window.scrollY)}; };
            return {
                title: document.title,
                desc: document.querySelector('meta[name=description]')?.content || '',
                robots: document.querySelector('meta[name=robots]')?.content || '',
                h1: [...document.querySelectorAll('h1')].map(e=>e.textContent.trim()),
                docHeight: document.body.scrollHeight,
                docWidth: document.documentElement.scrollWidth,
                viewportWidth: window.innerWidth,
                viewportHeight: window.innerHeight,
                horizontalOverflow: document.documentElement.scrollWidth - window.innerWidth,
                heroFoot: rect(foot), heroCta: rect(cta),
                videos: [...document.querySelectorAll('video')].map(v => ({
                    src: (v.currentSrc || v.src).split('/').pop(), paused: v.paused, muted: v.muted,
                    loop: v.loop, autoplay: v.autoplay, readyState: v.readyState,
                    duration: Math.round(v.duration * 10) / 10, currentTime: Math.round(v.currentTime * 100) / 100,
                    w: v.videoWidth, h: v.videoHeight, box: rect(v),
                })),
                imgTotal: imgs.length,
                imgBroken: imgs.filter(i => !i.w || !i.h),
                imgs, links,
                sections: [...document.querySelectorAll('section[id], main span[id]')].map(s=>s.id),
            };
        }''')

        # 자동 재생이 실제로 흘러가는지 1.4초 뒤 currentTime 으로 확인
        before = page.evaluate("[...document.querySelectorAll('video')].map(v=>v.currentTime)")
        page.wait_for_timeout(1400)
        after = page.evaluate("[...document.querySelectorAll('video')].map(v=>v.currentTime)")
        info['playback'] = [{'before': round(b, 2), 'after': round(a, 2), 'advanced': a > b or (a < b and b > 3)} for b, a in zip(before, after)]
        report['views'][name] = info
        report['console'].extend([dict(c, view=name) for c in console])

        page.screenshot(path=f'{out}/{label}-{name}-top.png')
        page.evaluate('window.scrollTo(0,0)')
        page.wait_for_timeout(300)
        page.screenshot(path=f'{out}/{label}-{name}-full.png', full_page=True)

        growth = page.query_selector('#growth')
        if growth:
            page.add_style_tag(content='.site-header,.skip-link,.quickbar{display:none !important}')
            growth.scroll_into_view_if_needed()
            page.wait_for_timeout(900)
            growth.screenshot(path=f'{out}/{label}-growth-{name}.png')

        ctx.close()
    browser.close()

with open(f'{out}/{label}-report.json', 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=1)

summary = {
    'url': url,
    'pageerrors': report['errors'],
    'consoleErrors': [c for c in report['console'] if c['type'] == 'error'],
    'failedRequests': report['failed_requests'],
}
for name, v in report['views'].items():
    summary[name] = {
        'viewport': f"{v['viewportWidth']}x{v['viewportHeight']}",
        'docWidth': v['docWidth'],
        'horizontalOverflow': v['horizontalOverflow'],
        'heroCtaBottom': (v['heroCta'] or {}).get('bottom'),
        'heroFootBottom': (v['heroFoot'] or {}).get('bottom'),
        'videos': [{k: vid[k] for k in ('src', 'paused', 'muted', 'loop', 'autoplay', 'readyState', 'duration', 'w', 'h')} for vid in v['videos']],
        'videoBoxes': [vid['box'] for vid in v['videos']],
        'playback': v.get('playback'),
        'brokenImages': len(v['imgBroken']),
        'images': v['imgTotal'],
    }
print(json.dumps(summary, ensure_ascii=False, indent=1))
