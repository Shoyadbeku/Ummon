# Renders the whole picture track in one pass: video clips (ffmpeg decode -> numpy grade/overlays)
# and motion graphics (PIL) -> single x264 encoder.  Usage: python3 build.py out.mp4 [t0 t1]
import sys, os, subprocess, json, math
import numpy as np
from PIL import Image, ImageDraw
from gfx import *
from scenes import *

YT = os.path.join(ROOT, 'yt')
END = 352.04

SRC = {
    '1E1t': ('1E1tRBwtb9I', (260, 70, 1150, 647), 'VIDEO: Knesset kanali / India Today Global (YouTube)'),
    '5RFF': ('5RFFo3fDhoY', (320, 20, 1280, 720), 'VIDEO: Reuters / NEWS9 Live (YouTube)'),
    'YbMW': ('YbMWBuC_AgE', (260, 45, 1387, 780), 'VIDEO: GPO / AFP — NewsX World (YouTube)'),
    'zDIp': ('zDIpm-3lo34', (60, 50, 1700, 956), 'VIDEO: France 24 English (YouTube)'),
    'zDIpR': ('zDIpm-3lo34', (420, 0, 1460, 821), 'VIDEO: France 24 English (YouTube)'),
    'DC_h': ('DC_hcg6yQ8A', (230, 0, 1460, 821), 'VIDEO: Al Jazeera English (YouTube)'),
    'bkTu': ('bkTudjmLx08', (230, 0, 1460, 821), 'VIDEO: Al Jazeera English (YouTube)'),
    'bn4U': ('bn4UK6g1XRw', (230, 0, 1460, 821), 'VIDEO: Al Jazeera English (YouTube)'),
    'UqCI': ('UqCIonznTW4', (40, 22, 1840, 1035), 'VIDEO: Associated Press (YouTube)'),
    'dksJ': ('dksJh9lcFQ0', (60, 34, 1800, 1013), 'VIDEO: Associated Press (YouTube)'),
    'dksJc': ('dksJh9lcFQ0', (200, 0, 1600, 900), 'VIDEO: Associated Press (YouTube)'),
    'WT2N': ('WT2NM3NXxmY', (200, 40, 1316, 740), 'VIDEO: Reuters / NewsX World (YouTube)'),
    'SQIw': ('SQIw2BMV960', (0, 0, 1600, 900), 'VIDEO: 7NEWS Australia (YouTube)'),
    '9WtZ': ('9WtZzNEC-ps', (300, 60, 1280, 720), 'VIDEO: Guardian News (YouTube)'),
}
PH = {
    'bennett': 'FOTO: Avi Ohayon (GPO) / Wikimedia Commons, CC BY-SA 3.0',
    'netanyahu': 'FOTO: Avi Ohayon (GPO) / Wikimedia Commons, CC BY-SA 3.0',
    'eisenkot': 'FOTO: Ronen Horesh / Wikimedia Commons, CC BY-SA 4.0',
    'lapid': 'FOTO: Alexander Khanin / Wikimedia Commons, CC BY-SA 4.0',
    'knesset': 'FOTO: Gary Todd / Wikimedia Commons, CC0',
    'plenum': 'FOTO: «Beit HaShalom» (he.wikipedia) / Wikimedia Commons',
    'bneibrak': 'FOTO: Nizzan Cohen / Wikimedia Commons, CC BY 4.0',
}
NAMES6 = ['Keren Terner', 'Liran Avisar Ben-Xorin', 'Mixal Negri', 'Eytan Ginzburg', 'Yonatan Shalev', 'Bruriya Naim Arman']

V = lambda src, ss, **kw: ('V', dict(src=src, ss=ss, **kw))
G = lambda fn: ('G', fn)

