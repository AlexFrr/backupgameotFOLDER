import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context(viewport={'width':1400,'height':850})).new_page(); errs=[]; h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=RV1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        await h.evaluate("() => { const a = window._host.games.find(g=>g.id==='reversi').area; window._client.send({r:'say',text:'/tp '+((a[0]+a[2])>>1)+' '+(a[3]+1)}); }"); await h.wait_for_timeout(800)
        await h.evaluate("() => { window._chat=[]; const o=window._client.ui.chat; window._client.ui.chat=(t,c)=>{window._chat.push(t); o(t,c);}; }")
        st = await h.evaluate("""() => { const g=window._host.games.find(g=>g.id==='reversi'); const a=g.area; const b=[]; for(let y=a[1];y<=a[3];y++){let r='';for(let x=a[0];x<=a[2];x++){const s=g.stoneAt(window._host,x,y); r+= s? s.k : '.';} b.push(r);} return {a, b}; }""")
        print(st)
        A = st['a']
        async def place(k, x, y):
            src = await h.evaluate(f"""() => {{ const g=window._host.games.find(g=>g.id==='reversi'); for (const [kk,t] of window._client.world.tiles) {{ const [tx,ty]=kk.split(',').map(Number); if (tx>={A[0]}&&tx<={A[2]}&&ty>={A[1]}&&ty<={A[3]}) continue; for (const i of t) if (i.tag&&i.tag.zone==='reversi'&&g.kindOf(i.id)==='{k}') return [tx,ty,i.u]; }} }}""")
            await h.evaluate(f"() => window._client.send({{r:'mv', u:{src[2]}, fx:{src[0]}, fy:{src[1]}, x:{x}, y:{y}, count:1}})"); await h.wait_for_timeout(700)
        board = lambda: h.evaluate("""() => { const g=window._host.games.find(g=>g.id==='reversi'); const a=g.area; const b=[]; for(let y=a[1];y<=a[3];y++){let r='';for(let x=a[0];x<=a[2];x++){const s=g.stoneAt(window._host,x,y); r+= s? s.k : '.';} b.push(r);} return b; }""")
        await place('a', A[0], A[1]); print('illegal corner:', (await h.evaluate("() => window._chat.slice(-1)")))
        # find a legal move for 'a'
        mv = await h.evaluate("() => { const g=window._host.games.find(g=>g.id==='reversi'); const a=g.area; for(let y=a[1];y<=a[3];y++)for(let x=a[0];x<=a[2];x++) if (g.flipsFor(window._host,x,y,'a').length) return [x,y]; }")
        await place('a', *mv); print('after legal a', mv, await board())
        await place('a', *(await h.evaluate("() => { const g=window._host.games.find(g=>g.id==='reversi'); const a=g.area; for(let y=a[1];y<=a[3];y++)for(let x=a[0];x<=a[2];x++) if (g.flipsFor(window._host,x,y,'a').length) return [x,y]; }")))
        print('a twice:', await h.evaluate("() => window._chat.slice(-1)"))
        mv = await h.evaluate("() => { const g=window._host.games.find(g=>g.id==='reversi'); const a=g.area; for(let y=a[1];y<=a[3];y++)for(let x=a[0];x<=a[2];x++) if (g.flipsFor(window._host,x,y,'b').length) return [x,y]; }")
        await place('b', *mv); print('after b', mv, await board())
        await h.wait_for_timeout(500); print('banner', await h.evaluate("() => document.getElementById('turnBanner').textContent"))
        await h.locator('#view').screenshot(path='/home/claude/shots/rev_hint.png'); print('moves', await h.evaluate("() => window._client.world.settings.reversiTurn.moves"))
        print(errs); await b.close()
asyncio.run(main())
