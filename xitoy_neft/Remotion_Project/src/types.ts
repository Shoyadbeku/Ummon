export type Lt = {name: string; role: string};
export type Base = {t: number; e: number; note?: string};
/** Haqiqiy video parcha. file = public/clips/... , label = ekrandagi manba yozuvi */
export type Clip = Base & {k: 'clip'; file: string; label: string; date?: string; lt?: Lt; big?: string; sub?: string; zoom?: 'in' | 'out' | 'none'};
export type Headline = Base & {k: 'headline'; items: {pub: string; date: string; title: string; uz: string}[]};
export type Ledger = Base & {k: 'ledger'; from: number; to: number; rows: {txt: string; val: number}[]; hl?: number; note2?: string};
export type MapS = Base & {k: 'map'; view: [number, number, number][]; hi?: string[]; hi2?: string[]; pts?: {ll: [number, number]; txt: string; at?: number; side?: 'l' | 'r'}[]; routes?: {pts: [number, number][]; at?: number; col?: 'oil' | 'red' | 'blue'}[]; title?: string; cut?: [number, number]};
export type Chart = Base & {k: 'chart'; to: string; from: string; title: string; mark?: {d: string; txt: string}[]; ref?: {v: number; txt: string}};
export type Bars = Base & {k: 'bars'; title: string; unit: string; items: {n: string; v: number; txt: string; col?: 'oil' | 'red' | 'blue' | 'dim'; at?: number}[]; src?: string};
export type Big = Base & {k: 'big'; num?: number; dec?: number; pre?: string; suf?: string; txt: string; src?: string};
export type List = Base & {k: 'list'; title: string; items: string[]; on: number; done?: boolean};
export type Flow = Base & {k: 'flow'; title: string; nodes: {t: string; s?: string; at: number}[]; bad?: number; src?: string};
export type Title = Base & {k: 'title'; no: string; txt: string; file?: string; label?: string};
export type Caves = Base & {k: 'caves'; title: string; src?: string};
export type Credits = Base & {k: 'credits'};
export type Scene = Clip | Headline | Ledger | MapS | Chart | Bars | Big | List | Flow | Title | Caves | Credits;
