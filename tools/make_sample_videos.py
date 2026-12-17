#!/usr/bin/env python3
"""첫 화면 비교용 임시(샘플) 영상 생성.

assets/img/ 의 체육관·수업·경기 사진 2장씩에 느린 줌·패닝을 주고,
샘플임을 알리는 자막을 얹어 assets/video/badminton.mp4 / techminton.mp4 를 만든다.
실제 영상이 준비되면 같은 파일 이름으로 덮어쓰기만 하면 된다(경로 고정).

    python3 tools/make_sample_videos.py
"""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, 'assets', 'img')
OUT = os.path.join(ROOT, 'assets', 'video')
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'

W, H, FPS, SHOT = 1280, 720, 25, 4.0      # 샷당 4초, 0.8초 크로스페이드 → 총 7.2초
XFADE = 0.8


def zoompan(zoom, x, y):
    return (
        f'scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,'
        f'crop={W * 2}:{H * 2},'
        f"zoompan=z='{zoom}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS},setsar=1"
    )


def caption(text, size, y, color='white', alpha=None, shadow=True):
    esc = text.replace(':', r'\:').replace("'", r"\'")
    parts = [
        f"fontfile={FONT}",
        f"text='{esc}'",
        f'fontcolor={color}',
        f'fontsize={size}',
        f'x=(w-text_w)/2',
        f'y={y}',
    ]
    if shadow:
        parts += ['shadowcolor=black@0.55', 'shadowx=2', 'shadowy=2']
    if alpha:
        parts.append(f"alpha='{alpha}'")
    return 'drawtext=' + ':'.join(parts)


def build(name, img_a, img_b, title, subtitle, pan='right'):
    a = zoompan('1.04+0.0009*on', 'iw/2-(iw/zoom/2)+on*0.30', 'ih/2-(ih/zoom/2)')
    if pan == 'right':
        b = zoompan('1.16-0.0009*on', 'iw/2-(iw/zoom/2)-on*0.28', 'ih/2-(ih/zoom/2)')
    else:
        b = zoompan('1.04+0.0010*on', 'iw/2-(iw/zoom/2)', 'ih/2-(ih/zoom/2)-on*0.25')

    fade = 'if(lt(t,0.3),t/0.3,if(lt(t,2.0),1,max(0,(2.7-t)/0.6)))'

    graph = (
        f'[0:v]{a}[va];'
        f'[1:v]{b}[vb];'
        f'[va][vb]xfade=transition=fade:duration={XFADE}:offset={SHOT - XFADE}[v];'
        f'[v]drawbox=x=0:y=ih-96:w=iw:h=96:color=black@0.38:t=fill,'
        f"drawtext=fontfile={FONT}:text='샘플 영상  ·  실제 플레이 영상으로 교체 예정':fontcolor=white@0.92:fontsize=26:x=36:y=h-62,"
        f'{caption(title, 68, "h*0.34", alpha=fade)},'
        f'{caption(subtitle, 34, "h*0.34+96", alpha=fade, shadow=False)},'
        f'fade=t=in:st=0:d=0.35,fade=t=out:st={SHOT * 2 - XFADE - 0.45}:d=0.45,scale=in_range=full:out_range=tv,format=yuv420p'
    )

    cmd = [
        'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
        '-loop', '1', '-framerate', str(FPS), '-t', str(SHOT), '-i', os.path.join(IMG, img_a),
        '-loop', '1', '-framerate', str(FPS), '-t', str(SHOT), '-i', os.path.join(IMG, img_b),
        '-filter_complex', graph,
        '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
        '-crf', '30', '-preset', 'slow', '-movflags', '+faststart', '-an',
        os.path.join(OUT, name),
    ]
    subprocess.run(cmd, check=True)
    print('created', os.path.join('assets', 'video', name))


def main():
    os.makedirs(OUT, exist_ok=True)
    build('badminton.mp4', 'class-2.jpg', 'class-3.jpg',
          '일반 배드민턴', '성인 경기 1포인트', pan='right')
    build('techminton.mp4', 'class-7.jpg', 'class-10.jpg',
          '테크민턴', '학생 1포인트', pan='in')


if __name__ == '__main__':
    main()
