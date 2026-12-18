import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context(viewport={'width':1400,'height':850})).new_page(); errs=[]; h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=V30&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        await h.evaluate("() => { window._chat=[]; const o=window._client.ui.chat; window._client.ui.chat=(t,c)=>{window._chat.push(t); o(t,c);}; const H=window._host; const ol=H.later.bind(H); H.later=(ms,fn)=>ol(ms>=60000?1500:ms,fn); }")
        await h.evaluate("() => { const a = window._host.games.find(g=>g.id==='reversi').area; window._client.send({r:'say',text:'/tp '+((a[0]+a[2])>>1)+' '+(a[3]+1)}); }"); await h.wait_for_timeout(800)
        G = "window._host.games.find(g=>g.id==='reversi')"
        board = lambda: h.evaluate("() => { const g="+G+"; const a=g.area; const b=[]; for(let y=a[1];y<=a[3];y++){let r='';for(let x=a[0];x<=a[2];x++){const s=g.stoneAt(window._host,x,y); r+= s? s.k : '.';} b.push(r);} return b; }")
        async def click(x, y):
            u = await h.evaluate(f"() => {{ const t=window._client.world.tile({x},{y}); return window._client.world.topUsable({x},{y}).u; }}")
            await h.evaluate(f"() => window._client.send({{r:'use', u:{u}, x:{x}, y:{y}}})"); await h.wait_for_timeout(700)
        mv = await h.evaluate("() => { const g="+G+"; const a=g.area; for(let y=a[1];y<=a[3];y++)for(let x=a[0];x<=a[2];x++) if (g.flipsFor(window._host,x,y,'b').length) return [x,y]; }")
        await click(*mv); print('click black', mv, await board(), await h.evaluate("() => window._client.world.settings.reversiTurn && window._client.world.settings.reversiTurn.turn"))
        await h.wait_for_timeout(2200); print('after timeout turn:', await h.evaluate("() => window._client.world.settings.reversiTurn.turn"))
        mv = await h.evaluate("() => { const g="+G+"; const a=g.area; for(let y=a[1];y<=a[3];y++)for(let x=a[0];x<=a[2];x++) if (g.flipsFor(window._host,x,y,g.next).length) return [x,y]; }")
        await click(*mv); print('click after timeout', mv, await board(), await h.evaluate("() => window._chat.slice(-2)"))
        # rps UI
        await h.evaluate("() => { window._client.send({r:'game',g:'rps',a:'join'}); window._client.send({r:'game',g:'rps',a:'addbot'}); }"); await h.wait_for_timeout(400)
        await h.evaluate("() => window._client.send({r:'game',g:'rps',a:'start'})"); await h.wait_for_timeout(400)
        await h.evaluate("() => window._client.send({r:'game',g:'rps',a:'view'})"); await h.wait_for_timeout(600)
        print('rps buttons', await h.evaluate("() => [...document.querySelectorAll('.rpsbtn')].map(b=>b.textContent)"))
        await h.click('.rpsbtn'); await h.wait_for_timeout(1500); print('rps after pick', await h.evaluate("() => document.querySelector('.rpspts') && [...document.querySelectorAll('.rpspts')].map(x=>x.textContent)"))
        # chat history
        await h.click('#gwClose'); await h.keyboard.type('first msg'); await h.keyboard.press('Enter'); await h.keyboard.type('second msg'); await h.keyboard.press('Enter')
        await h.keyboard.press('Shift+ArrowUp'); v1 = await h.evaluate("() => document.getElementById('chatin').value"); await h.keyboard.press('Shift+ArrowUp'); v2 = await h.evaluate("() => document.getElementById('chatin').value")
        print('history', v1, '|', v2)
        print(errs); await b.close()
asyncio.run(main())
