import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate} from 'remotion';
import {C, FONT_B, FONT_H, FONT_M} from './theme';
import {fr, prog} from './util';
import {At, Box, Chapter, Check, Chip, Counter, Cross, Icon, KText, ListRows, LowerThird, Slam, Stamp, Trefoil, useSpring} from './gfx/Prims';
import {GlowObject, Headline, IdCard, MapView, MoneyBars, NoteScene, QuestionList, Subscribe, CommentBubble, TheoryCard} from './gfx/Scenes';

const D = (s: number, e: number) => fr(e) - fr(s);

/** Yuqori chap: bo'lim yorlig'i + progress */
export const HUD: React.FC = () => {
  const frame = useCurrentFrame();
  const total = 629.52 * 30;
  const p = frame / total;
  return (
    <>
      <div style={{position: 'absolute', left: 50, top: 40, fontFamily: FONT_M, fontWeight: 500, fontSize: 24, letterSpacing: 8, color: 'rgba(255,255,255,.75)', display: 'flex', alignItems: 'center', gap: 14}}>
        <span style={{width: 14, height: 14, borderRadius: '50%', background: C.red, boxShadow: `0 0 14px ${C.red}`, opacity: frame % 40 < 28 ? 1 : 0.25, display: 'inline-block'}} />
        BRAZILIYA &middot; 1966
      </div>
      <div style={{position: 'absolute', left: 0, top: 0, height: 8, width: `${p * 100}%`, background: C.amber, boxShadow: `0 0 16px ${C.amber}`}} />
    </>
  );
};

