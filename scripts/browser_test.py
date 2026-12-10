"""Local-only end-to-end smoke checks using installed Chrome and websocket-client."""
import functools, http.server, json, pathlib, subprocess, tempfile, threading, time, urllib.request
import websocket
from build import ROOT, build
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
def check(ok,message):
    if not ok: raise AssertionError(message)
def main():
    build()
    chrome=pathlib.Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    check(chrome.is_file(),"Installed Chrome not found")
    server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT/"dist")))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_port}/"
    with tempfile.TemporaryDirectory(prefix="vanta-browser-") as tmp:
        proc=subprocess.Popen([str(chrome),"--headless=new","--disable-gpu","--no-first-run","--no-default-browser-check","--remote-debugging-port=0","--remote-allow-origins=http://localhost",f"--user-data-dir={tmp}","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        ws=None
        try:
            portfile=pathlib.Path(tmp)/"DevToolsActivePort"
            for _ in range(100):
                if portfile.exists(): break
                time.sleep(.1)
            port=portfile.read_text().splitlines()[0]
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list") as response: tabs=json.load(response)
            ws=websocket.create_connection(next(t["webSocketDebuggerUrl"] for t in tabs if t["type"]=="page"),origin="http://localhost",timeout=10)
            seq=0
            def cdp(method,**params):
                nonlocal seq
                seq+=1; ws.send(json.dumps({"id":seq,"method":method,"params":params}))
                while True:
                    result=json.loads(ws.recv())
                    if result.get("id")==seq:
                        check("error" not in result,str(result))
                        return result.get("result",{})
            def js(expr):
                result=cdp("Runtime.evaluate",expression=expr,returnByValue=True,awaitPromise=True)
                check("exceptionDetails" not in result,str(result))
                return result.get("result",{}).get("value")
            def wait(expr):
                for _ in range(100):
                    if js(expr): return
                    time.sleep(.08)
                raise AssertionError(expr)
            for width,height,mobile in [(1440,900,False),(390,844,True)]:
                cdp("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=mobile)
                cdp("Page.navigate",url=url)
                wait("document.querySelectorAll('#results article').length===7")
                check(js("document.documentElement.scrollWidth<=innerWidth"),"Horizontal overflow")
                js("document.querySelector('#search').value='Lucia';document.querySelector('#search').dispatchEvent(new Event('input'))")
                check(js("document.querySelectorAll('#results article').length===1 && document.querySelector('#results h3').textContent==='Lucia Caminos'"),"Search")
                js("document.querySelector('#search').value='';document.querySelector('#search').dispatchEvent(new Event('input'));document.querySelector('#category').value='vehicles';document.querySelector('#category').dispatchEvent(new Event('change'))")
                check(js("document.querySelector('#results .empty h3').textContent==='No matching records'"),"Category empty")
                js("document.querySelector('#category').value='characters';document.querySelector('#category').dispatchEvent(new Event('change'));document.querySelector('#confidence').value='community-corroborated';document.querySelector('#confidence').dispatchEvent(new Event('change'))")
                check(js("document.querySelector('#results .empty')!==null"),"Evidence filter")
                js("document.querySelector('#confidence').value='official';document.querySelector('#confidence').dispatchEvent(new Event('change'))")
                check(js("document.querySelectorAll('#results article').length===7"),"Official filter")
                js("document.querySelector('#search').value='zz-no-match';document.querySelector('#search').dispatchEvent(new Event('input'))")
                check(js("document.querySelector('#results .empty')!==null"),"Empty search")
                cdp("Page.navigate",url=url+"#/entity/characters/jason-duval")
                wait("document.querySelector('#detail h2')?.textContent==='Jason Duval'")
                check(js("!document.querySelector('#detail button') && document.querySelector('#detail a[href^=\"https://www.rockstargames.com\"]')!==null"),"Null identifier / evidence")
                check(js("document.documentElement.scrollWidth<=innerWidth"),"Detail horizontal overflow")
                cdp("Page.navigate",url=url+"#/references")
                wait("!document.querySelector('#references').hidden && document.querySelectorAll('#reference-list article').length===4")
                for export in ("entities.json","entities.csv"):
                    check(js(f"fetch('exports/{export}').then(r=>r.ok)"),"Export "+export)
                print(f"PASS browser {width}x{height}: search, category, confidence, empty, direct detail, no copy for null, source, references, exports, overflow")
        finally:
            if ws: ws.close()
            proc.terminate(); proc.wait(timeout=10)
            time.sleep(.5)
    server.shutdown()
if __name__=="__main__": main()
