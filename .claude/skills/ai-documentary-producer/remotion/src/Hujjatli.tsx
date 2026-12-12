import React, { useMemo } from 'react';
import { AbsoluteFill, Audio, interpolate, Sequence, useCurrentFrame, useVideoConfig } from 'remotion';
import { Donadorlik, Kartochkalar, ManbaBelgisi, Subtitr, Yorliq } from './komponentlar/Qoplamalar';
import { DiagrammaSahna, IqtibosSahna, SarlavhaSahna, StatistikaSahna, VaqtChizigiSahna } from './sahnalar/Infografika';
import { RasmSahna } from './sahnalar/RasmSahna';
import { XaritaSahna } from './sahnalar/XaritaSahna';
import { shriftlarniYukla } from './shriftlar';
import type { HujjatliProps, Otish, Sahna, Storyboard, Uslub, XaritaKamera } from './types';
import { aktiv, chiqish, clamp, progress, STANDART_USLUB } from './util';
import { davlatlargaKamera, useDunyo } from './xarita/geo';

shriftlarniYukla();

/** O'tish davomiyligi (soniya). 'kesim' — 0 (xaritadan xaritaga uzluksiz uchish uchun). */
const OTISH_DAVOMI: Record<Otish, number> = { kesim: 0, xira: 0.6, zoom: 0.5, whip: 0.4, chaqnash: 0.3, surish: 0.5 };

const otishUslubi = (otish: Otish, p: number, eni: number): React.CSSProperties => {
  // p: 0 -> 1 kirish progressi
  const e = chiqish(clamp(p));
  switch (otish) {
    case 'xira':
      return { opacity: e };
    case 'zoom':
      return { opacity: clamp(p * 2), transform: `scale(${1.25 - 0.25 * e})`, filter: `blur(${(1 - e) * 12}px)` };
    case 'whip':
      return { transform: `translateX(${(1 - e) * eni}px)`, filter: `blur(${(1 - e) * 30}px)` };
    case 'surish':
      return { transform: `translateY(${(1 - e) * 100}%)` };
    case 'chaqnash':
      return { opacity: clamp(p * 3) };
    default:
      return {};
  }
};

const SahnaKontent: React.FC<{
  sahna: Sahna;
  t: number;
  davom: number;
  asos: string;
  uslub: Uslub;
  kamera: XaritaKamera | null;
  oldingiKamera: XaritaKamera | null;
  props: HujjatliProps;
}> = ({ sahna, t, davom, asos, uslub, kamera, oldingiKamera, props }) => {
  const umumiy = { sahna, t, davom, asos, uslub };
  switch (sahna.turi) {
    case 'xarita':
      return kamera ? (
        <XaritaSahna sahna={sahna} t={t} davom={davom} kamera={kamera} oldingiKamera={oldingiKamera} plitkalar={props.plitkalar} />
      ) : null;
    case 'sarlavha':
      return <SarlavhaSahna {...umumiy} />;
    case 'vaqt_chizigi':
      return <VaqtChizigiSahna {...umumiy} />;
    case 'statistika':
      return <StatistikaSahna {...umumiy} />;
    case 'diagramma':
      return <DiagrammaSahna {...umumiy} />;
    case 'iqtibos':
      return <IqtibosSahna {...umumiy} />;
    case 'rasm':
    case 'video':
    default:
      return <RasmSahna sahna={sahna} t={t} davom={davom} asos={asos} />;
  }
};

