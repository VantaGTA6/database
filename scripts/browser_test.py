"""Peds-only local browser regression checks using installed Chrome and websocket-client."""
import functools, http.server, json, pathlib, subprocess, tempfile, threading, time, urllib.request
import websocket
from build import ROOT, build
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
def check(ok,message):
    if not ok: raise AssertionError(message)
def main():
    build()
    records=json.loads((ROOT/"data/entities.json").read_text(encoding="utf-8"))["records"]
    vehicle_count=sum(r["category"]=="vehicles" for r in records)
    weapon_count=sum(r["category"]=="weapons" for r in records)
    chrome=pathlib.Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    check(chrome.is_file(),"Installed Chrome not found")
    server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT/"dist")))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_port}/"
    with tempfile.TemporaryDirectory(prefix="vanta-peds-") as tmp:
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
            def select(id,value):
                js(f"document.getElementById({json.dumps(id)}).value={json.dumps(value)};document.getElementById({json.dumps(id)}).dispatchEvent(new Event('change'))")
            def search(value):
                js(f"document.querySelector('#search').value={json.dumps(value)};document.querySelector('#search').dispatchEvent(new Event('input'))")
            for width,height,mobile in [(1440,900,False),(390,844,True)]:
                cdp("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=mobile)
                cdp("Page.navigate",url=url+"#/peds")
                wait("document.querySelector('#catalog-title')?.textContent==='Peds'")
                search("");select("category","");select("record-type","");select("confidence","")
                wait("document.querySelectorAll('#results article').length===15")
                check(js("document.documentElement.scrollWidth<=innerWidth"),"Peds horizontal overflow")
                search("Lucia")
                check(js("document.querySelectorAll('#results article').length===1 && document.querySelector('#results h3').textContent==='Lucia Caminos'"),"Search existing character")
                search("Donnie")
                check(js("document.querySelectorAll('#results article').length===1 && document.querySelector('#results h3').textContent==='Donnie'"),"Search new credited character")
                search("")
                for kind in ("animal","npc"):
                    select("category",kind)
                    check(js("document.querySelector('#results .empty h3').textContent==='No matching records'"),"Empty ped kind "+kind)
                select("category","character")
                check(js("document.querySelectorAll('#results article').length===15"),"Character filter")
                for kind in ("observed-npc","observed-animal","technical-ped-model"):
                    select("record-type",kind)
                    check(js("document.querySelector('#results .empty h3').textContent==='No matching records'"),"Empty record type "+kind)
                select("record-type","named-character")
                check(js("document.querySelectorAll('#results article').length===15"),"Named character record type")
                select("confidence","community-corroborated")
                check(js("document.querySelector('#results .empty')!==null"),"Evidence filter")
                select("confidence","official")
                check(js("document.querySelectorAll('#results article').length===15"),"Official filter")
                search("zz-no-match")
                check(js("document.querySelector('#results .empty')!==null"),"Empty search")
                for path,title in (("#/peds/jason-duval","Jason Duval"),("#/entity/characters/jason-duval","Jason Duval"),("#/peds/donnie","Donnie")):
                    cdp("Page.navigate",url=url+path)
                    wait("!document.querySelector('#detail').hidden && document.querySelector('#detail h2')?.textContent==="+json.dumps(title))
                    check(js("!document.querySelector('#detail button') && document.querySelector('#detail a[href^=' + JSON.stringify('https://www.rockstargames.com') + ']')!==null"),"Null identifier / direct evidence")
                    if title=="Donnie":
                        check(js("document.querySelector('#detail').textContent.includes('officially-credited') && document.querySelector('#detail').textContent.includes('Named character')"),"Official credit status")
                    check(js("document.documentElement.scrollWidth<=innerWidth"),"Detail horizontal overflow")
                check(js("fetch('exports/peds.json').then(r=>r.json()).then(d=>d.records.length===15)"),"Peds JSON export")
                check(js("fetch('exports/peds.csv').then(r=>r.ok)"),"Peds CSV export")
                check(js("fetch('exports/entities.json').then(r=>r.json()).then(d=>d.records.length==="+str(len(records))+")"),"Combined export")
                cdp("Page.navigate",url=url+"#/vehicles")
                wait("!document.querySelector('#catalog').hidden && document.querySelector('#catalog-title').textContent==='Vehicles'")
                search("");select("confidence","")
                wait("document.querySelectorAll('#results article').length==="+str(vehicle_count))
                search("Squalo")
                check(js("document.querySelectorAll('#results article').length===1 && document.querySelector('#results h3').textContent==='Shitzu Squalo'"),"Vehicle search")
                select("confidence","community-corroborated")
                check(js("document.querySelector('#results .empty')!==null"),"Vehicle evidence filter")
                select("confidence","official")
                check(js("document.querySelectorAll('#results article').length===1"),"Official Vehicle filter")
                cdp("Page.navigate",url=url+"#/vehicles/shitzu-squalo")
                wait("!document.querySelector('#detail').hidden && document.querySelector('#detail h2')?.textContent==='Shitzu Squalo'")
                check(js("!document.querySelector('#detail button') && document.querySelector('#detail').textContent.includes('Community references (not official evidence)')"),"Vehicle evidence distinction / null identifier")
                check(js("document.documentElement.scrollWidth<=innerWidth"),"Vehicle detail overflow")
                check(js("fetch('exports/vehicles.json').then(r=>r.json()).then(d=>d.records.length==="+str(vehicle_count)+")"),"Vehicle JSON export")
                check(js("fetch('exports/vehicles.csv').then(r=>r.ok)"),"Vehicle CSV export")
                cdp("Page.navigate",url=url+"#/vehicles")
                wait("!document.querySelector('#catalog').hidden && document.querySelector('#catalog-title').textContent==='Vehicles'")
                search("");select("confidence","community-corroborated")
                check(js("document.querySelectorAll('#results article').length===15"),"Community-only Vehicles count")
                search("Tempesta")
                check(js("document.querySelectorAll('#results article').length===1 && document.querySelector('#results h3').textContent==='Pegassi Tempesta'"),"Community search")
                cdp("Page.navigate",url=url+"#/vehicles/pegassi-tempesta")
                wait("!document.querySelector('#detail').hidden && document.querySelector('#detail h2')?.textContent==='Pegassi Tempesta'")
                check(js("document.querySelector('#detail').textContent.includes('Community listings (not official evidence)') && !document.querySelector('#detail button')"),"Community detail and null identifiers")
                cdp("Page.navigate",url=url+"#/vehicles")
                wait("!document.querySelector('#catalog').hidden")
                search("");select("confidence","official")
                check(js("document.querySelectorAll('#results article').length===6"),"Official-only Vehicles count")
                cdp("Page.navigate",url=url+"#/weapons")
                wait("!document.querySelector('#catalog').hidden && document.querySelector('#catalog-title').textContent==='Weapons'")
                wait("document.querySelectorAll('#results article').length==="+str(weapon_count))
                search("Duke 1922")
                check(js("document.querySelectorAll('#results article').length===1"),"Weapon search")
                cdp("Page.navigate",url=url+"#/weapons/duke-1922")
                wait("!document.querySelector('#detail').hidden && document.querySelector('#detail h2')?.textContent==='Duke 1922'")
                check(js("document.querySelector('#detail').textContent.includes('Sidearm') && document.querySelector('#detail a[href=\"https://vi.plebmasters.de/weapons\"]')!==null"),"Weapon source and class")
                check(js("fetch('exports/weapons.json').then(r=>r.json()).then(d=>d.records.length==="+str(weapon_count)+")"),"Weapons JSON export")
                check(js("document.querySelector('#detail a[href*=gtabase]')!==null"),"Secondary catalog link")
                cdp("Page.navigate",url=url+"#/vehicles/databank-alpha")
                wait("document.querySelector('#detail h2')?.textContent==='Albany Alpha'")
                check(js("document.querySelector('#detail').textContent.includes('CC BY-SA 4.0') && document.querySelector('#detail a[href*=gta6databank]')!==null"),"Databank attribution")
                check(js("document.documentElement.scrollWidth<=innerWidth"),"Databank detail overflow")
                cdp("Page.navigate",url=url+"#/weapons/recovery-scorpio-zodiac-nipper-38")
                wait("document.querySelector('#detail h2')?.textContent==='Scorpio Zodiac Nipper .38'")
                check(js("document.querySelector('#detail a[href*=gtabase]')!==null"),"Named variant listing")
                print(f"PASS Weapons browser {width}x{height}: {weapon_count} entries")
                print(f"PASS Vehicles browser {width}x{height}: {vehicle_count} records, Squalo and Tempesta searches, confidence filters, details, null IDs, exports")
                print(f"PASS Peds browser {width}x{height}: 15 records, search, ped type, record type, evidence filter, empty states, detail URLs, null IDs, JSON/CSV exports, overflow")
        finally:
            if ws: ws.close()
            proc.terminate(); proc.wait(timeout=10)
            time.sleep(.5)
    server.shutdown()
if __name__=="__main__": main()
