from build import SB, SRC, END
YTID = {k: v[0] for k, v in SRC.items()}
G = {'hook_title':'Kinetik sarlavha: «BIR KECHADA / YOLG‘IZ QOLDI» (Bennet portreti, impact)',
 'faction_split':'Animatsiya: Bennet fraksiyasi 7 → 1 deputat','rewind':'«Ortga» effekti: sanalar 27-OKTABRgacha aylanadi',
 'still':'Foto, Ken Burns harakati','hemicycle':'Knesset diagrammasi: 120 o‘rin, 61 chegarasi, Likud 27 / blok 53 / muxolifat 48',
 'deadline':'Kalendar: muddat 6-dekabr, yakshanba (+2 hafta)','beyahad':'«Beyahad» ro‘yxati: 12 o‘rin = Bennet 7 + Lapid 5',
 'gap61':'Grafik: Ayzenkot bloki 48 / ko‘pchilik 61 — 13 o‘rin yetishmaydi','three_paths':'Uch yo‘l kartalari: arab partiyalari / ultraortodokslar / Netanyahu',
 'rotation':'Rotatsiya: 1-navbat Ayzenkot, 2-navbat Netanyahu (12-kanal)','quote':'Iqtibos kartasi','breaking':'«KUTILMAGAN BURILISH» — 3-dekabr, payshanba',
 'six_names':'6 deputat ismlari','social_post':'Post kartasi: «Men qolaman.»','meaning':'«Bu nimani anglatadi?» — 1 va 2-xulosa',
 'vote_bars':'Ishonch ovozi: 48 – 46, arab partiyalari betaraf (Al Jazeera hisobi)','rule_card':'Qoida: ovoz berganlar ko‘pchiligi yetarli, 61 shart emas',
 'hormuz_map':'Animatsiyali xarita: Isroil – Eron – Xormuz bo‘g‘ozi «YOPILDI»','strike_push':'Netanyahu → Ayzenkot: «Eronga zarba?» — «RAD ETDI» (Times of Israel)',
 'title_card':'Sarlavha: «ENDI NIMA BO‘LADI?»','outro_question':'Yakuniy savol + «Fikringizni izohlarda yozing»'}
def tc(s): return f'{int(s//60):02d}:{s%60:05.2f}'
rows=[]
starts=[s for s,_ in SB]+[END]
for k,(s,(kind,p)) in enumerate(SB):
    e=starts[k+1]
    if kind=='V':
        src=SRC[p['src']]; extra=[]
        for key in ('kick','lt','headline','badge'):
            if key in p: v=p[key]; extra.append({'kick':'Yorliq','lt':'Lower third','headline':'Sarlavha','badge':'Raqam'}[key]+': '+(v if isinstance(v,str) else ' — '.join(x for x in v if isinstance(x,str))))
        vis=f"Video [{src[0]} @ {int(p['ss']//60)}:{p['ss']%60:04.1f}]" + ('; ' + '; '.join(extra) if extra else '')
        cred=src[2]
    else:
        cred='Grafika (original)'
        if p.__qualname__.startswith('with_credit'):
            fv=dict(zip(p.__code__.co_freevars,[c.cell_contents for c in p.__closure__]))
            cred='Grafika (original); '+fv['s']; p=fv['fn0']
        q=p.__qualname__.split('.')[0]
        vis=G.get(q,q)
        if q=='still': cred=dict(zip(p.__code__.co_freevars,[c.cell_contents for c in p.__closure__]))['credit']
    rows.append(f'| {tc(s)}–{tc(e)} | {vis} | {cred} |')
print('\n'.join(rows))