export const Overlays: React.FC = () => {
  return (
    <AbsoluteFill>
      {/* ---- 1. HOOK ---- */}
      <At s={0} e={2.8}>
        <Slam text="1966" y={470} size={520} rot={0} dur={D(0, 2.8)} />
        <KText lines={["20-AVGUST"]} y={1130} size={120} color={C.amber} delay={10} dur={D(0, 2.8)} />
      </At>
      <At s={2.8} e={5.3}><MapView mode="intro" dur={D(2.8, 5.3)} /></At>
      <At s={5.52} e={8.8}>
        <Chip text="Vintem tepaligi" y={400} icon={<Icon name="pin" size={64} color={C.amber} />} dur={D(5.52, 8.8)} />
      </At>

      {/* ---- 2. JORJ ---- */}
      <At s={9.41} e={13.9}><LowerThird kicker="18 yoshli yigit" title="Jorj" y={420} /></At>
      <At s={13.92} e={17.4}><Chip text="Varrak butalar orasiga tushdi" y={420} size={50} icon={<Icon name="eye" size={60} />} dur={D(13.92, 17.4)} /></At>
      <At s={20.4} e={22.6}><Slam text="Birdan..." y={520} size={190} rot={-2} dur={D(20.4, 22.6)} /></At>

      {/* ---- 3. IKKI JASAD ---- */}
      <At s={23.05} e={26.7}>
        <Counter from={0} to={2} dur={14} y={380} size={420} color={C.amber} />
        <KText lines={['ikki erkak']} y={780} size={128} delay={8} dur={D(23.05, 26.7)} />
      </At>
      <At s={26.72} e={31.3}>
        <Chip text="Kostyum" y={420} icon={<Icon name="doc" size={60} />} dur={D(26.72, 31.3)} />
        <Chip text="Yomg'irpo'sh" y={560} delay={9} icon={<Icon name="sun" size={60} />} dur={D(26.72, 31.3) - 9} />
      </At>
      <At s={36.12} e={38.7}><Slam text="O'lik" y={520} size={330} color={C.red} rot={-4} dur={D(36.12, 38.7)} /></At>

      {/* ---- 4. NIQOBLAR ---- */}
      <At s={38.8} e={45.2}><KText lines={['Metall', 'niqoblar']} y={420} size={190} accent={[1]} dur={D(38.8, 45.2)} /></At>
      <At s={45.2} e={48}>
        <div style={{position: 'absolute', left: 140, top: 430, width: 800, height: 760, border: `6px solid ${C.ink}`, borderRadius: 24, background: 'rgba(8,10,14,0.88)', padding: 30, boxShadow: '0 30px 90px #000'}}>
          <div style={{fontFamily: FONT_M, fontWeight: 500, fontSize: 52, color: C.ink, letterSpacing: 4}}>82</div>
          <div style={{fontFamily: FONT_H, fontSize: 440, lineHeight: 0.9, textAlign: 'center', color: C.amber, textShadow: '0 0 60px rgba(255,178,36,.45)'}}>Pb</div>
          <div style={{fontFamily: FONT_M, fontWeight: 700, fontSize: 84, textAlign: 'center', color: C.ink, letterSpacing: 4}}>QO'RG'OSHIN</div>
        </div>
      </At>
      <At s={48} e={51.5}><Trefoil size={560} y={420} /><KText lines={['Radiatsiyadan', 'himoya?']} y={1030} size={110} delay={8} dur={D(48, 51.5)} /></At>
      <At s={51.94} e={58.5}>
        <Stamp text="Sirli yozuv" y={430} size={120} color={C.amber} rot={-4} dur={D(51.94, 58.5)} />
        <div style={{position: 'absolute', left: 150, right: 150, top: 700}}>
          {[0, 1, 2].map((i) => <div key={i} style={{height: 18, marginBottom: 26, width: `${[100, 84, 92][i] * prog(useCurrentFrame(), 14 + i * 14, 24)}%`, background: 'rgba(232,223,200,0.9)', transform: `rotate(${[-1, 0.6, -0.4][i]}deg)`, borderRadius: 4}} />)}
        </div>
      </At>

      {/* ---- 5. 60 YIL ---- */}
      <At s={58.98} e={62}>
        <Counter from={1966} to={2026} dur={50} y={380} size={330} format={(n) => String(n)} />
        <KText lines={['qariyb 60 yil']} y={760} size={112} color={C.amber} delay={34} dur={D(58.98, 62)} />
      </At>
      <At s={62.06} e={65.5}><KText lines={['Nima qilmoqchi', 'edi?']} y={470} size={150} accent={[1]} dur={D(62.06, 65.5)} /></At>
      <At s={65.5} e={69.4}><KText lines={["Nima", "o'ldirdi?"]} y={470} size={200} color={C.red} dur={D(65.5, 69.4)} /></At>
      <At s={69.4} e={77.4}><Chapter n="BRAZILIYA TARIXI" title="Qo'rg'oshin niqoblar ishi" y={430} dur={D(69.4, 77.4)} sub="Hal bo'lmagan jumboq" /></At>

      {/* ---- 6. POLITSIYA ---- */}
      <At s={77.4} e={82.8}><LowerThird kicker="Politsiya tepalikka yetib keldi" title="Niteroy, 1966" y={440} color={C.blue} /></At>
      <At s={82.82} e={99.7}>
        <ListRows rows={[{t: "Jarohat yo'q"}, {t: "Kurash izi yo'q"}, {t: "O'tlar ezilmagan"}, {t: 'Buyumlar sochilmagan'}]} y={430} delay={fr(85.64 - 82.82)} step={fr(1.1)} size={62} dur={D(82.82, 99.7)} />
      </At>
      <At s={93.54} e={99.7}><Chip text="Chalqancha yotgan" y={1020} icon={<Icon name="eye" size={60} />} dur={D(93.54, 99.7)} delay={0} /></At>
      <At s={99.7} e={104.7}>
        <Chip text="Bo'sh suv shishasi" y={430} icon={<Icon name="bottle" size={70} />} dur={D(99.7, 104.7)} />
        <Chip text="Ho'l sochiqlar" y={580} delay={14} icon={<Icon name="towel" size={70} />} dur={D(99.7, 104.7) - 14} />
      </At>

      {/* ---- 7. SHAXSLAR ---- */}
      <At s={106.78} e={115.3}>
        <IdCard name="Manuel Pereyra da Kruz" role="Elektronika mutaxassisi" meta="~30 yosh" y={400} side="l" dur={D(106.78, 115.3)} />
        <IdCard name="Migel Xose Viana" role="Elektronika mutaxassisi" meta="~30 yosh" y={780} delay={26} side="r" dur={D(106.78, 115.3) - 26} />
      </At>
      <At s={115.4} e={119.9}><MapView mode="campos" dur={D(115.4, 119.9)} /></At>
      <At s={120.04} e={125.5}>
        <Chip text="Televizor" y={430} icon={<Icon name="tv" size={64} />} dur={D(120.04, 125.5)} />
        <Chip text="Radio" y={580} delay={14} icon={<Icon name="radio" size={64} />} dur={D(120.04, 125.5) - 14} />
        <KText lines={['oddiy oilali otalar']} y={760} size={80} font={FONT_M} delay={30} dur={D(120.04, 125.5) - 30} />
      </At>
      <At s={126.1} e={131.7}><Slam text="Oilalar bilmasdi" y={470} size={150} rot={-2} dur={D(126.1, 131.7)} /></At>

      {/* ---- 8. YOZUV ---- */}
      <At s={131.7} e={157.4}><NoteScene dur={D(131.7, 157.4)} t0={131.7} /></At>
      <At s={157.45} e={169.8}>
        <KText lines={['Kapsulalar?']} y={330} size={140} stagger={0} dur={D(157.45, 169.8)} />
        <KText lines={["Ta'sir?"]} y={520} size={140} delay={fr(161.63 - 157.45)} dur={D(157.45, 169.8) - fr(161.63 - 157.45)} />
        <KText lines={['Signal?']} y={710} size={140} delay={fr(163.7 - 157.45)} color={C.blue} dur={D(157.45, 169.8) - fr(163.7 - 157.45)} />
        <KText lines={['Kimning signali?']} y={980} size={118} color={C.amber} delay={fr(165.06 - 157.45)} dur={D(157.45, 169.8) - fr(165.06 - 157.45)} />
      </At>

      {/* ---- 9. YO'L ---- */}
      <At s={169.82} e={173.9}><Chip text="So'nggi kunlar" y={430} icon={<Icon name="clock" size={64} />} dur={D(169.82, 173.9)} /></At>
      <At s={173.92} e={180.3}>
        <Counter from={1} to={17} dur={14} y={380} size={360} suffix="" />
        <KText lines={['avgust', 'ertalab']} y={780} size={130} delay={12} accent={[0]} dur={D(173.92, 180.3)} />
      </At>
      <At s={180.36} e={187.4}><Chip text="San-Paulu: mashina va uskuna" y={430} size={48} icon={<Icon name="bus" size={64} />} dur={D(180.36, 187.4)} /></At>
      <At s={187.46} e={191.7}><Chip text="Katta miqdorda naqd pul" y={430} icon={<Icon name="cash" size={64} />} dur={D(187.46, 191.7)} /></At>
      <At s={191.76} e={196.88}><MapView mode="route" dur={D(191.76, 196.88)} /></At>

      {/* ---- 10. DO'KON ---- */}
      <At s={196.88} e={201.1}><Counter from={0} to={2} dur={12} y={380} size={360} color={C.amber} /><KText lines={["yomg'irpo'sh"]} y={740} size={116} delay={8} dur={D(196.88, 201.1)} /></At>
      <At s={201.1} e={205.7}>
        <div style={{position: 'absolute', left: 0, right: 0, top: 420, display: 'flex', justifyContent: 'center'}}><Icon name="sun" size={300} color={C.amber} /></div>
        <KText lines={['Havo ochiq', "Yomg'ir kutilmagan"]} y={800} size={96} font={FONT_M} accent={[0]} delay={8} dur={D(201.1, 205.7)} />
      </At>
      <At s={205.74} e={209.5}><Chip text="Bir shisha suv" y={430} icon={<Icon name="bottle" size={64} />} dur={D(205.74, 209.5)} /></At>
      <At s={209.5} e={214.3}><LowerThird kicker="Politsiyaga guvohlik" title="Sotuvchi ayol" y={430} color={C.blue} /></At>
      <At s={214.32} e={216.4}><Slam text="Asabiy" y={450} size={250} color={C.amber} rot={-3} dur={D(214.32, 216.4)} /></At>
      <At s={216.42} e={220}><Chip text="Tez-tez soatiga qaragan" y={450} icon={<Icon name="watch" size={64} />} dur={D(216.42, 220)} /></At>
      <At s={225.3} e={233.4}><LowerThird kicker="Oxirgi guvoh" title="Tirik ko'rgan oxirgi odam" y={440} /></At>

      {/* ---- 11. OTOPSIYA ---- */}
      <At s={236.12} e={243.5}><Chapter n="SABAB?" title="Qanday o'lishgan" y={420} dur={D(236.12, 243.5)} /></At>
      <At s={243.58} e={248.6}><Chip text="Tropik issiq, jasadlar buzilgan" y={430} size={48} icon={<Icon name="sun" size={60} />} dur={D(243.58, 248.6)} /></At>
      <At s={248.58} e={256.7}>
        <ListRows rows={[{t: 'Zahar topilmadi'}, {t: 'Yurak xuruji emas'}, {t: 'Jarohat yo\'q'}]} y={430} delay={fr(0.3)} step={fr(1.6)} size={64} dur={D(248.58, 256.7)} />
      </At>
      <At s={256.8} e={263.9}><Stamp text="To'liq tekshirilmagan" y={470} size={78} color={C.amber} rot={-6} dur={D(256.8, 263.9)} /><KText lines={['Laboratoriyada', 'xodim yetishmagan']} y={830} size={84} font={FONT_M} delay={20} dur={D(256.8, 263.9) - 20} /></At>
      <At s={263.94} e={268.7}>
        <div style={{position: 'absolute', left: 80, right: 80, top: 430, background: C.paper, padding: '36px 40px', borderRadius: 6, boxShadow: '0 40px 90px #000', transform: 'rotate(-1.5deg)'}}>
          <div style={{fontFamily: FONT_M, fontWeight: 500, fontSize: 34, letterSpacing: 8, color: '#8a2a2a'}}>O'LIM GUVOHNOMASI</div>
          <div style={{fontFamily: FONT_H, fontSize: 104, lineHeight: 1.05, color: '#111', textTransform: 'uppercase', marginTop: 14}}>{"Bo'g'ilib, yurak to'xtashi".slice(0, Math.floor(prog(useCurrentFrame(), 6, 45) * 26))}</div>
        </div>
      </At>
      <At s={268.66} e={277}><MoneyBars dur={D(268.66, 277)} /></At>
      <At s={277.06} e={284.5}>
        <KText lines={['Qolgani', 'qayerga ketdi?']} y={430} size={140} accent={[1]} dur={D(277.06, 280.5)} />
      </At>
      <At s={280.52} e={284.5}>
        <ListRows rows={[{t: 'Soatlari tegilmagan', ok: true}, {t: 'Qimmatbaho buyumlar butun', ok: true}]} y={430} step={fr(1.3)} size={52} dur={D(280.52, 284.5)} />
      </At>

      {/* ---- 12. SPIRITIZM ---- */}
      <At s={290.9} e={301.8}><Chapter n="YANGI MA'LUMOT" title="Spiritizm" y={430} dur={D(290.9, 301.8)} sub="Ilm-fan + ruhlar dunyosi" /></At>
      <At s={301.94} e={307.6}><Chip text="O'zga sayyoraliklar bilan aloqa" y={430} size={48} icon={<Icon name="eye" size={64} />} dur={D(301.94, 307.6)} /></At>
      <At s={307.62} e={314.7}><Chip text="Osmondan signal qabul qiluvchi qurilmalar" y={430} size={44} icon={<Icon name="radio" size={64} />} dur={D(307.62, 314.7)} /></At>
      <At s={314.79} e={321.1}><Chip text="Dengiz bo'yida tajriba" y={430} icon={<Icon name="wave" size={64} />} dur={D(314.79, 321.1)} /></At>
      <At s={321.11} e={326.2}><KText lines={['Portlash.', "Osmonda yorug'lik."]} y={440} size={118} accent={[1]} dur={D(321.11, 326.2)} /></At>

      {/* ---- 13. GRASINDA ---- */}
      <At s={326.17} e={330.8}><Slam text="Eng dahshatli qism" y={500} size={150} color={C.red} rot={-2} dur={D(326.17, 330.8)} /></At>
      <At s={330.83} e={342.9}>
        <LowerThird kicker="17-avgust, kechqurun" title="Grasinda va bolalari" y={420} color={C.blue} />
      </At>
      <At s={345.86} e={360.8}><GlowObject dur={D(345.86, 360.8)} /></At>
      <At s={360.78} e={366}><Chip text="Politsiyaga xabar berildi" y={430} icon={<Icon name="doc" size={64} />} dur={D(360.78, 366)} /></At>

      {/* ---- 14. GAZETALAR ---- */}
      <At s={365.54} e={378.5}><KText lines={["Boshqalar ham", "ko'rgan..."]} y={430} size={120} accent={[1]} dur={D(365.54, 378.5)} /></At>
      <At s={378.56} e={391.6}><Headline dur={D(378.56, 391.6)} /></At>

      {/* ---- 15-16. NIQOB / SHUBHA ---- */}
      <At s={392.06} e={397.5}><KText lines={['Radiatsiyadan', 'himoya?']} y={330} size={120} accent={[1]} dur={D(392.06, 397.5)} /></At>
      <At s={397.52} e={409.7}><Chapter n="SHUBHA" title="Yerdagi tushuntirishlar" y={430} dur={D(397.52, 409.7)} /></At>

      {/* ---- 17. NAZARIYALAR ---- */}
      <At s={409.72} e={431}><TheoryCard n={1} title="Marosim" sub="Dori miqdori xato bo'lgan" icon="pill" dur={D(409.72, 431)} /></At>
      <At s={431.02} e={439}>
        <ListRows rows={[{t: 'Pullar qayerda?'}, {t: 'Kapsulalar qutisi?'}]} y={430} delay={fr(1.8)} step={fr(2.6)} size={66} dur={D(431.02, 439)} />
      </At>
      <At s={439.1} e={461}><TheoryCard n={2} title="Jinoyat" sub="Yolg'onchi va zaharli kapsulalar" icon="skull" color={C.red} dur={D(439.1, 461)} /></At>
      <At s={465.8} e={469.7}><Stamp text="Dalil topilmadi" y={470} size={92} color={C.amber} rot={-5} dur={D(465.8, 469.7)} /></At>
      <At s={469.76} e={490.7}><TheoryCard n={3} title="Maxfiy uskuna" sub="Harbiy hukumat davri" icon="radio" color={C.blue} dur={D(469.76, 490.7)} /></At>

      {/* ---- 18. SAVOLLAR ---- */}
      <At s={495.4} e={517.5}><QuestionList dur={D(495.4, 517.5)} t0={495.4} /></At>

      {/* ---- 19. QAYTA OCHILDI ---- */}
      <At s={517.56} e={525.8}><Chip text="Ish bir necha marta qayta ochildi" y={430} size={46} icon={<Icon name="doc" size={64} />} dur={D(517.56, 525.8)} /></At>
      <At s={521.16} e={525.8}><Chip text="Jasadlar qabrdan chiqarildi" y={590} size={48} icon={<Icon name="skull" size={64} />} dur={D(521.16, 525.8)} /></At>
      <At s={525.86} e={534.4}><KText lines={['Vaqt o\'tdi.', 'Dalillar kamaydi.']} y={430} size={118} accent={[1]} dur={D(525.86, 534.4)} /></At>
      <At s={539.3} e={544}><Chip text="Kechasi u yerga chiqmaydilar" y={430} size={46} icon={<Icon name="eye" size={64} />} dur={D(539.3, 544)} /></At>

      {/* ---- 20. TASAVVUR QILING ---- */}
      <At s={544.12} e={552.5}><KText lines={['Tasavvur', 'qiling...']} y={430} size={190} accent={[1]} dur={D(544.12, 552.5)} /></At>
      <At s={552.58} e={562.4}><KText lines={['Qo\'lda yasalgan', 'qo\'rg\'oshin niqoblar']} y={430} size={104} accent={[1]} dur={D(552.58, 562.4)} /></At>
      <At s={562.4} e={572.5}><KText lines={['Ular nimanidir', 'kutishdi']} y={430} size={130} accent={[1]} dur={D(562.4, 572.5)} /></At>

      {/* ---- 21. XULOSA ---- */}
      <At s={572.52} e={585.1}><KText lines={["Noma'lumga", 'qiziqish']} y={400} size={170} accent={[1]} dur={D(572.52, 585.1)} /></At>
      <At s={585.14} e={595.4}><KText lines={['Javob', 'qimmatga', 'tushadi']} y={380} size={170} accent={[2]} dur={D(585.14, 595.4)} /></At>

      {/* ---- 22. CTA ---- */}
      <At s={595.48} e={604.9}><KText lines={['Siz-chi,', "qanday o'ylaysiz?"]} y={420} size={150} accent={[1]} dur={D(595.48, 604.9)} /></At>
      <At s={604.9} e={610.3}><CommentBubble dur={D(604.9, 610.3)} /></At>
      <At s={610.38} e={620.5}><Subscribe dur={D(610.38, 620.5)} /></At>
      <At s={620.54} e={626.3}><KText lines={['Keyingi video:', 'yanada tushunarsiz sir']} y={430} size={96} font={FONT_M} accent={[1]} dur={D(620.54, 626.3)} /></At>
      <At s={626.36} e={629.52}><Slam text="Yana uchrashguncha" y={500} size={120} rot={0} /></At>
    </AbsoluteFill>
  );
};