export const Hujjatli: React.FC<HujjatliProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps, width: eni, height: boyi, durationInFrames } = useVideoConfig();
  const sb = props.storyboard as Storyboard;
  const asos = props.storyboardYoli.replace(/\/[^/]+$/, '');
  const uslub: Uslub = { ...STANDART_USLUB, subtitrUslubi: boyi > eni ? 'soz' : 'qator', ...(sb.uslub ?? {}) };
  const dunyo = useDunyo(sb.sahnalar.some((s) => s.turi === 'xarita'));

  // Xarita sahnalari kameralari: aniq berilgan yoki davlatlarga moslangan; ketma-ket sahnalar zanjirlanadi
  const kameralar = useMemo(() => {
    const k: (XaritaKamera | null)[] = [];
    const o: (XaritaKamera | null)[] = [];
    let oxirgi: XaritaKamera | null = null;
    sb.sahnalar.forEach((s) => {
      if (s.turi !== 'xarita') {
        k.push(null);
        o.push(null);
        // xarita bo'lmagan sahnadan keyin kamera yangidan "sho'ng'iydi"
        oxirgi = null;
        return;
      }
      const kam = s.xarita?.kamera ?? (dunyo ? davlatlargaKamera(s.xarita?.davlatlar ?? [], eni, boyi) : null) ?? { markaz: [64, 40], zoom: 3 };
      k.push(kam);
      o.push(s.xarita?.oldingi ?? oxirgi);
      oxirgi = kam;
    });
    return { k, o };
  }, [sb, dunyo, eni, boyi]);

  const sahnalar = sb.sahnalar;
  const vaqt = frame / fps;

  // Fon musiqasi: nutq paytida pasayadi (ducking)
  const nutq = sb.subtitr?.jumlalar ?? [];
  const musiqaAsos = sb.audio.musiqaBalandligi ?? 0.16;
  const musiqaNutq = sb.audio.musiqaNutqdaBalandligi ?? 0.07;
  const musiqaHajmi = (f: number) => {
    const t = f / fps;
    let yaqinlik = 0;
    for (const j of nutq) {
      const d = t < j.boshi ? j.boshi - t : t > j.oxiri ? t - j.oxiri : 0;
      yaqinlik = Math.max(yaqinlik, clamp(1 - d / 0.35));
    }
    const asosiy = musiqaAsos + (musiqaNutq - musiqaAsos) * yaqinlik;
    const kirish = interpolate(f, [0, fps * 1.5], [0, 1], { extrapolateRight: 'clamp' });
    const chiqishH = interpolate(f, [durationInFrames - fps * 2.5, durationInFrames], [1, 0], { extrapolateLeft: 'clamp' });
    return asosiy * kirish * chiqishH;
  };

  return (
    <AbsoluteFill style={{ background: '#000', fontFamily: 'Inter' }}>
      {sahnalar.map((s, i) => {
        const otish: Otish = s.otish ?? 'xira';
        const Tin = i === 0 ? 0 : OTISH_DAVOMI[otish];
        const keyingi = sahnalar[i + 1];
        const Tout = keyingi ? OTISH_DAVOMI[keyingi.otish ?? 'xira'] : 0;
        const bosh = s.boshi - Tin / 2;
        const oxir = s.oxiri + Tout / 2;
        const from = Math.max(0, Math.round(bosh * fps));
        const dur = Math.max(1, Math.round(oxir * fps) - from);
        const davom = s.oxiri - s.boshi;
        const t = vaqt - s.boshi;
        if (frame < from - 1 || frame > from + dur + 1) return null;
        const p = Tin > 0 ? (vaqt - bosh) / Tin : 1;
        const chaqnash = otish === 'chaqnash' ? Math.max(0, 1 - Math.abs(vaqt - s.boshi) / 0.18) : 0;
        return (
          <Sequence key={s.id} from={from} durationInFrames={dur} layout="none">
            <AbsoluteFill style={{ ...otishUslubi(otish, p, eni), zIndex: i }}>
              <SahnaKontent sahna={s} t={t} davom={davom} asos={asos} uslub={uslub}
                kamera={kameralar.k[i]} oldingiKamera={kameralar.o[i]} props={props} />
              {s.kartochkalar?.length ? <Kartochkalar kartalar={s.kartochkalar} t={t} davom={davom} asos={asos} /> : null}
              {s.yorliq ? <Yorliq matn={s.yorliq} t={t} davom={davom} uslub={uslub} /> : null}
              {s.manba && s.manba !== 'grafika' ? <ManbaBelgisi manba={s.manba} izoh={s.manbaIzoh} /> : null}
            </AbsoluteFill>
            {chaqnash > 0 ? <AbsoluteFill style={{ background: '#fff', opacity: chaqnash, zIndex: 999 }} /> : null}
            {(s.sfx ?? []).map((x, k) => (
              <Sequence key={k} from={Math.max(0, Math.round((s.boshi + x.vaqt) * fps) - from)} layout="none">
                <Audio src={aktiv(asos, x.fayl)} volume={x.balandlik ?? 0.5} />
              </Sequence>
            ))}
          </Sequence>
        );
      })}

      {uslub.donadorlik ? <Donadorlik kadr={frame} /> : null}
      {sb.subtitr?.yoqilgan ? <Subtitr jumlalar={sb.subtitr.jumlalar} vaqt={vaqt} uslub={uslub} /> : null}

      {sb.audio.diktor ? <Audio src={aktiv(asos, sb.audio.diktor)} volume={1} /> : null}
      {sb.audio.musiqa ? <Audio src={aktiv(asos, sb.audio.musiqa)} volume={musiqaHajmi} loop /> : null}
      {/* oxirgi soniyada qora ekranga silliq o'tish */}
      <AbsoluteFill style={{ background: '#000', opacity: progress(vaqt, 1, sb.meta.davomiylik - 0.6, sb.meta.davomiylik), pointerEvents: 'none' }} />
    </AbsoluteFill>
  );
};
