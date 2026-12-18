import asyncio, sys
from playwright.async_api import async_playwright
ids=[int(a) for a in sys.argv[1:]]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        h = await (await b.new_context(viewport={'width':1366,'height':820})).new_page()
        await h.goto('http://localhost:8765/index.html?auto=host&net=bc&code=IC1&name=Alex&fresh=1'); await h.wait_for_timeout(6000)
        await h.evaluate("""ids => { const d=document.createElement('div'); d.id='icg'; d.style.cssText='position:fixed;left:0;top:0;z-index:9999;background:#555;display:flex;flex-wrap:wrap;width:900px';
          for (const s of ids) { const c=window._extra? null:null; const cid=window._client.extra.s2c[s]||s; const w=document.createElement('div'); w.style.cssText='width:90px;color:#fff;font:10px sans-serif;text-align:center';
            const cv=document.createElement('canvas'); cv.width=cv.height=64; try{ cv.getContext('2d').drawImage(window._client.things.itemIcon(cid,1),0,0,64,64);}catch(e){} w.appendChild(cv); w.appendChild(document.createTextNode(s+'/'+cid)); d.appendChild(w);} document.body.appendChild(d); }""", ids)
        await h.locator('#icg').screenshot(path='/home/claude/shots/icons.png')
        await b.close()
asyncio.run(main())
