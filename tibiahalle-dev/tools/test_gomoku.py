import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context(viewport={'width':1400,'height':850})).new_page(); errs=[]; h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=GO1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        await h.evaluate("() => window._client.send({r:'say',text:'/goto reversi'})"); await h.wait_for_timeout(600)
        await h.evaluate("() => { const g = window._host.games.find(g=>g.id==='reversi'); g.applySkin(window._host, 'stones'); }"); await h.wait_for_timeout(500)
        info = await h.evaluate("() => { const w=window._client.world; const r={}; for (const [k,t] of w.tiles) for (const i of t) if (i.tag&&i.tag.zone==='reversi'&&(i.id===100045||i.id===100046)) r[i.id]=[k,i.u]; return r; }")
        print(info)
        ar = await h.evaluate("() => window._host.games.find(g=>g.id==='reversi').area")
        await h.evaluate("() => { const a = window._host.games.find(g=>g.id==='reversi').area; window._client.send({r:'say',text:'/tp '+((a[0]+a[2])>>1)+' '+(a[3]+1)}); }"); await h.wait_for_timeout(800)
        await h.locator('#view').screenshot(path='/home/claude/shots/gomoku.png')
        print(errs); await b.close()
asyncio.run(main())
