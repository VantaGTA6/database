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
                cdp("Page.navigate",url=url+"#/peds")
                wait("document.querySelectorAll('#results article').length===7 && document.querySelector('#catalog-title').textContent==='Peds'")
                check(js("document.documentElement.scrollWidth<=innerWidth"),"Horizontal overflow")
                check(js("document.querySelector('#results a').getAttribute('href').startsWith('#/peds/')"),"Canonical detail link")
                def select(id,value):
                    js(f"document.getElementById({json.dumps(id)}).value={json.dumps(value)};document.getElementById({json.dumps(id)}).dispatchEvent(new Event('change'))")
                def search(value):
                    js(f"document.querySelector('#search').value={json.dumps(value)};document.querySelector('#search').dispatchEvent(new Event('input'))")
                search("Lucia")
                check(js("document.querySelectorAll('#results article').length===1 && document.querySelector('#results h3').textContent==='Lucia Caminos'"),"Search")
                search("")
                for kind in ("animal","npc"):
                    select("category",kind)
                    check(js("document.querySelector('#results .empty h3').textContent==='No matching records'"),"Empty "+kind+" filter")
                select("category","character")
                check(js("document.querySelectorAll('#results article').length===7"),"Character filter")
                select("confidence","community-corroborated")
                check(js("document.querySelector('#results .empty')!==null"),"Evidence filter")
                select("confidence","official")
                check(js("document.querySelectorAll('#results article').length===7"),"Official filter")
                search("zz-no-match")
                check(js("document.querySelector('#results .empty')!==null"),"Empty search")
                for path in ("#/peds/jason-duval","#/entity/characters/jason-duval"):
                    cdp("Page.navigate",url=url+path)
                    wait("!document.querySelector('#detail').hidden && document.querySelector('#detail h2')?.textContent==='Jason Duval'")
                    check(js("!document.querySelector('#detail button') && document.querySelector('#detail a[href^=\"https://www.rockstargames.com\"]')!==null"),"Null identifier / evidence")
                    check(js("document.documentElement.scrollWidth<=innerWidth"),"Detail horizontal overflow")
                for section in ("vehicles","weapons"):
                    cdp("Page.navigate",url=url+"#/"+section)
                    wait(f"!document.querySelector('#catalog').hidden && document.querySelector('#catalog-title').textContent.toLowerCase()==='{section}'")
                    check(js(f"document.querySelector('#results .empty h3').textContent==='No verified {section} records yet'"),"Transparent empty section")
                    check(js("document.querySelector('#search').value==='' && document.querySelector('#confidence').value==='' && document.querySelector('#kind-label').textContent==='In-game class'"),"Independent filters")
                    search("unverified")
                    select("confidence","official")
                    check(js("document.querySelector('#results .empty')!==null"),"Empty section search/filter")
                    check(js(f"document.querySelector('#json-export').getAttribute('href')==='exports/{section}.json'"),"Section export link")
                    check(js("document.documentElement.scrollWidth<=innerWidth"),"Section horizontal overflow")
                    cdp("Page.navigate",url=url+"#/"+section+"/missing")
                    wait("!document.querySelector('#detail').hidden && document.querySelector('#detail h2')?.textContent==='Record not found'")
                cdp("Page.navigate",url=url+"#/references")
                wait("!document.querySelector('#references').hidden && document.querySelectorAll('#reference-list article').length===4")
                for section,expected in (("entities",7),("peds",7),("vehicles",0),("weapons",0)):
                    check(js(f"fetch('exports/{section}.json').then(r=>r.json()).then(d=>d.records.length==={expected})"),"JSON "+section)
                    check(js(f"fetch('exports/{section}.csv').then(r=>r.ok)"),"CSV "+section)
                print(f"PASS browser {width}x{height}: three routes, search, ped type, confidence, empty sections, canonical and legacy detail, missing detail, exports, overflow")
        finally:
            if ws: ws.close()
            proc.terminate(); proc.wait(timeout=10)
            time.sleep(.5)
    server.shutdown()
if __name__=="__main__": main()