# (start_time, shot) -- each shot lasts until the next start.  Times follow the voice-over transcript.
SB = [
    (0.00, V('1E1t', 94.5, z=(1.10, 1.0))),
    (2.20, V('5RFF', 35.6, z=(1.0, 1.08))),
    (4.30, G(hook_title())),
    (8.50, V('5RFF', 75.6, lt=('NAFTALI BENNET', 'Isroilning sobiq bosh vaziri', 0.3))),
    (11.20, G(with_credit(faction_split(1.6), PH['bennett']))),
    (15.70, V('5RFF', 28.7)),
    (19.75, V('5RFF', 10.6, lt=('BINYAMIN NETANYAHU', 'Isroil Bosh vaziri', 0.3))),
    (23.10, V('1E1t', 18.5)),
    (26.00, G(rewind())),
    (28.70, V('UqCI', 18.5, kick='SAYLOV KUNI · 27-OKTABR')),
    (30.70, V('WT2N', 100.5)),
    (32.60, G(still('knesset.jpg', 1.0, 1.10, credit=PH['knesset'], lt=('KNESSET', 'Isroil parlamenti · 120 o‘rin', 0.3)))),
    (34.90, G(still('plenum.jpg', 1.05, 1.15, credit=PH['plenum']))),
    (36.60, G(hemicycle(dict(seats=0, line=2.1, nobody=3.9, likud=6.8, bloc=11.3, opp=14.8)))),
    (54.10, V('zDIpR', 117.3, lt=('GADI AYZENKOT', 'Muxolifat bloki yetakchisi, sobiq Bosh shtab boshlig‘i', 0.4))),
    (59.40, V('5RFF', 40.2, badge=('21 O‘RIN', '«YASHAR» — IKKINCHI O‘RINDA', 0.6))),
    (64.00, V('zDIp', 63.5, badge=('19 O‘RIN', 'ARAB PARTIYALARI', 0.3))),
    (67.00, V('DC_h', 12.5, lt=('ISAAK GERSOG', 'Isroil Prezidenti', 0.3))),
    (70.60, G(deadline(extra_t=3.2))),
    (77.60, V('5RFF', 186.1, lt=('NAFTALI BENNET', 'Jarayonning asosiy o‘yinchisi', 0.4))),
    (81.50, V('YbMW', 12.5, badge=('2021–2022', 'BOSH VAZIR BO‘LGAN', 0.3))),
    (85.30, G(with_credit(beyahad(), PH['bennett'] + ' · ' + PH['lapid'].replace('FOTO: ', '')))),
    (97.50, G(gap61())),
    (106.10, G(with_credit(three_paths([0.1, 3.6, 8.4, 12.6]), 'Kadrlar: France 24, AP · ' + PH['netanyahu']))),
    (120.70, G(with_credit(rotation(7.2, 4.1), 'Manba: Isroil 12-telekanali · ' + PH['eisenkot'].replace('FOTO: ', 'Foto: ')))),
    (129.90, V('5RFF', 45.2, kick='SESHANBA KECHQURUN: UCHRASHUV')),
    (132.10, G(with_credit(quote('BINYAMIN NETANYAHU', 'Isroil Bosh vaziri', 'Men birlikni taklif qildim. Katta yon berdim.', 'netanyahu.jpg'), PH['netanyahu']))),
    (136.20, V('5RFF', 80.1, kick='AYZENKOT TAKLIFNI RAD ETDI', headline=('«Birlik haqidagi quruq shiorlar»', 0.8))),
    (140.80, V('5RFF', 146.1, kick='2-DEKABR KECHQURUN · BENNET VIDEO BAYONOTI')),
    (145.10, V('zDIp', 18.5, lt=('YUSUF JABARIN', '«Birlashgan ro‘yxat» — arab partiyalari ittifoqi', 0.3))),
    (149.10, V('zDIp', 81.5)),
    (152.60, G(with_credit(quote('NAFTALI BENNET', 'video bayonot', 'Men hukumatni qo‘llab-quvvatlayman. Faqat Isroilni yomon ko‘radiganlarga tayanadigan hukumatni emas.', 'bennett.jpg', date='2-dekabr'), PH['bennett']))),
    (159.40, V('1E1t', 100.6)),
    (164.00, V('YbMW', 26.0)),
    (166.90, G(breaking('KUTILMAGAN BURILISH', 'Ertasi kuni ertalab', '3-DEKABR, PAYSHANBA'))),
    (170.80, V('bkTu', 15.8, kick='6 DEPUTATNING QO‘SHMA BAYONOTI')),
    (176.20, G(six_names(NAMES6, 1.25))),
    (184.10, V('zDIpR', 124.0, kick='AYZENKOT BILAN MUSTAQIL MUZOKARA')),
    (189.40, G(with_credit(quote('6 DEPUTAT', 'qo‘shma bayonot', 'Biz o‘zgarish istagan xalqning ovozi bilan saylandik.', 'bneibrak.jpg', fy=0.5, z=1.0, date='3-dekabr'), PH['bneibrak']))),
    (193.90, G(with_credit(faction_split(0.2, gray=True), PH['bennett']))),
    (198.90, G(still('lapid.jpg', 1.0, 1.12, fx=0.5, fy=0.35, credit=PH['lapid'], lt=('YAIR LAPID', '«Yesh Atid» partiyasi yetakchisi', 0.3)))),
    (203.10, G(still('plenum.jpg', 1.15, 1.05, credit=PH['plenum'], headline='Lapid: Netanyahu bilan hech qanday sharoitda bir hukumatda o‘tirmayman'))),
    (208.30, V('1E1t', 144.0, gray=True, headline=('Telekanallar: Bennet siyosatni tark etishi mumkin', 0.5))),
    (213.10, G(social_post('Naftali Bennet', 'Men qolaman.', 'Qisqa javob — ijtimoiy tarmoqda', msg_t=3.3))),
    (218.70, G(meaning([(0.3, '1', 'Birlik hukumati g‘oyasiga jiddiy zarba', 'Bu g‘oyaning eng kuchli tarafdori o‘z jamoasini yo‘qotdi'),
                         (7.9, '2', 'Ayzenkotning imkoniyati oshdi', 'Arab partiyalari betaraf qolsa, ishonch ovozini olishi mumkin')]))),
    (229.00, G(vote_bars(0.6, 6.5))),
    (237.90, G(rule_card(1.4))),
    (243.00, V('1E1t', 254.0, headline=('1–2 deputat fikrini o‘zgartirsa, hukumat qulashi mumkin', 0.6))),
    (248.70, V('9WtZ', 8.3, kick='28-FEVRAL, 2026 · TEHRON')),
    (251.50, V('9WtZ', 14.6)),
    (253.80, V('SQIw', 20.3)),
    (255.60, G(hormuz_map(0.0, 2.4))),
    (261.30, G(with_credit(strike_push(6.4), PH['netanyahu'] + ' · ' + PH['eisenkot'].replace('FOTO: ', '')))),
    (268.50, V('SQIw', 34.2, lt=('DONALD TRAMP', 'AQSh Prezidenti', 0.3))),
    (271.40, V('SQIw', 54.2, headline=('Barqaror hukumat tuzilmaguncha yangi zarbalardan tiyilishga chaqirdi', 0.2))),
    (274.20, V('bn4U', 40.5, kick='XORMUZ BO‘G‘OZI')),
    (277.60, V('SQIw', 83.5)),
    (279.60, V('SQIw', 91.0, kick='NEFT NARXLARI')),
    (282.00, G(title_card(['ENDI NIMA', 'BO‘LADI?'], big=140, flash=True))),
    (283.50, G(deadline(extra_t=2.8, title='MUDDAT: YAKSHANBA'))),
    (289.70, V('dksJ', 6.3, headline=('Asosiy masala: yeshiva talabalarining harbiy xizmatga chaqirilishi', 2.8))),
    (294.50, V('dksJc', 2.4)),
    (296.90, V('dksJ', 32.3)),
    (300.30, G(with_credit(quote('GADI AYZENKOT', 'tarafdorlariga xabar', 'O‘zgarish va islohotlar yo‘lda.', 'eisenkot.jpg', z=1.15), PH['eisenkot']))),
    (306.10, V('1E1t', 45.3, badge=('27 O‘RIN', 'LIKUD — ENG KATTA PARTIYA', 2.8))),
    (312.20, V('5RFF', 160.5, headline=('Netanyahuga qarshi uchta korrupsiya ishi bo‘yicha sud davom etmoqda', 0.3))),
    (315.40, V('WT2N', 75.3, kick='AGAR AYZENKOT UDDALAY OLMASA...')),
    (320.20, V('UqCI', 52.3, headline=('Tahlilchilar: yangi saylovlar zanjiri xavfi', 0.4))),
    (327.80, V('1E1t', 2.0, kick='BIR KUNDA SIYOSAT XARITASI O‘ZGARDI')),
    (330.70, V('YbMW', 21.0, gray=True)),
    (335.10, V('5RFF', 191.1, z=(1.0, 1.1))),
    (339.00, V('zDIpR', 120.2, z=(1.0, 1.08))),
    (343.50, G(with_credit(outro_question(6.5), PH['knesset']))),
]

