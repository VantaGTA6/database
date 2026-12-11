"""Import factual catalog labels transcribed from Pleb Masters VI public catalog.
No images, descriptions, game files or technical IDs. Duplicate indistinguishable labels collapsed.
"""
import json, re, unicodedata, collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DAY="2026-12-11"
# Format: class|manufacturer|model (manufacturer first for display).
VEHICLES="""Bikes|Nagasaki|Carbon RS
Muscle|Albany|'50 Hermes
Bikes|Shift-E|FAN-E
Watercraft|Hulls|Flatdeck
Trucks|Declasse|D7700
Muscle|Declasse|'55 Bobcat 500
Muscle|Vapid|Dominator
Aircraft|Lapwing|300-H
Other|Western|Pulsebike
Sports|Invetero|Coquette
Other|Reynolds|Kit Car
Other|Jack Sheepe|Mucker
SUV|Gallivanter|Baller
Other||Trailer
Trucks|JoBuilt|'81 Phantom Custom
Bikes|Western|Sovereign 107
Other||Freight Train
Off-road|BF|'77 Bandito
Coupe|Annis|'90 Elegy
Industrial|Brute|B3000 Excavator
Super|Grotti|'95 Cheetah
Muscle|Declasse|'78 Tulip M-100
Super|Pegassi|Tempesta
Vans|Willard|'95 Trotter
Bikes|Dinka|Verus
Off-road|Bravado|Swamp Blaster
Muscle|Dundreary|'65 Chino
Other|Buckingham|Police Maverick
Sedan|Dinka|Chavos XS
Muscle|Declasse|Vigero ZX Convertible
Other||Boat Trailer
SUV|Declasse|Granger 3600LX
SUV|Vapid|Montagne XL
Bikes|Western|'72 Cliffhanger
Vans|Bravado|'79 Youga XL
Pickup|Bravado|Bison 1800
Watercraft|Shitzu|Squalo
Off-road|Mer-Can|Outlaw
Off-road|Mer-Can|Blast
Other|AmLoco|AML C2
Muscle|Vapid|Dominator ASP
Bikes|Walter|Cruiser
SUV|Buckingham|Jubilee
Bikes|Walter|Crusher
Sedan|Schyster|PMP 700
Military|Hauners|APC
Trucks|MTL|Packer
Watercraft|Hulls|Pontoon
Other|XTRX|TR5000
Coupe|Vapid|'32 Hustler
Watercraft|Rugger|Fortune
Bikes|Übermacht|FCR 1000
SUV|Pfister|Astron
Bikes|Principe|Lectro
Watercraft|Bombora|S23 CCS
Pickup|Karin|Contender
Coupe|Obey|8F Drafter
Trucks|Maibatsu|Iota
Coupe|Willard|'90 Lasso
Aircraft|Buckingham|SuperVolito
Muscle|Vapid|'56 Slamvan
Other|Vapid|'55 Stanier
Bikes|Principe|Alvino V1
Military|Hauners|Rhino Tank
Bikes|Maibatsu|Sanchez
Military|Bottcher|Buzzard
Trucks|Cartright|Biff
Watercraft|Airgator|Airboat 09
Coupe|Dundreary|'93 Arcturus
Sedan|Vapid|Stanier G2
Coupe|Benefactor|Schutzen
Sedan|Karin|Intruder
Trucks|Maibatsu|Mule
SUV|Canis|Mesa
Other||trailerwyman
Sedan|Bravado|'19 Buffalo
Industrial|Stanley|Furrow TC 2350
Super|Piccia|Furia
Aircraft|Bottcher|Duster
Sports|Emperor|Sultan
Pickup|Vapid|Reclaimer
Sedan|Karin|'98 Feroci
Other|Jack Sheepe|Sprayer
Sedan|Dinka|Sugoi
Muscle|Invetero|'64 Coquette
Watercraft|Blade|500
Other|AmLoco|AML 205
Other||graintrailer
Vans|Bravado|'74 Youga
Watercraft|Dingus|Como
Coupe|Dinka|'85 Blista
Super|Truffade|Thrax
Vans|Willard|'83 Moocher
Aircraft|Bottcher|020
Pickup|Declasse|'84 Bobcat XL
Other||Metrotrain
Bikes|Endurex|Aerobike
Bikes|Tuff|BMX
Sports|Pfister|Comet S2
Other||Voyager
Off-road|BF|'73 Injection
Utility|Maibatsu|Caddy
Vans|Vapid|Rumpo
Other|Vapid|'70 Riata
Military|Hauners|Ridgway
Emergency|Declasse|Ambulance
SUV|Benefactor|Dubsta
SUV|Benefactor|XLS
Watercraft|Rugger|Hemming
Off-road|Vapid|Marshall
Bikes|Western|Nightblade
Other|Schyster|'72 Deviant
Transport|Whiffler|Airport Bus
Sports|Pfister|Growler
Pickup|Vapid|Montagne Pickup
Bikes|Nagasaki|SFB 1000
Bikes|Walter|Lombike
Super|Progen|Emerus
Pickup|Bravado|Bison 3800
Watercraft|Calder|Dibnah
Pickup|Vapid|Sandking XT
Pickup|Declasse|'86 Rancher
Sedan|Albany|V-STR
Muscle|Declasse|'72 Tulip
Sedan|Vapid|Lowline
Utility|HVY|Lifta
Other|Sirius|'67 Transgressor
Muscle|Declasse|'72 Picador
Trucks|Cartright|Hauler
Emergency|Hauners|Brigade
Utility|HVY|Airtug
Utility|HVY|TH42 Telehandler
Industrial|MTL|CR5013
Vans|Benefactor|Spritz
Watercraft|Calder|Shasa
Sedan|Declasse|'71 Parkland
Pickup|Declasse|'81 Walton
Sports|Declasse|'64 Mamba GT
Other||DZY 80
Other|HVY|Trailer
Emergency|MTL|Pumper
Watercraft|Hulls|Sea Enchantress
Emergency|Interstate|'99 Stockade
Bikes|Dinka|'72 Enduro
Watercraft|Rugger|Cretacean
Coupe|Übermacht|Cypher
Watercraft|Clarion|Clarion
Watercraft|Calder|CB69
Muscle|Declasse|'67 Yosemite
Industrial|HVY|Bulldozer
Trucks|Vapid|Guardian TX2
Bikes|Del Perro|Erode
Muscle|Bravado|Gauntlet Hellfire
Sedan|Willard|Transient
Utility|Brute|Taco Van
Utility|Vapid|'32 Golfer
Coupe|Karin|'85 Futo
Super|Pegassi|Vitello
Bikes|Principe|Esskey
Trucks|Interstate|'97 Benson
Sports|Grotti|Carbonizzare
Watercraft|Speeder|700 GT
Sedan|Willard|'92 Grouse
Industrial|MTL|Dump
Other||traileradvert
Muscle|Albany|'77 Manana
Muscle|Bravado|'69 Gauntlet Custom
Bikes|LCC|Avarus
Aircraft|Lapwing|Streamer 216-C
Muscle|Imponte|'77 Phoenix
Watercraft|Lure Predator|L35P
Industrial|Jack Sheepe|'99 Fieldmaster
Transport|Whiffler|Dashound
Other|Jack Sheepe|Spreader
Vans|Vapid|Shuttle
Coupe|Declasse|Akane
Vans|Brute|Boxville
Sedan|Declasse|'20 Impaler
Bikes|Taci|Ragno
Other||Quad Trailer
Aircraft|Lapwing|Mallard
Watercraft|Dingus|Nepa
Coupe|Buckingham|Windsor Drop
Off-road|HVY|Wastelander
Aircraft|Bottcher|015A
Pickup|Declasse|Yosemite 1500
Sports|Pfister|Neon
Aircraft|Buckingham|Volatus
Watercraft|Lure Predator|L20S
SUV|Declasse|Granger
Aircraft|Lapwing|Mammatus
Sports|Invetero|Coquette D10
Transport|Hulls|Seacab
Trucks|JoBuilt|Rubble
Trucks|JoBuilt|MB2-10
Bikes|Dinka|Double-T
Aircraft|Buckingham|Maverick
Military|Buckingham|Valkyrie
Coupe|Emperor|Vectre
Pickup|Vapid|Riata
Sedan|Coil|Raiden
Bikes|Maibatsu|Manchez
Other|Bravado|'95 Bison 900
Muscle|Classique|'68 Stallion
Sports|Benefactor|Schafter V12
Sedan|Vapid|'98 Stanier
Bikes|Nagasaki|Nimbe
Bikes|Maibatsu|Boomazoom
Watercraft|Calder|Torlan
Aircraft|Decker|Crake
Pickup|Bravado|'95 Bison 900
Other|Whiffler|Bus
Super|Pegassi|'96 Infernus
Vans|Karin|Vivanite
Vans|Vapid|Shifter
Vans|Declasse|'98 Burrito
Bikes|Bravado|Aphid
Utility|Interstate|'80 Yankee
Aircraft|Lapwing|Nimbus
Military|Hauners|P-996 LAZER
Sedan|Obey|Tailgater S
Watercraft|Seashark|Azure
Aircraft|Buckingham|Shamal
Pickup|Karin|'84 Rebel
Emergency|Brute|Police Riot
Coupe|Übermacht|APOC
Other||Inflatable Flamingo
Sedan|Obey|Animus
Pickup|Vapid|'70 Reclaimer
Other|Obey|Wheelchair
SUV|Pegassi|Toros
Sedan|Albany|Primo
Super|Grotti|Itali RSX
Watercraft|Nagasaki|Tao
Transport|Declasse|Rental Bus
Sports|Pfister|'88 Comet
Watercraft|Calder|Marquis
Sports|Bravado|Banshee
Watercraft|Seashark|Hydroblast
SUV|Albany|Cavalcade XL
Other||Inflatable Tow Ring
Watercraft|Calder|Yakuruna
Other||DZY 200
Aircraft|Mammoth|Dodo
Muscle|Vapid|'70 Ganado
Sedan|Sirius|'61 Sungrazer
SUV|Gallivanter|Baller ST-D
Utility|Brute|Ripley
SUV|Dundreary|Landstalker XL
SUV|Canis|'82 Crawler
Vans|Vapid|Speedo
Sedan|Benefactor|Schafter S
Emergency|Interstate|Ambulance
Other||freighttrailer
SUV|Bravado|Dorado
Coupe|Maibatsu|'97 Penumbra FF
Sedan|Karin|Asterope GZ
Aircraft|Nagasaki|Sea Sparrow
Sedan|Albany|'85 Emperor
Muscle|Albany|'65 Buccaneer
Super|Granforma|Zorrusso
SUV|Übermacht|Rebla GTS
SUV|Bravado|Gresley XT
Military|Mammoth|'92 Patriot
Sedan|Schyster|'85 Woodland
Pickup|Vapid|Sandking XL
Bikes|Western|Zombie Bobber
Utility|Maibatsu|'82 Caddy
SUV|Vapid|Montagne
Muscle|Vapid|'65 Dominator
Watercraft|Seashark|Sedna
Sedan|Declasse|'95 Impaler SZ
Coupe|Fathom|FR36
Coupe|Ascot|Paragon
Watercraft|Crest|Kayak
Muscle|Vapid|Dominator GT
Bikes|Nagasaki|Street Blazer
SUV|Karin|Allander
Coupe|Maibatsu|Penumbra
SUV|Annis|'95 Hellion
Aircraft|Buckingham|Swift
Vans|Bravado|Sojourn
Sedan|BF|Greta
Sedan|Bravado|'07 Buffalo
Emergency|Dingus|Garda
Watercraft|Rugger|Rhode
Coupe|Imponte|'82 Ruiner
Sedan|Ocelot|Jugular
Pickup|Vapid|Caracara 4x4
Bikes|Del Perro|Scorcher
Sedan|Declasse|'80 Impaler
Transport|Whiffler|Bus
SUV|Canis|Kamacho
Vans|Osprey|'78 Journey
Muscle|Albany|'59 Devanity
Sports|Übermacht|'85 Sentinel
Military|Hauners|Cargobob
Muscle|Declasse|'74 Vamos
SUV|Vapid|Aleutian
Off-road|Vapid|'67 Dominator Buggy
Pickup|Bravado|Bison
Sedan|Bravado|Bogan"""
WEAPONS={
"Gear":"Gas Can|Football|Metal Detector|Wheee Disc|Flash Grenade|Basketball|Binoculars|Molotov|Proximity Mine|Thrown Item|Sticky Bomb|Camera|Volleyball|Flashlight|Frag Grenade|Fishing Rod",
"Melee":"Crowbar|Golf Club|Pool Cue|Machete|Tennis Racket|Baton|Switchblade|Baseball Bat|Brass Knuckles|Hunting Knife|EDC Knife|Sledgehammer|Claw Hammer",
"Sidearm":"Duke Mustang .357|Zhang Wu Type 9|Wortham W-10|Schlamm DRX|Deever Tech DSG|Coil Shocker|Duke 1922|Klose K17|Scorpio Nipper .38|Wortham WCR1|Hawk & Little Morgan|Arras Flasher|Girardi ES9|Fairview Kalinga .50|Scorpio Akulus|Hawk & Little .38",
"Long gun":"Goodwin LMG 6|Wortham W-22|Fortune & Son Moreland 850|Vom Feuer VF5|Hillinger M306|AdB FRA|AdB PD-90|Shrewsbury Drifter|AdB M350|Fairview FF-SR|Goodwin Comshot 12|Girardi AZ1200|Hillinger Boomer|Mason & Keen Longshot|Kozlov KZ-59|Fortune & Son Laird 350|Girardi Super400|Hauners H-AT|Duke 556|Vom Feuer VF-G1|Hillinger Heathen|Fairview FF-50|Hawk & Little Mediator|Arras Bullhead|Kozlov KVGA-12|Deever Tech GLR40|Wortham W-14|Schlamm DW-9|BZI Vatra|Shrewsbury SM-69"
}
def slug(s):
    s=unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+","-",s).strip("-")
