import asyncio, random
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1366,'height':820}); errs=[]
        def hook(pg, tag): pg.on('pageerror', lambda e: errs.append(tag+' '+str(e))); pg.on('console', lambda m: errs.append(tag+' '+m.text) if m.type=='error' and '404' not in m.text else None)
        h = await ctx.new_page(); hook(h,'H'); await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=V9&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        g = await ctx.new_page(); hook(g,'K'); await g.goto('http://localhost:8765/index.html?auto=join&net=bc&code=V9&name=Kumpel'); await h.wait_for_timeout(4000)
        for pg in [h,g]: await pg.evaluate("""() => { const orig = window._client.ui.onGameState; window._client.ui.onGameState = (op) => { (window._gs = window._gs || {})[op.g] = op; orig(op); }; window._chat=[]; const oc = window._client.ui.chat; window._client.ui.chat = (t,c) => { window._chat.push(t); oc(t,c); }; }""")
        S = lambda pg, m: pg.evaluate('m => window._client.send(m)', m)
        GS = lambda pg, gg: pg.evaluate('g => (window._gs||{})[g] || null', gg)
        # duel human vs human
        for pg in [h,g]: await S(pg, {'r':'say','text':'/goto duel'}); await S(pg, {'r':'game','g':'duel','a':'join'})
        await h.wait_for_timeout(400); await S(h, {'r':'game','g':'duel','a':'start'}); await h.wait_for_timeout(600)
        for rnd in range(40):
            op = await GS(h,'duel')
            if not op.get('running'): print('duel', rnd, op.get('note')); break
            for pg in [h,g]:
                o = await GS(pg,'duel'); me=[f for f in o['fighters'] if f['id']==o['me']][0]
                opts=[k for k,c in [('beam',40),('wave',22),('strike',10),('heal',30),('shield',15),('haste',10),('potion',0)] if me['mana']>=c and not (k=='shield' and me.get('lastShield'))]
                await S(pg, {'r':'game','g':'duel','a':'cast','spell':random.choice(opts)})
            await h.wait_for_timeout(1200)
        await h.screenshot(path='/home/claude/shots/v9_duel.png')
        # duel vs bot
        await S(g, {'r':'game','g':'duel','a':'leave'}); await h.wait_for_timeout(300)
        await S(h, {'r':'game','g':'duel','a':'addbot'}); await h.wait_for_timeout(300); await S(h, {'r':'game','g':'duel','a':'start'}); await h.wait_for_timeout(500)
        for rnd in range(40):
            op = await GS(h,'duel')
            if not op.get('running'): print('duel vs bot', rnd, op.get('note')); break
            me=[f for f in op['fighters'] if f['id']==op['me']][0]
            await S(h, {'r':'game','g':'duel','a':'cast','spell':'strike' if me['mana']>=10 else 'potion'}); await h.wait_for_timeout(2500)
        await S(h, {'r':'game','g':'duel','a':'leave'})
        # hangman: custom word by Kumpel, Alex guesses
        for pg in [h,g]: await S(pg, {'r':'game','g':'hangman','a':'join'})
        await h.wait_for_timeout(300); await S(g, {'r':'game','g':'hangman','a':'setword','word':'Ferumbras'}); await h.wait_for_timeout(300)
        await S(h, {'r':'game','g':'hangman','a':'start'}); await h.wait_for_timeout(400)
        for ch in 'eaioursbfmtnl':
            op = await GS(h,'hangman')
            if not op.get('running'): break
            await S(h, {'r':'game','g':'hangman','a':'letter','ch':ch}); await h.wait_for_timeout(150)
        op = await GS(h,'hangman'); print('hangman', op.get('masked'), op.get('wrong'), op.get('note'))
        await h.screenshot(path='/home/claude/shots/v9_hangman.png')
        # random word, solve
        await S(h, {'r':'game','g':'hangman','a':'start'}); await h.wait_for_timeout(400)
        word = await h.evaluate("() => window._host.games.find(g=>g.id==='hangman').st.word")
        op = await GS(h,'hangman'); turnpg = h if op['turn']==await h.evaluate('()=>window._client.me') else g
        await S(turnpg, {'r':'game','g':'hangman','a':'solve','word':word}); await h.wait_for_timeout(300)
        print('hangman solve', (await GS(h,'hangman')).get('note'))
        # fishing duel lever
        await S(h, {'r':'say','text':'/goto fishing'}); await h.wait_for_timeout(700)
        lev = await h.evaluate("() => { for (const [k,t] of window._client.world.tiles) for (const i of t) if (i.tag&&i.tag.lever&&i.tag.lever.action==='duel') { const [x,y]=k.split(',').map(Number); return [x,y,i.u]; } }")
        await S(h, {'r':'use','u':lev[2],'x':lev[0],'y':lev[1]}); await h.wait_for_timeout(400)
        await h.evaluate("() => { const f=window._host.games.find(g=>g.id==='fishing'); const c=window._host.world.creatures.get(window._client.me); for (let i=0;i<15 && f.contest;i++) f.catch(window._host, c, {x:c.x,y:c.y-2}); }"); await h.wait_for_timeout(800)
        print('fishing duel:', [x for x in (await h.evaluate('()=>window._chat.slice(-20)')) if 'duel' in x.lower()][-2:])
        print('ERRORS', len(errs)); [print(' ', e[:300]) for e in errs[:10]]
        await b.close()
asyncio.run(main())
