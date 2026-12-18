import asyncio, json, random, sys
from playwright.async_api import async_playwright
SHOTS = '/home/claude/shots/'
ONLY = sys.argv[1].split(',') if len(sys.argv) > 1 else None
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1366,'height':820})
        errs=[]
        def hook(pg, tag):
            pg.on('pageerror', lambda e: errs.append(tag+' PAGEERR '+str(e)))
            pg.on('console', lambda m: errs.append(tag+' '+m.text) if m.type=='error' and '404' not in m.text else None)
        h = await ctx.new_page(); hook(h,'H')
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=V7&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        gs=[]
        for n in ['Kumpel','Dritter']:
            g = await ctx.new_page(); hook(g,n[0]); await g.goto(f'http://localhost:8765/index.html?auto=join&net=bc&code=V7&name={n}'); gs.append(g)
        await h.wait_for_timeout(4000)
        allp=[h]+gs
        for pg in allp:
            await pg.evaluate("""() => { const orig = window._client.ui.onGameState; window._client.ui.onGameState = (op) => { (window._gs = window._gs || {})[op.g] = op; orig(op); }; window._chat=[]; const oc = window._client.ui.chat; window._client.ui.chat = (t,c) => { window._chat.push(t); if (window._chat.length>400) window._chat.shift(); oc(t,c); }; }""")
        S = lambda pg, m: pg.evaluate('m => window._client.send(m)', m)
        GS = lambda pg, g: pg.evaluate('g => (window._gs||{})[g] || null', g)
        ME = lambda pg: pg.evaluate('() => window._client.me')
        chat = lambda pg: pg.evaluate('() => window._chat.slice(-30)')
        async def shot(name, pg=h): await pg.screenshot(path=SHOTS+name+'.png')
        want = lambda k: (ONLY is None or k in ONLY)
        # ---------- Kniffel (2 players, full game) ----------
        if want('kniffel'):
            for pg in allp[:2]: await S(pg, {'r':'say','text':'/goto kniffel'})
            await h.wait_for_timeout(600)
            for pg in allp[:2]: await S(pg, {'r':'game','g':'kniffel','a':'join'})
            await h.wait_for_timeout(300); await S(h, {'r':'game','g':'kniffel','a':'start'}); await h.wait_for_timeout(400)
            for step in range(400):
                acted=False
                for pg in allp[:2]:
                    op = await GS(pg,'kniffel'); me = await ME(pg)
                    if not op or not op.get('running') or op.get('turn') != me: continue
                    if op['rolls'] < 3 and random.random() < 0.7:
                        if op['rolls'] > 0: await S(pg, {'r':'game','g':'kniffel','a':'hold','i':random.randrange(5)})
                        await S(pg, {'r':'game','g':'kniffel','a':'roll'})
                    elif op['rolls'] == 0: await S(pg, {'r':'game','g':'kniffel','a':'roll'})
                    else:
                        sheet = next(s for s in op['sheets'] if s['id']==me)['sheet']
                        free = [c[0] for c in op['cats'] if c[0] not in sheet]
                        await S(pg, {'r':'game','g':'kniffel','a':'score','cat':random.choice(free)})
                    acted=True; await pg.wait_for_timeout(30); break
                if not acted:
                    op = await GS(h,'kniffel')
                    if op and not op.get('running') and step > 3: print('kniffel ended', step, op.get('note')); break
                    await h.wait_for_timeout(60)
            await shot('v7_kniffel')
            for pg in allp[:2]: await S(pg, {'r':'game','g':'kniffel','a':'leave'})
        # ---------- Battleship ----------
        if want('battleship'):
            for pg in allp[:2]: await S(pg, {'r':'say','text':'/goto battleship'})
            await h.wait_for_timeout(600)
            for pg in allp[:2]: await S(pg, {'r':'game','g':'battleship','a':'join'})
            await h.wait_for_timeout(300); await S(h, {'r':'game','g':'battleship','a':'start'}); await h.wait_for_timeout(300)
            # host places manually (first ship), then random; guest random
            await S(h, {'r':'game','g':'battleship','a':'place','x':0,'y':0,'h':True}); await h.wait_for_timeout(200)
            op = await GS(h,'battleship'); print('bs placed', op['placed'])
            await S(h, {'r':'game','g':'battleship','a':'random'}); await S(gs[0], {'r':'game','g':'battleship','a':'random'}); await h.wait_for_timeout(300)
            await shot('v7_bs_place')
            for pg in allp[:2]: await S(pg, {'r':'game','g':'battleship','a':'ready'})
            await h.wait_for_timeout(300)
            shots = {}
            for step in range(260):
                acted=False
                for pg in allp[:2]:
                    op = await GS(pg,'battleship'); me = await ME(pg)
                    if not op or op.get('phase')!='fire' or op.get('turn') != me: continue
                    free=[(x,y) for x in range(10) for y in range(10) if f'{x},{y}' not in op['myShots']]
                    x,y=random.choice(free); await S(pg, {'r':'game','g':'battleship','a':'fire','x':x,'y':y}); acted=True; await pg.wait_for_timeout(25); break
                if not acted:
                    op = await GS(h,'battleship')
                    if op and op.get('phase')=='over': print('battleship over', step, op.get('note')); break
                    await h.wait_for_timeout(50)
            await shot('v7_bs_end')
            for pg in allp[:2]: await S(pg, {'r':'game','g':'battleship','a':'leave'})
        # ---------- Poker (3 players, several hands) ----------
        if want('poker'):
            for pg in allp: await S(pg, {'r':'say','text':'/goto poker'})
            await h.wait_for_timeout(600)
            for pg in allp: await S(pg, {'r':'game','g':'poker','a':'join'})
            await h.wait_for_timeout(300)
            hands=0
            for hand in range(12):
                await S(h, {'r':'game','g':'poker','a':'start'}); await h.wait_for_timeout(300)
                for step in range(80):
                    acted=False
                    for pg in allp:
                        op = await GS(pg,'poker'); me = await ME(pg)
                        if not op or not op.get('running') or op.get('turn') != me: continue
                        r=random.random(); toCall=op['curBet']-op['myBet']
                        if r<0.12: m={'a':'fold'}
                        elif r<0.25: m={'a':'raise','to':op['curBet']+op['minRaise']+random.choice([0,20,60])}
                        elif r<0.29: m={'a':'allin'}
                        else: m={'a':'call' if toCall>0 else 'check'}
                        await S(pg, {'r':'game','g':'poker',**m}); acted=True; await pg.wait_for_timeout(25); break
                    if not acted:
                        op = await GS(h,'poker')
                        if op and not op.get('running'): hands+=1; break
                        await h.wait_for_timeout(40)
                tot = await h.evaluate("() => { const g = window._host.games.find(g=>g.id==='poker'); return Object.values(g.chips).reduce((a,b)=>a+b,0); }")
                op = await GS(h,'poker')
                print('hand', hand, 'chips total', tot, '|', (op or {}).get('note','')[:90])
            await shot('v7_poker')
            for pg in allp: await S(pg, {'r':'game','g':'poker','a':'leave'})
        # ---------- Fishing ----------
        if want('fishing'):
            await S(h, {'r':'say','text':'/goto fishing'}); await h.wait_for_timeout(800)
            pos = await h.evaluate("() => { const c=window._client.my; return [c.x,c.y]; }")
            await S(h, {'r':'use','u':None,'x':0,'y':0})
            wx = await h.evaluate("""() => { const c=window._client.my; const L=window._host.layout.fishing; const W=new Set(L.water); for (let r=1;r<5;r++) for (let dy=-r;dy<=r;dy++) for (let dx=-r;dx<=r;dx++){ const t=window._client.world.tile(c.x+dx,c.y+dy); if (t&&t[0]&&W.has(t[0].id)) return [c.x+dx,c.y+dy,t[t.length-1].u]; } return null; }""")
            print('water at', wx)
            caught=0
            for k in range(8):
                await h.evaluate("() => { window._chat.length = 0; }")
                await S(h, {'r':'use','u':wx[2],'x':wx[0],'y':wx[1]})
                for t in range(40):
                    await h.wait_for_timeout(200)
                    c = await chat(h)
                    if any('bites' in x for x in c):
                        await S(h, {'r':'use','u':wx[2],'x':wx[0],'y':wx[1]}); await h.wait_for_timeout(300); caught+=1; break
            inv = await h.evaluate("() => window._client.inv.slots.back.items.map(i=>i.id+'x'+(i.n||1))")
            print('fishing caught', caught, 'backpack', inv)
            await shot('v7_fishing')
        # ---------- Quiz (2 questions) ----------
        if want('quiz'):
            for pg in allp: await S(pg, {'r':'say','text':'/goto quiz'})
            await h.wait_for_timeout(800)
            lev = await h.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.lever&&i.tag.lever.game==='quiz') { const [x,y]=k.split(',').map(Number); return [x,y,i.u]; } }")
            await S(h, {'r':'use','u':lev[2],'x':lev[0],'y':lev[1]}); await h.wait_for_timeout(4800)
            op = await GS(gs[0],'quiz'); print('quiz q:', op and op.get('q'))
            fields = op['fields']
            for i,pg in enumerate(allp):
                k='ABCD'[i]; r=fields[k]; await pg.evaluate('([x,y]) => window._client.walkTo(x,y)', [(r[0]+r[2])//2,(r[1]+r[3])//2])
            await h.wait_for_timeout(5000); await shot('v7_quiz_ask', gs[0])
            await h.wait_for_timeout(11000)
            op = await GS(h,'quiz'); print('quiz result', op.get('last'), op.get('rank'))
            await shot('v7_quiz_res')
            await h.evaluate("() => window._host.games.find(g=>g.id==='quiz').actions.reset(window._host)")
        # ---------- Maze ----------
        if want('maze'):
            await S(h, {'r':'say','text':'/speed 60'})
            await S(h, {'r':'say','text':'/goto maze'}); await h.wait_for_timeout(800)
            lev = await h.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.lever&&i.tag.lever.game==='maze') { const [x,y]=k.split(',').map(Number); return [x,y,i.u]; } }")
            await S(h, {'r':'use','u':lev[2],'x':lev[0],'y':lev[1]}); await h.wait_for_timeout(3600)
            g = await h.evaluate("() => window._host.layout.maze.goal")
            await h.evaluate('([x,y]) => window._client.walkTo(x,y+1)', g)
            for t in range(60):
                await h.wait_for_timeout(500)
                c = await chat(h)
                if any('reached the treasure' in x for x in c): break
            print('maze:', [x for x in (await chat(h)) if 'Maze' in x][-3:])
            await shot('v7_maze')
        # ---------- Race ----------
        if want('race'):
            await S(h, {'r':'say','text':'/speed 60'})
            for pg in allp[:2]: await S(pg, {'r':'say','text':'/goto race'})
            await h.wait_for_timeout(800)
            lev = await h.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.lever&&i.tag.lever.game==='race') { const [x,y]=k.split(',').map(Number); return [x,y,i.u]; } }")
            await S(h, {'r':'use','u':lev[2],'x':lev[0],'y':lev[1]}); await h.wait_for_timeout(3500)
            # try to leave the track (must be refused)
            ok = await h.evaluate("() => { const c=window._host.world.creatures.get(window._client.me); const r=window._host.games.find(g=>g.id==='race'); return [r.onTrack(c.x,c.y)]; }")
            print('race offtrack check (should be false,true):', ok)
            L = await h.evaluate("() => window._host.layout.race")
            O,I = L['track'], L['inner']
            wps=[(O[0]+1,O[3]-1),(O[0]+1,O[1]+1),(O[2]-1,O[1]+1),(O[2]-1,O[3]-1),(L['line'][0]-1,O[3]-1)]
            for lap in range(2):
                for wp in wps:
                    for pg in allp[:2]: await pg.evaluate('([x,y]) => window._client.walkTo(x,y)', list(wp))
                    for t in range(80):
                        await h.wait_for_timeout(250)
                        pos = await h.evaluate("() => { const c=window._client.my; return [c.x,c.y]; }")
                        if abs(pos[0]-wp[0])<=1 and abs(pos[1]-wp[1])<=1: break
            await h.wait_for_timeout(1500)
            print('race:', [x for x in (await chat(h)) if 'Race' in x or 'lap' in x][-4:])
            await shot('v7_race')
            await S(h, {'r':'say','text':'/speed 260'})
        # ---------- Snake ----------
        if want('snake'):
            for pg in allp[:2]: await S(pg, {'r':'say','text':'/goto snake'})
            await h.wait_for_timeout(800)
            for mode in ['tron','snake']:
                cur = await h.evaluate("() => window._client.world.settings.snakeMode")
                if cur != mode:
                    lev = await h.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.lever&&i.tag.lever.action==='mode') { const [x,y]=k.split(',').map(Number); return [x,y,i.u]; } }")
                    await S(h, {'r':'use','u':lev[2],'x':lev[0],'y':lev[1]}); await h.wait_for_timeout(300)
                for pg in allp[:2]: await S(pg, {'r':'say','text':'/goto snake'})
                await h.wait_for_timeout(600)
                lev = await h.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.lever&&i.tag.lever.game==='snake'&&i.tag.lever.action==='start') { const [x,y]=k.split(',').map(Number); return [x,y,i.u]; } }")
                await S(h, {'r':'use','u':lev[2],'x':lev[0],'y':lev[1]}); await h.wait_for_timeout(3300)
                await shot('v7_snake_start_'+mode)
                for t in range(120):
                    for pg in allp[:2]:
                        if random.random()<0.25: await pg.evaluate("d => window._client.send({r:'steer',dir:d})", random.randrange(4))
                    await h.wait_for_timeout(250)
                    if t==12: await shot('v7_snake_mid_'+mode)
                    run = await h.evaluate("() => !!window._host.games.find(g=>g.id==='snake').run")
                    if not run: break
                print('snake', mode, [x for x in (await chat(h)) if 'round' in x or 'crashed' in x or 'wins' in x or 'survived' in x][-4:])
                await h.wait_for_timeout(2000)
        # ---------- Prop Hunt ----------
        if want('prophunt'):
            for pg in allp: await S(pg, {'r':'say','text':'/goto prophunt'})
            await h.wait_for_timeout(900)
            lev = await h.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.lever&&i.tag.lever.game==='prophunt') { const [x,y]=k.split(',').map(Number); return [x,y,i.u]; } }")
            await S(h, {'r':'use','u':lev[2],'x':lev[0],'y':lev[1]}); await h.wait_for_timeout(1200)
            roles = await h.evaluate("() => { const r=window._host.games.find(g=>g.id==='prophunt').run; return {s:[...r.seekers], h:[...r.hiders]}; }")
            print('prophunt roles', roles)
            ids = [await ME(pg) for pg in allp]
            hiders=[allp[ids.index(i)] for i in roles['h']]; seekers=[allp[ids.index(i)] for i in roles['s']]
            for hp in hiders:
                pr = await hp.evaluate("() => { const c=window._client.my; let best=null; for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.prop) { const [x,y]=k.split(',').map(Number); const d=Math.max(Math.abs(x-c.x),Math.abs(y-c.y)); if (!best||d<best[3]) best=[x,y,i.u,d,i.id]; } return best; }")
                await S(hp, {'r':'use','u':pr[2],'x':pr[0],'y':pr[1]}); await hp.wait_for_timeout(400)
                o = await hp.evaluate("() => window._client.my.outfit")
                print('hider disguised as', o.get('item'), 'prop', pr[4])
            await h.wait_for_timeout(500); await shot('v7_ph_hide', hiders[0])
            await h.evaluate("() => { const g=window._host.games.find(g=>g.id==='prophunt'); clearTimeout(g.run.timer); clearTimeout(g.run.warn); g.seek(window._host); }")
            await h.wait_for_timeout(800)
            sk=seekers[0]
            # wrong guess
            pr = await sk.evaluate("() => { const c=window._client.my; for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.prop) { const [x,y]=k.split(',').map(Number); if (Math.max(Math.abs(x-c.x),Math.abs(y-c.y))<6) return [x,y,i.u]; } }")
            await S(sk, {'r':'use','u':pr[2],'x':pr[0],'y':pr[1]}); await h.wait_for_timeout(300)
            await shot('v7_ph_seek', sk)
            for hp in hiders:
                hid = await ME(hp); hc = await h.evaluate("id => { const c=window._host.world.creatures.get(id); return [c.x,c.y]; }", hid)
                await sk.evaluate("([x,y]) => window._client.walkTo(x,y+1)", hc); await h.wait_for_timeout(5000)
                await sk.evaluate("([x,y]) => window._client.useAt(x,y)", hc); await h.wait_for_timeout(500)
            print('prophunt:', [x for x in (await chat(h)) if 'Prop Hunt' in x or 'found' in x][-4:])
        await h.wait_for_timeout(500)
        print('ERRORS', len(errs)); [print(' ', e[:300]) for e in errs[:30]]
        await b.close()
asyncio.run(main())