def name_for(make,model):
    if not make:return model
    m=re.match(r"^('(\d\d)) (.+)$",model)
    return f"{m[1]} {make} {m[3]}" if m else make+" "+model
def main():
    path=ROOT/"data/entities.json"
    data=json.loads(path.read_text(encoding="utf-8"))
    rows=data["records"]; used={r["id"] for r in rows}
    byname={(r["category"],slug(r["displayName"])):r for r in rows}
    # Existing official Enduro label omits its model year. Keep both until identity is established.
    added=collections.Counter(); skipped=collections.Counter()
    def add(cat,name,cls,make="",model=""):
        key=(cat,slug(name))
        if key in byname:
            skipped[cat]+=1
            return
        ident=cat+"/"+key[1]
        if ident in used:
            ident+="-"+slug(cls)
        if ident in used:return
        url="https://vi.plebmasters.de/"+cat
        e={"url":url,"accessedAt":DAY,"level":"community-listed","locator":(model or name)+(f" / {make}" if make else "")+" / "+cls,"supports":["displayName","presence","recordType","gameClass"]}
        r={"id":ident,"slug":ident.split("/")[1],"category":cat,"displayName":name,"aliases":[],"internalName":None,"hash":None,"gameVersion":None,"availability":None,"evidenceLevel":"community-listed","presence":{"status":"community-listed","evidence":[e]},"technicalIdentification":None,"toolCompatibility":None,"rights":{"basis":"minimal-factual-metadata","note":"Factual catalog label and classification; credit Pleb Masters: VI (https://vi.plebmasters.de/). No media or source prose reproduced."},"pedKind":None,"gameClass":cls,"description":"Community catalog entry; runtime identity and official confirmation have not been established.","recordType":"community-catalog-label"}
        rows.append(r);used.add(ident);byname[key]=r;added[cat]+=1
    for line in VEHICLES.splitlines():
        cls,make,model=line.split("|")
        add("vehicles",name_for(make,model),cls,make,model)
    for cls, names in WEAPONS.items():
        for name in names.split("|"):add("weapons",name,cls)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Added",dict(added),"matched",dict(skipped),"totals",dict(collections.Counter(r["category"] for r in rows)))
if __name__=="__main__":main()