_vig = None
def vignette(a):
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        _vig = np.clip(1.0 - 0.35 * (((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) ** 1.3, 0.6, 1)[..., None]
    return (a.astype(np.float32) * _vig).astype(np.uint8)


def read_clip(src, ss, dur, crop, gray=False):
    vid = os.path.join(YT, SRC[src][0] + '.mp4')
    x, y, w, h = crop
    n = int(round(dur * FPS)) + 2
    vf = (f'crop={w}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos,fps={FPS},'
          f'eq=contrast=1.06:saturation={0 if gray else 1.08}:gamma=0.98')
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', vid, '-frames:v', str(n), '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return fr


def video_shot(p, dur):
    crop = p.get('crop', SRC[p['src']][1])
    frames = read_clip(p['src'], p['ss'], dur, crop, p.get('gray', False))
    z0, z1 = p.get('z', (1.0, 1.05))
    credit = SRC[p['src']][2]
    n = int(round(dur * FPS))

    def fn(t, dur_):
        i = min(len(frames) - 1, int(t * FPS))
        im = Image.fromarray(vignette(frames[i]))
        z = z0 + (z1 - z0) * eio(t / dur_)
        if abs(z - 1) > 1e-3:
            im = cover(im, W, H, z, 0.5, 0.5)
        im = im.convert('RGBA')
        L = new_layer(); d = ImageDraw.Draw(L)
        oa = 1.0
        source_tag(d, credit, prog(t, 0.15, 0.3) * oa)
        if 'kick' in p: kicker(d, 90, 90, p['kick'], prog(t, 0.2, 0.35))
        if 'lt' in p:
            from scenes import _lower_third
            _lower_third(L, p['lt'][0], p['lt'][1], t - p['lt'][2])
        if 'headline' in p:
            from scenes import _headline
            _headline(L, p['headline'][0], t - p['headline'][1])
        if 'badge' in p:
            big, small, t0 = p['badge']; pb = prog(t, t0, 0.4)
            if pb > 0:
                fb, fs = F('black', 64), F('xb', 28)
                w = max(fb.getlength(big), fs.getlength(small)) + 64
                x = W - 90 - w * pb; y = 90
                d.rectangle((x, y, x + w, y + 150), fill=NAVY + (int(230 * pb),))
                d.rectangle((x, y, x + w, y + 10), fill=RED + (255,))
                text(d, (x + 32, y + 62), big, fb, WHITE, 'lm', pb)
                text(d, (x + 32, y + 118), small, fs, GOLD, 'lm', pb)
        im.alpha_composite(L)
        return im.convert('RGB')
    return fn, len(frames)


def main():
    out = sys.argv[1]
    t_lo = float(sys.argv[2]) if len(sys.argv) > 2 else 0
    t_hi = float(sys.argv[3]) if len(sys.argv) > 3 else END
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-tune', 'film', '-pix_fmt', 'yuv420p', '-g', '50', out],
                           stdin=subprocess.PIPE)
    starts = [s for s, _ in SB] + [END]
    total = int(round(END * FPS))
    log = []
    for k, (s, (kind, p)) in enumerate(SB):
        e = starts[k + 1]
        if e <= t_lo or s >= t_hi: continue
        f0, f1 = int(round(s * FPS)), int(round(e * FPS))
        dur = (f1 - f0) / FPS
        if kind == 'V':
            fn, nsrc = video_shot(p, dur)
            if nsrc < f1 - f0: print(f'WARN short source at {s}: {nsrc} < {f1-f0}', file=sys.stderr)
        else:
            fn = p
        for i in range(f1 - f0):
            gt = (f0 + i) / FPS
            if gt < t_lo or gt >= t_hi: continue
            enc.stdin.write(fn(i / FPS, dur).tobytes())
        log.append((s, e, kind, p if kind == 'V' else getattr(p, '__qualname__', '')))
        print(f'{s:7.2f}-{e:7.2f} {kind}', flush=True)
    enc.stdin.close(); enc.wait()


if __name__ == '__main__':
    main()
