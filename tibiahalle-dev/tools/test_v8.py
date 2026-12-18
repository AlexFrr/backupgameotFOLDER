import asyncio, json, random, sys
from playwright.async_api import async_playwright
SHOTS='/home/claude/shots/'; ONLY = sys.argv[1].split(',') if len(sys.argv) > 1 else None
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1366,'height':820}); errs=[]
        def hook(pg, tag):
            pg.on('pageerror', lambda e: errs.append(tag+' PAGEERR '+str(e)))
            pg.on('console', lambda m: errs.append(tag+' '+m.text) if m.type=='error' and '404' not in m.text else None)
        h = await ctx.new_page(); hook(h,'H')
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=V8&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        g = await ctx.new_page(); hook(g,'K'); await g.goto('http://localhost:8765/index.html?auto=join&net=bc&code=V8&name=Kumpel'); await h.wait_for_timeout(4000)
        allp=[h,g]
        for pg in allp: await pg.evaluate("""() => { const orig = window._client.ui.onGameState; window._client.ui.onGameState = (op) => { (window._gs = window._gs || {})[op.g] = op; orig(op); }; window._chat=[]; const oc = window._client.ui.chat; window._client.ui.chat = (t,c) => { window._chat.push(t); if (window._chat.length>400) window._chat.shift(); oc(t,c); }; }""")
        S = lambda pg, m: pg.evaluate('m => window._client.send(m)', m)
        GS = lambda pg, gg: pg.evaluate('g => (window._gs||{})[g] || null', gg)
        ME = lambda pg: pg.evaluate('() => window._client.me')
        chat = lambda pg: pg.evaluate('() => window._chat.slice(-40)')
        want = lambda k: ONLY is None or k in ONLY
        if want('uno'):
            await S(h, {'r':'game','g':'uno','a':'view'}); await S(h, {'r':'game','g':'uno','a':'join'}); await h.wait_for_timeout(300)
            for k in ['stack','sevenZero','drawUntil','jumpIn']: await S(h, {'r':'game','g':'uno','a':'rule','k':k}); await h.wait_for_timeout(80)
            await S(h, {'r':'game','g':'uno','a':'addbot'}); await S(h, {'r':'game','g':'uno','a':'addbot'}); await h.wait_for_timeout(300)
            op = await GS(h,'uno'); print('uno seats', [p['name'] for p in op['players']], [r['k'] for r in op['rules'] if r['on']])
            await h.screenshot(path=SHOTS+'v8_uno_lobby.png')
            for rnd in range(2):
                await S(h, {'r':'game','g':'uno','a':'start'}); await h.wait_for_timeout(300)
                for step in range(400):
                    op = await GS(h,'uno'); me = await ME(h)
                    if not op.get('running'): print('uno round over', step, op.get('note')); break
                    if op.get('turn') == me:
                        top=op['top']; color=op['color']; pen=op.get('penalty',0)
                        ok=[c for c in op['hand'] if (c['v']=='+4' or (c['v']=='+2' and top['v']=='+2')) ] if pen else [c for c in op['hand'] if c['c']=='w' or c['c']==color or c['v']==top['v']]
                        if op.get('drew'):
                            last=op['hand'][-1]
                            if last in ok: await S(h, {'r':'game','g':'uno','a':'play','card':last['id'],'color':'r'})
                            else: await S(h, {'r':'game','g':'uno','a':'pass'})
                        elif ok: await S(h, {'r':'game','g':'uno','a':'play','card':ok[0]['id'],'color':random.choice('rgby')})
                        else: await S(h, {'r':'game','g':'uno','a':'draw'})
                        await h.wait_for_timeout(80)
                    else: await h.wait_for_timeout(300)
            await h.screenshot(path=SHOTS+'v8_uno.png')
            print('uno log', (await GS(h,'uno'))['log'][:5])
            await S(h, {'r':'game','g':'uno','a':'leave'})
        if want('ludo'):
            await S(h, {'r':'say','text':'/goto ludo'}); await h.wait_for_timeout(600)
            for c in ['blue','green','yellow']: await S(h, {'r':'say','text':'/ludo bot '+c}); await h.wait_for_timeout(200)
            die = await h.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.dice) { const [x,y]=k.split(',').map(Number); return [x,y,i.u]; } }")
            for t in range(60):
                st = await h.evaluate("() => { const g=window._host.games.find(g=>g.id==='ludo'); return [g.turn, g.owners.r, [...g.rolls.keys()]]; }")
                if st[0]=='r':
                    me = await ME(h)
                    if me not in st[2]: await S(h, {'r':'use','u':die[2],'x':die[0],'y':die[1]}); await h.wait_for_timeout(700)
                    else:
                        pcs = await h.evaluate("() => { const o=[]; for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.color==='r') { const [x,y]=k.split(',').map(Number); o.push([x,y,i.u]); } return o; }")
                        for pc in pcs: await S(h, {'r':'use','u':pc[2],'x':pc[0],'y':pc[1]}); await h.wait_for_timeout(150)
                        await h.wait_for_timeout(1200)
                else: await h.wait_for_timeout(800)
            prog = await h.evaluate("() => { const g=window._host.games.find(g=>g.id==='ludo'); return g.pieces(window._host).map(({x,y,item})=>item.tag.color+':'+g.progress(item.tag.color,x,y)).join(' '); }")
            print('ludo pieces after bots:', prog)
            print('ludo chat:', [x for x in (await chat(h)) if 'turn' in x or 'rolled' in x][-5:])
            await h.screenshot(path=SHOTS+'v8_ludo.png')
        if want('skipbo'):
            for pg in allp: await S(pg, {'r':'game','g':'skipbo','a':'join'})
            await h.wait_for_timeout(300); await S(h, {'r':'game','g':'skipbo','a':'start'}); await h.wait_for_timeout(300)
            for step in range(3000):
                acted=False
                for pg in allp:
                    op = await GS(pg,'skipbo'); me = await ME(pg)
                    if not op or not op.get('running'): continue
                    if op['turn'] != me: continue
                    need=[(b['v'] if b else 0)+1 for b in op['build']]
                    moves=[]
                    if op['stockTop'] and (op['stockTop']['v']=='SB' or op['stockTop']['v'] in need): moves.append({'from':'stock','to': need.index(op['stockTop']['v']) if op['stockTop']['v'] in need else 0})
                    for i,d in enumerate(op['disc']):
                        if d and (d['v'] in need): moves.append({'from':'disc','i':i,'to':need.index(d['v'])})
                    for k in op['hand']:
                        if k['v'] in need: moves.append({'from':'hand','card':k['id'],'to':need.index(k['v'])})
                        elif k['v']=='SB' and random.random()<0.5: moves.append({'from':'hand','card':k['id'],'to':random.randrange(4)})
                    if moves: await S(pg, {'r':'game','g':'skipbo','a':'play',**moves[0]})
                    elif op['hand']: await S(pg, {'r':'game','g':'skipbo','a':'discard','card':op['hand'][0]['id'],'to':random.randrange(4)})
                    acted=True; await pg.wait_for_timeout(15); break
                op = await GS(h,'skipbo')
                if op and not op.get('running') and step>3: print('skipbo over', step, op.get('note')); break
                if not acted: await h.wait_for_timeout(40)
            await h.screenshot(path=SHOTS+'v8_skipbo.png')
            for pg in allp: await S(pg, {'r':'game','g':'skipbo','a':'leave'})
        if want('phase10'):
            for pg in allp: await S(pg, {'r':'game','g':'phase10','a':'join'})
            await h.wait_for_timeout(300)
            for rnd in range(3):
                await S(h, {'r':'game','g':'phase10','a':'start'}); await h.wait_for_timeout(300)
                for step in range(800):
                    acted=False
                    for pg in allp:
                        op = await GS(pg,'phase10'); me = await ME(pg)
                        if not op or not op.get('running') or op['turn']!=me: continue
                        if not op['drew']: await S(pg, {'r':'game','g':'phase10','a':'draw'})
                        else:
                            hand=op['hand']
                            # try lay down: use the python-side brute force via page (evaluate splitPhase)
                            if not op['laidMine']:
                                ids = await pg.evaluate("""async (o) => { const m = await import('./js/games/cards2.js'); const h=o.hand.filter(k=>k.v!=='S'); const n=h.length; const need=m.PHASES[o.myPhase].reduce((a,b)=>a+b[1],0); for (let mask=0; mask<(1<<n); mask++) { let c=0; for (let i=0;i<n;i++) if (mask&(1<<i)) c++; if (c!==need) continue; const sel=h.filter((_,i)=>mask&(1<<i)); if (m.splitPhase(o.myPhase, sel)) return sel.map(k=>k.id); } return null; }""", op)
                                if ids: await S(pg, {'r':'game','g':'phase10','a':'lay','cards':ids}); acted=True; await pg.wait_for_timeout(20); break
                            else:
                                hit=False
                                for L in op['laid']:
                                    for gi,gr in enumerate(L['groups']):
                                        for k in hand:
                                            ok = await pg.evaluate("([gr,k]) => import('./js/games/cards2.js').then(m=>m.validGroup(gr.kind,1,[...gr.cards,k]))", [gr,k])
                                            if ok and len(hand)>1: await S(pg, {'r':'game','g':'phase10','a':'hit','card':k['id'],'owner':L['owner'],'gi':gi}); hit=True; break
                                        if hit: break
                                    if hit: break
                                if hit: acted=True; await pg.wait_for_timeout(20); break
                            await S(pg, {'r':'game','g':'phase10','a':'discard','card':hand[-1]['id']})
                        acted=True; await pg.wait_for_timeout(15); break
                    op = await GS(h,'phase10')
                    if op and not op.get('running') and step>2: print('phase10 round', rnd, step, op.get('note')[:120]); break
                    if not acted: await h.wait_for_timeout(40)
            await h.screenshot(path=SHOTS+'v8_phase10.png')
        print('ERRORS', len(errs)); [print(' ', e[:300]) for e in errs[:20]]
        await b.close()
asyncio.run(main())
