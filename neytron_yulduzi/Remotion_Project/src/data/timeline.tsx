import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Footage, Kicker, LowerThird, Photo, C} from '../components/core';
import * as G from '../scenes/graphics';

/**
 * Storyboard. Each scene is anchored to the audio timestamps (seconds) of the sentence it illustrates.
 * `media` lists the third-party sources visible in the scene (used for reports and credits).
 */
export type Scene = {
  s: number;
  e: number;
  name: string;
  media?: string[];
  sfx?: {at: number; file: string; vol?: number}[];
  render: (dur: number, at: number) => React.ReactNode;
};

const Split: React.FC<{left: React.ReactNode; right: React.ReactNode; caption?: React.ReactNode}> = ({left, right, caption}) => (
  <AbsoluteFill style={{background: '#000'}}>
    <div style={{position: 'absolute', left: 0, top: 0, width: 956, height: 1080, overflow: 'hidden'}}>{left}</div>
    <div style={{position: 'absolute', left: 964, top: 0, width: 956, height: 1080, overflow: 'hidden'}}>{right}</div>
    <div style={{position: 'absolute', left: 956, top: 0, width: 8, height: 1080, background: C.gold}} />
    {caption}
  </AbsoluteFill>
);

export const SCENES: Scene[] = [
  {s: 0, e: 6.5, name: 'Hook — app on your phone', sfx: [{at: 0, file: 'impact', vol: 0.5}], render: (d, a) => <G.HookPhone at={a} dur={d} />},
  {s: 6.5, e: 16.8, name: 'Relatives may be betting now', sfx: [{at: 6.5, file: 'whoosh'}], render: (d, a) => <G.FamilyWords at={a} dur={d} />},
  {
    s: 16.8, e: 28.8, name: 'Title & chapters (Las Vegas casino interior)', media: ['lv_highsmith1'], sfx: [{at: 16.8, file: 'sub', vol: 0.7}],
    render: (d, a) => (
      <>
        <Photo id="lv_highsmith1" dur={d} dim={0.62} zoom={[1.15, 1.3]} from={[0, 40]} to={[0, -40]} labelExtra="Las-Vegas" />
        <G.TitleOverlay at={a} dur={d} />
      </>
    ),
  },
  {
    s: 28.8, e: 36.0, name: 'Las Vegas casino floor', media: ['lv_oyo_slots'], sfx: [{at: 28.8, file: 'whoosh'}],
    render: (d) => (
      <>
        <Photo id="lv_oyo_slots" dur={d} zoom={[1.02, 1.16]} from={[30, 0]} to={[-30, 0]} labelExtra="Las-Vegas, 2014" />
        <Kicker text="Las-Vegas" sub="Nevada, AQSH · kazino zali" delay={18} top={110} />
      </>
    ),
  },
  {
    s: 36.0, e: 44.4, name: 'No clocks, no windows', media: ['lv_highsmith1'], sfx: [{at: 39.4, file: 'tick', vol: 0.8}, {at: 40.26, file: 'tick', vol: 0.8}],
    render: (d, a) => (
      <>
        <Photo id="lv_highsmith1" dur={d} zoom={[1.0, 1.12]} from={[0, -30]} to={[0, 20]} dim={0.35} labelExtra="Las-Vegas" />
        <G.NoClockOverlay at={a} dur={d} />
      </>
    ),
  },
  {
    s: 44.4, e: 50.0, name: 'Secret 1 — time', media: ['lv_sls'], sfx: [{at: 44.4, file: 'sub', vol: 0.6}],
    render: (d) => (
      <>
        <Photo id="lv_sls" dur={d} dim={0.5} zoom={[1.05, 1.2]} labelExtra="Las-Vegas, 2014" />
        <Kicker num="1-SIR" text="Vaqt tuyg‘usini tortib olish" delay={2} top={330} />
      </>
    ),
  },
  {s: 50.0, e: 57.2, name: 'Half an hour becomes six hours', sfx: [{at: 54.8, file: 'riser', vol: 0.5}], render: (d, a) => <G.TimeWarp at={a} dur={d} />},
  {s: 57.2, e: 65.3, name: 'Secret 2 — maze corridors', sfx: [{at: 57.2, file: 'whoosh'}], render: (d, a) => <G.Maze at={a} dur={d} />},
  {
    s: 65.3, e: 70.3, name: 'Slot machine at every turn', media: ['lv_highsmith2'],
    render: (d) => <Photo id="lv_highsmith2" dur={d} zoom={[1.0, 1.15]} from={[-40, 0]} to={[40, 0]} labelExtra="Las-Vegas" />,
  },
  {
    s: 70.3, e: 75.1, name: 'Back into the game', media: ['lv_old_slots'],
    render: (d) => (
      <>
        <Photo id="lv_old_slots" dur={d} zoom={[1.1, 1.25]} dim={0.4} labelExtra="Main Street Station, Las-Vegas" />
        <Kicker text="Chiqish → yana o‘yin" delay={6} top={140} />
      </>
    ),
  },
  {
    s: 75.1, e: 82.5, name: 'Secret 3 — chips', media: ['chips_stack'], sfx: [{at: 75.1, file: 'sub', vol: 0.6}],
    render: (d) => (
      <>
        <Photo id="chips_stack" dur={d} cover={false} zoom={[0.82, 0.92]} dim={0.2} />
        <Kicker num="3-SIR" text="Fishkalar" sub="haqiqiy pul o‘rniga plastik" delay={2} top={120} />
      </>
    ),
  },
  {s: 82.5, e: 95.4, name: 'Paper money vs plastic chip', sfx: [{at: 93.2, file: 'whoosh', vol: 0.7}], render: (d, a) => <G.CashVsChip at={a} dur={d} />},
  {
    s: 95.4, e: 99.4, name: 'Back to the phone', sfx: [{at: 95.4, file: 'whoosh'}],
    render: (d, a) => <G.Statement at={a} dur={d} kicker="ENDI — TELEFON" lines={[['Endi esa'], ['telefoningizga', C.red]]} sub="Bu yerda hammasi yanada xavfliroq" subAt={97.4} tint="#3a0f16" />,
  },
  {s: 99.4, e: 113.4, name: 'Casino has barriers, app is always with you', render: (d, a) => <G.AlwaysWithYou at={a} dur={d} />},
  {s: 113.4, e: 123.9, name: 'Money becomes a number', sfx: [{at: 117.88, file: 'click'}, {at: 121.4, file: 'riser', vol: 0.55}], render: (d, a) => <G.CardToNumber at={a} dur={d} />},
  {
    s: 123.9, e: 129.0, name: 'Key question', sfx: [{at: 124.0, file: 'impact', vol: 0.8}],
    render: (d, a) => <G.Statement at={a} dur={d} kicker="ENG MUHIM QISM" lines={[['Nega odam yutqazib'], ['turib ham o‘ynayveradi?', C.gold]]} />,
  },
  {
    s: 129.0, e: 131.5, name: 'A scientist (Skinner photo, unnamed yet)', media: ['skinner_1950'],
    render: (d) => <Photo id="skinner_1950" dur={d} cover={false} zoom={[0.95, 1.05]} filter="grayscale(1) contrast(1.1)" />,
  },
  {
    s: 131.5, e: 133.8, name: 'Pigeons used in Skinner’s research', media: ['O_pigeon_hand'],
    render: (d) => <Footage id="O_pigeon_hand" dur={d} labelExtra="1940-yillar" />,
  },
  {
    s: 133.8, e: 136.4, name: 'B. F. Skinner named', media: ['L_skinner_intro'], sfx: [{at: 133.86, file: 'sub', vol: 0.8}],
    render: (d) => (
      <>
        <Footage id="L_skinner_intro" dur={d} bw zoom={[1.15, 1.25]} pan={[30, 10]} />
        <LowerThird name="B. F. Skinner" line="Burrhus Frederic Skinner · 1904–1990 · amerikalik psixolog, Garvard universiteti" dur={d + 110} delay={2} />
      </>
    ),
  },
  {
    s: 136.4, e: 140.2, name: 'Skinner box — peck, get grain', media: ['L_skinner_box'],
    render: (d) => (
      <>
        <Footage id="L_skinner_box" dur={d} bw />
        <LowerThird name="B. F. Skinner" line="Burrhus Frederic Skinner · 1904–1990 · amerikalik psixolog, Garvard universiteti" dur={d} delay={-30} />
      </>
    ),
  },
  {s: 140.2, e: 142.4, name: 'Pigeon pecks the key', media: ['L_pigeon_peck2'], render: (d) => <Footage id="L_pigeon_peck2" dur={d} bw />},
  {s: 142.4, e: 144.5, name: 'Pigeon pecks for grain (ORCON)', media: ['O_pigeon_peck'], render: (d) => <Footage id="O_pigeon_peck" dur={d} />},
  {s: 144.5, e: 147.9, name: 'No reward — pigeon stops', media: ['L_pigeon_walk'], render: (d) => <Footage id="L_pigeon_walk" dur={d} bw />},
  {s: 147.9, e: 155.4, name: 'Variable reward: 5th, 50th', sfx: [{at: 152.12, file: 'ding', vol: 0.35}, {at: 153.0, file: 'ding', vol: 0.35}], render: (d, a) => <G.VariableSchedule at={a} dur={d} />},
  {s: 155.4, e: 158.6, name: 'Pigeon pecks non-stop', media: ['L_pigeon_peck3'], render: (d) => <Footage id="L_pigeon_peck3" dur={d} bw rate={1.15} />},
  {
    s: 158.6, e: 161.6, name: 'Pigeon & cumulative recorder', media: ['B_pigeon_cumrec'],
    render: (d) => <Footage id="B_pigeon_cumrec" dur={d} labelExtra="o‘zgaruvchan jadval" />,
  },
  {
    s: 161.6, e: 166.85, name: 'Slot machine = the same box', media: ['B_slot'], sfx: [{at: 163.04, file: 'sub', vol: 0.7}],
    render: (d) => (
      <>
        <Footage id="B_slot" dur={d} zoom={[1.05, 1.2]} labelExtra="1960-yillar o‘yin avtomati" />
        <Kicker text="Aynan shu quti" sub="film diktori: «inson xulqi ham o‘zgaruvchan jadval bilan mustahkamlanadi»" delay={40} top={110} />
      </>
    ),
  },
  {
    s: 166.85, e: 169.1, name: 'You are the pigeon (split screen)', media: ['L_pigeon_peck1'], sfx: [{at: 166.9, file: 'impact', vol: 0.6}],
    render: (d, a) => (
      <Split
        left={<Footage id="L_pigeon_peck1" dur={d} bw showLabel={false} zoom={[1.3, 1.4]} />}
        right={<G.TapPhone at={a} dur={d} />}
        caption={
          <>
            <div style={{position: 'absolute', left: 0, right: 0, top: 70, textAlign: 'center'}}>
              <span style={{background: C.red, color: '#fff', padding: '10px 26px', fontFamily: '"Inter Display"', fontWeight: 900, fontSize: 56, textTransform: 'uppercase'}}>Siz esa o‘sha kaptarsiz</span>
            </div>
            <div style={{position: 'absolute', left: 36, bottom: 26, padding: '7px 14px', background: 'rgba(0,0,0,0.62)', borderLeft: `3px solid ${C.gold}`, color: C.ink, fontFamily: '"Inter Display"', fontSize: 19}}>
              Arxiv: CBS “Conquest”, 1959 · Internet Archive
            </div>
          </>
        }
      />
    ),
  },
  {s: 169.1, e: 183.0, name: 'Dopamine & anticipation', sfx: [{at: 169.1, file: 'whoosh'}], render: (d, a) => <G.Dopamine at={a} dur={d} />},
  {
    s: 183.0, e: 197.5, name: 'Near-miss',
    sfx: [{at: 183.0, file: 'whoosh'}, {at: 188.62, file: 'click'}, {at: 189.1, file: 'click'}, {at: 191.2, file: 'click'}],
    render: (d, a) => <G.NearMiss at={a} dur={d} />,
  },
  {s: 197.5, e: 203.2, name: 'Near-miss study (Clark 2009)', render: (d, a) => <G.BrainStudy at={a} dur={d} />},
  {s: 203.2, e: 211.9, name: 'Apps show near-misses on purpose', render: (d, a) => <G.NearMissPopups at={a} dur={d} />},
  {
    s: 211.9, e: 232.75, name: 'Losses disguised as wins',
    sfx: [{at: 217.2, file: 'jingle', vol: 0.3}, {at: 224.6, file: 'impact', vol: 0.6}],
    render: (d, a) => <G.LDW at={a} dur={d} />,
  },
  {
    s: 232.75, e: 240.1, name: 'Sounds, coins, colours', media: ['lv_highsmith2'],
    render: (d) => (
      <>
        <Photo id="lv_highsmith2" dur={d} zoom={[1.2, 1.05]} dim={0.3} labelExtra="Las-Vegas" />
        <Kicker text="Ovoz · tanga · rang" sub="— yutqazishni yashirish uchun" delay={8} top={120} />
      </>
    ),
  },
  {s: 240.1, e: 253.2, name: 'Bonus = bait', sfx: [{at: 240.1, file: 'whoosh'}], render: (d, a) => <G.Bonus at={a} dur={d} />},
  {s: 253.2, e: 265.6, name: 'Early wins illusion', render: (d, a) => <G.EarlyWins at={a} dur={d} />},
  {
    s: 265.6, e: 273.1, name: 'The casino never loses', media: ['roulette_table'], sfx: [{at: 268.38, file: 'impact', vol: 0.8}],
    render: (d, a) => (
      <>
        <Photo id="roulette_table" dur={d} dim={0.55} zoom={[1.05, 1.18]} />
        <G.Statement at={a} dur={d} bg={false} kicker="ENG MUHIM FAKT" lines={[['Kazino hech qachon'], ['yutqazmaydi', C.red]]} sub="Bu — matematika" subAt={270.9} />
      </>
    ),
  },
  {s: 273.1, e: 289.2, name: 'European roulette maths', sfx: [{at: 273.2, file: 'roulette', vol: 0.4}], render: (d, a) => <G.RouletteEU at={a} dur={d} />},
  {s: 289.2, e: 293.8, name: 'American roulette', sfx: [{at: 289.2, file: 'whoosh'}], render: (d, a) => <G.RouletteUS at={a} dur={d} />},
  {s: 293.8, e: 299.8, name: '1 vs 1000 games (simulation)', render: (d, a) => <G.ThousandSpins at={a} dur={d} />},
  {s: 299.8, e: 310.05, name: 'Bookmaker margin in odds', sfx: [{at: 299.8, file: 'whoosh'}], render: (d, a) => <G.OddsMargin at={a} dur={d} />},
  {
    s: 310.05, e: 316.9, name: 'Gambler’s fallacy setup',
    render: (d, a) => <G.Streak at={a} dur={d} count={5} from={312.4} to={313.8} title="YANA BIR YOLG‘ON" question={['Endi albatta qizilmi?', 315.0]} />,
  },
  {
    s: 316.9, e: 320.4, name: 'Monte Carlo Casino, 1913', media: ['mc_casino'], sfx: [{at: 317.0, file: 'sub', vol: 0.7}],
    render: (d, a) => (
      <>
        <Photo id="mc_casino" dur={d} zoom={[1.05, 1.18]} dim={0.35} labelExtra="1890-yillar surati" />
        <G.DateStamp at={a} dur={d} />
      </>
    ),
  },
  {
    s: 320.4, e: 328.1, name: '26 blacks in a row; bets on red', media: ['mc_gambling_room'],
    render: (d, a) => (
      <>
        <Photo id="mc_gambling_room" dur={d} zoom={[1.0, 1.15]} dim={0.62} labelExtra="kazino zali, 1890-yillar surati" />
        <G.Streak at={a} dur={d} count={26} from={320.5} to={322.2} title="QORA KETMA-KET: 26 MARTA" />
        <Kicker text="«Endi qizil tushishi shart»" sub="— millionlab franklar yutqazildi" delay={(324.6 - a) * 30} top={560} />
      </>
    ),
  },
  {s: 328.1, e: 335.5, name: 'Roulette has no memory', sfx: [{at: 328.2, file: 'roulette', vol: 0.35}], render: (d, a) => <G.NoMemory at={a} dur={d} />},
  {
    s: 335.5, e: 345.8, name: 'The darkest stage',
    render: (d, a) => (
      <G.Statement at={a} dur={d} kicker="O‘ZINGIZGA SAVOL BERING" lines={[['«Bir marta katta yutsam,'], ['hammasini qaytaraman,'], ['keyin tashlayman»', C.gold]]} sub="Bu — o‘yinning eng qorong‘u bosqichi" subAt={342.9} tint="#2a0f15" />
    ),
  },
  {s: 345.8, e: 354.4, name: 'Chasing losses', render: (d, a) => <G.ChaseLoop at={a} dur={d} />},
  {s: 354.4, e: 364.0, name: 'The big win never comes', render: (d, a) => <G.NeverComes at={a} dur={d} />},
  {s: 364.0, e: 374.6, name: 'Hundreds of developers', sfx: [{at: 364.0, file: 'whoosh'}], render: (d, a) => <G.Team at={a} dur={d} />},
  {s: 374.6, e: 380.7, name: 'Everything tested', render: (d, a) => <G.ABTest at={a} dur={d} />},
  {s: 380.7, e: 388.5, name: 'Not a fair game — a trap', sfx: [{at: 387.36, file: 'impact', vol: 0.9}], render: (d, a) => <G.Scale at={a} dur={d} />},
  {s: 388.5, e: 397.5, name: 'Recap', sfx: [{at: 388.5, file: 'whoosh'}], render: (d, a) => <G.Recap at={a} dur={d} />},
  {s: 397.5, e: 407.8, name: 'Help, do not shame', render: (d, a) => <G.Message at={a} dur={d} />},
  {s: 407.8, e: 425.6, name: 'Call to action', sfx: [{at: 407.8, file: 'whoosh'}], render: (d, a) => <G.CTA at={a} dur={d} />},
];

export const AUDIO_END = 425.6;
export const CREDITS_LEN = 14;
