import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':1600,'height':900}); errs=[]
        h = await ctx.new_page(); h.on('pageerror', lambda e: errs.append(str(e)))
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=V11&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        g = await ctx.new_page(); g.on('pageerror', lambda e: errs.append('G:'+str(e)))
        await g.goto('http://localhost:8765/index.html?auto=join&net=bc&code=V11&name=Bob&fresh=1'); await g.wait_for_timeout(5000)
        # games menu
        await h.click('#btnGamesMenu'); await h.wait_for_timeout(500)
        n = await h.evaluate("() => [document.querySelectorAll('.gmcard').length, document.querySelectorAll('.gmcard canvas').length, [...document.querySelectorAll('.gmcard .gmimg')].filter(x=>!x.querySelector('canvas')).map(x=>x.textContent+x.nextSibling.textContent)]")
        print('menu cards, with sprite icon, emoji ones:', n)
        await h.screenshot(path='/home/claude/shots/v11_menu.png')
        await h.fill('#gmSearch','uno'); await h.wait_for_timeout(200); print('search uno:', await h.evaluate("() => [...document.querySelectorAll('.gmname')].map(x=>x.textContent)"))
        await h.fill('#gmSearch',''); await h.evaluate("() => { const c=[...document.querySelectorAll('.gmcard')].find(c=>c.querySelector('.gmname').textContent==='Tic-Tac-Toe'); [...c.querySelectorAll('button')].find(b=>b.textContent==='Go').click(); }")
        await h.wait_for_timeout(800); print('menu hidden:', await h.evaluate("() => document.getElementById('gamesMenu').classList.contains('hidden')"), 'pos', await h.evaluate("() => [window._client.my.x, window._client.my.y]"))
        print('list rows (off):', await h.evaluate("() => document.querySelectorAll('#games .game-row').length"))
        await h.click('#gamesListToggle'); await h.wait_for_timeout(200); print('list rows (on):', await h.evaluate("() => document.querySelectorAll('#games .game-row').length"))
        # spots & minimap icons
        print('spots', await h.evaluate("() => (window._client.world.settings.spots||[]).length"), 'guest spots', await g.evaluate("() => (window._client.world.settings.spots||[]).length"))
        await h.wait_for_timeout(2200)
        # columns
        await h.click('#btnSettings'); await h.select_option('#setColsL','2'); await h.select_option('#setColsR','2'); await h.click('#setClose')
        # drag minimap panel into L1 using HTML5 dnd via playwright drag_to
        await h.drag_and_drop('.mwin[data-panel="minimap"] .mtitle', '#colL1'); await h.drag_and_drop('.mwin[data-panel="players"] .mtitle', '#colR2')
        await h.wait_for_timeout(300)
        print('layout', await h.evaluate("() => JSON.parse(localStorage.getItem('th_panelLayout')).cols"))
        await h.click('#mmSize'); await h.click('#mmSize'); print('mm height', await h.evaluate("() => document.getElementById('minimap').height"))
        await h.click('#mmBig'); await h.wait_for_timeout(400)
        await h.screenshot(path='/home/claude/shots/v11_cols.png')
        # alt click teleport on big map: 20 tiles right
        before = await h.evaluate("() => [window._client.my.x, window._client.my.y]")
        box = await h.evaluate("() => { const r=document.getElementById('bigMapCv').getBoundingClientRect(); return [r.x,r.y,r.width,r.height]; }")
        z = await h.evaluate("() => 2")
        await h.keyboard.down('Alt'); await h.mouse.click(box[0]+box[2]/2+20*2, box[1]+box[3]/2); await h.keyboard.up('Alt'); await h.wait_for_timeout(600)
        print('alt-tp', before, '->', await h.evaluate("() => [window._client.my.x, window._client.my.y]"))
        # hover updates while walking without mouse moving
        await h.mouse.move(700, 400); await h.wait_for_timeout(100)
        h0 = await h.evaluate("() => window._client.hover"); await h.keyboard.down('ArrowRight'); await h.wait_for_timeout(700); await h.keyboard.up('ArrowRight'); await h.wait_for_timeout(300)
        print('hover', h0, '->', await h.evaluate("() => window._client.hover"))
        # step smoothness: sample positions while walking
        await h.keyboard.down('ArrowLeft')
        xs = await h.evaluate("async () => { const o=[]; for (let i=0;i<60;i++){ await new Promise(r=>requestAnimationFrame(r)); o.push(window._client.creaturePos(window._client.my, performance.now())[0]); } return o; }")
        await h.keyboard.up('ArrowLeft')
        d=[xs[i]-xs[i+1] for i in range(len(xs)-1)]; print('per-frame dx', d)
        await h.reload(); await h.wait_for_timeout(6000)
        print('layout after reload', await h.evaluate("() => [...document.querySelectorAll('.col.side')].map(c=>c.dataset.col+':'+(c.classList.contains('off')?'off':[...c.children].map(x=>x.dataset.panel).join(',')))"))
        print('ERRORS', errs)
        await b.close()
asyncio.run(main())
