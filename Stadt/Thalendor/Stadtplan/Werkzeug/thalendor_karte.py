# Thalendor: Skizze von oben und anklickbare Karte (Fassung 2: Altstadt in der Flussschleife).
# Aufruf: python3 thalendor_karte.py [Ausgabeordner]
# Erzeugt: Thalendor-Skizze-von-oben.svg (mit Legende) und Thalendor-Karte-anklickbar.html
import math, random, sys, json, os
random.seed(23)
HERE=os.path.dirname(os.path.abspath(__file__))
OUTDIR=sys.argv[1] if len(sys.argv)>1 else HERE
MW,MH=2400,2750                    # Kartenfläche
def dist_seg(p,a,b):
    (px,py),(ax,ay),(bx,by)=p,a,b
    dx,dy=bx-ax,by-ay; L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-(ax+t*dx),py-(ay+t*dy))
def dist_poly(p,pl): return min(dist_seg(p,pl[i],pl[i+1]) for i in range(len(pl)-1))
def inpoly(p,poly):
    x,y=p; c=False; n=len(poly)
    for i in range(n):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
        if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def path(pl,close=False): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x,y in pl)+(" Z" if close else "")
def smooth(pl):
    d=f"M{pl[0][0]:.1f},{pl[0][1]:.1f}"
    for i in range(len(pl)-1):
        p0=pl[max(i-1,0)]; p1=pl[i]; p2=pl[i+1]; p3=pl[min(i+2,len(pl)-1)]
        c1=(p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2=(p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d+=f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d
def dense(pl,n=8):
    out=[]
    for i in range(len(pl)-1):
        p0=pl[max(i-1,0)]; p1=pl[i]; p2=pl[i+1]; p3=pl[min(i+2,len(pl)-1)]
        for k in range(n):
            t=k/n; t2=t*t; t3=t2*t
            out.append(tuple(0.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0,1)))
    out.append(pl[-1]); return out
def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)

# ---------------- Geometrie ----------------
# Altstadt (Christophs Stadtbild): Oval auf dem Hügel in der Flussschleife, eigene alte Mauer
AX,AY,ARX,ARY=1050,1560,290,250
OX,OY=20,600                         # Versatz der Altstadt gegenüber Fassung 1
def alt_val(p): return ((p[0]-AX)/ARX)**2+((p[1]-AY)/ARY)**2
def in_alt(p): return alt_val(p)<1
def apt(t,d=0):
    a=math.radians(t); return (AX+(ARX+d)*math.sin(a), AY-(ARY+d)*math.cos(a))
def abear(p): return math.degrees(math.atan2(p[0]-AX, AY-p[1]))%360
def sh(pl): return [(x+OX,y+OY) for x,y in pl]
def shr(r): return (r[0]+OX,r[1]+OY,r[2],r[3])
ALT=[apt(t) for t in range(0,360,3)]
LINDENTOR=apt(0); BRUECKENTOR=apt(225); SICHELPF=apt(90)
T1L=sh([(752,892),(860,882),(985,900)]); T1R=sh([(1075,900),(1200,902),(1312,898)])
T2L=sh([(763,1050),(900,1040),(985,1048)]); T2R=sh([(1075,1048),(1200,1040),(1297,1050)])
# Ringmauer: unregelmäßiges Vieleck
NORDTOR=(1050,428); WEHR_O=(560,1000); WEHR_U=(1790,1065)
WALL=[NORDTOR,(1250,440),(1400,490),(1540,640),(1620,860),WEHR_U,(1950,1120),(2020,1265),(2010,1495),(1770,2060),(1150,2250),(900,2240),(560,2170),(350,1640),(340,1400),(335,1140),WEHR_O,(620,800),(720,580),(880,460)]
WALLC=WALL+[WALL[0]]
SEETOR=lerp((2020,1265),(2010,1495),0.5); SUEDTOR=lerp((1150,2250),(900,2240),0.48); MUEHLENTOR=lerp((350,1640),(340,1400),0.5)
def in_wall(p,m=0): return inpoly(p,WALL) and (m==0 or dist_poly(p,WALLC)>m)
# Silbra: von Nordwesten, in einer Schleife westlich, südlich und östlich um die Altstadt, dann nach Osten zum See
river_in=[WEHR_O,(640,1090),(675,1300),(690,1500),(735,1700),(860,1840),(1040,1888),(1230,1862),(1370,1765),(1425,1600),(1430,1430),(1475,1255),(1590,1130),WEHR_U]
river_n=[(140,-20),(230,300),(380,700),WEHR_O]
river_e=[WEHR_U,(1920,1030),(2120,1050),(2420,1100)]
RIV=dense(river_in)
NWALL=[(1620,860),(1540,640),(1400,490),(1250,440),NORDTOR,(880,460),(720,580),(620,800)]
PEN=RIV+NWALL                         # Halbinsel in der Schleife samt Nordstadt
GC=(1090,900)
def outw(p,d):
    dx,dy=p[0]-GC[0],p[1]-GC[1]; L=math.hypot(dx,dy); return (p[0]+dx/L*d,p[1]+dy/L*d)
VORWERK=(1050,346)
BR_STEIN=sh([(812,1150),(764,1198)]); BR_SEE=[(1396,1558),(1458,1554)]; BR_WEHR=[(630,1206),(690,1192)]; BR_GERB=[(1424,1345),(1484,1335)]
squares={
 'Marktplatz':shr((970,915,120,90)),'Hallenplatz':shr((1130,850,80,42)),'Brauhof':shr((866,938,40,44)),
 'Festplatz':shr((955,1072,150,82)),'Tempelhof':shr((925,790,36,40)),
 'Seeplatz':(1900,1392,70,52),'Mühlenplatz':(470,1500,64,46),'Fischmarkt':(1180,1960,76,52),'Südplatz':(1000,2170,60,46),
}
KORNMARKT=[(1034,540),(1066,540),(1108,800),(992,800)]     # langer, keilförmiger Markt
kornstr=[NORDTOR,(1046,640),(1052,850),(1050,1100),LINDENTOR]
linden=[LINDENTOR,(1050,1515)]
festg=[(1050,1605),(1050,1672)]
brueckg=[(975,1718),(900,1730),BRUECKENTOR,BR_STEIN[1]]
sichelg=[SICHELPF,(1220,1562),(1110,1560)]
seeg=[SICHELPF,(1428,1556),(1600,1490),(1800,1425),SEETOR]
muehlw=[MUEHLENTOR,(480,1590),(640,1730),BR_STEIN[1]]
suedstr=[SUEDTOR,(1010,2110),(900,1960),(790,1812)]
uferw=[(790,1812),(900,1905),(1050,1942),(1250,1914),(1400,1805),(1472,1640),(1478,1545)]
laub_w=[(930,868),(928,1100),(934,1262)]; laub_e=[(1170,868),(1172,1100),(1166,1262)]
quer1=[(700,1000),(930,992),(1170,992),(1420,1012),(1560,1000)]
quer2=[(690,1192),(800,1140),(930,1130),(1170,1130),(1300,1180),(1424,1345)]
streets=[(kornstr,13),(linden,12),(festg,9),(brueckg,9),(sichelg,8),(seeg,9),(muehlw,9),(suedstr,10),(uferw,8),(laub_w,9),(laub_e,9),(quer1,7),(quer2,7)]
lanes=[
 [(880,470),(900,640),(905,850)],[(1220,452),(1200,640),(1195,850)],                 # Kornhöfe
 [(720,600),(905,640),(1200,640),(1500,650)],[(650,800),(905,790)],[(1195,790),(1590,800)],
 [(1360,500),(1380,790),(1400,1012)],[(760,580),(770,800),(780,1000)],
 [(905,850),(1195,850)],[(700,1000),(650,880)],
 [(1330,870),(1330,1100),(1300,1180)],[(1400,1012),(1480,1190)],[(1560,1000),(1640,1010)],   # Speicherufer
 [(780,1000),(800,1140)],[(934,1262),(1050,1278),(1166,1262)],                          # Lauben
 [(502,1500),(520,1320),(630,1206)],[(502,1546),(490,1700),(560,1860)],[(534,1523),(640,1470)],  # Mühlenviertel
 [(380,1420),(470,1523)],[(520,1320),(470,1190),(560,1060)],[(490,1700),(400,1700)],[(640,1730),(600,1900),(690,2060)],
 [(900,1960),(1050,2020),(1180,1990)],[(1218,2012),(1240,2110),(1150,2200)],            # Unterstadt
 [(1010,2110),(1240,2110),(1420,2020),(1540,1900)],[(1010,2110),(800,2090),(690,2060)],
 [(1050,1942),(1060,2040),(1100,2110)],[(790,1812),(760,1950),(800,2090)],[(1400,1805),(1420,2020)],
 [(1600,1490),(1620,1640),(1600,1780)],[(1478,1545),(1560,1425),(1484,1335)],           # Gerbergasse
 [(1560,1425),(1700,1300),(1800,1290),(1935,1250)],[(1472,1640),(1620,1640),(1780,1620),(1900,1590)],[(1600,1780),(1540,1900)],[(1700,1300),(1640,1180)],
 [(1800,1290),(1800,1425),(1780,1620),(1740,1800),(1640,1960)],[(1600,1780),(1740,1800)],[(1935,1444),(1900,1590),(1820,1790)],[(1800,1290),(1840,1160)],[(1540,1900),(1640,1960),(1560,2060)],
 [(690,2060),(620,2110)],[(400,1700),(470,1880),(600,1900)],[(470,1190),(400,1180)],
]
lanes+=[sh(l) for l in ([(860,882),(940,830),(1030,820)],[(1030,790),(1130,800)],[(906,960),(970,960)],[(860,985),(900,1040)],[(1144,948),(1200,962)],[(1105,1110),(1200,1100),(1262,1080)],[(1030,1154),(1030,1200)])]
special={ # Nr: Rechteck
 1:shr((1150,770,40,74)),2:shr((852,786,68,44)),3:shr((1098,912,46,36)),4:shr((926,925,36,52)),5:shr((790,925,70,60)),6:shr((1068,1080,32,22)),
 9:(1074,836,46,30),      # Turmwache neben dem Stundenturm
 11:(1122,640,46,96),     # Kornhalle
 13:(1640,1640,54,40),    # Spital
 14:(1540,1440,34,26),    # Groms Schmiede
 15:(1600,1780,44,30),    # Schlachthaus
 17:(430,1640,44,32),     # Badehaus
 18:(1090,2060,48,34),    # Haus der Offenen Hand
}
STUNDENTURM=(1050,850)
LA,LB=(1482,1250),(1586,1136)                         # Uferlinie an der Kahnlände
speicher=[(lerp(LA,LB,i/4)[0]-44,lerp(LA,LB,i/4)[1]-42) for i in range(5)]   # Mittelpunkte der Fünf Speicher
mills=[(630,1170),(652,1300),(662,1430)]
greens=[(430,1340,84,48)]+[shr(r) for r in ((1262,1004,34,26),(884,1118,30,22),(1228,1120,28,24))]
FRIEDHOF=(1250,2400,150,90); ERNTEWIESE=(640,150,190,100)
# Laubenzeilen: lange Häuserzeilen mit Laubengängen an den drei Längsgassen
ROWS=[]
for sx in (930,1050,1170):
    for sd in (-1,1):
        y=872
        while y<1250:
            L=random.uniform(26,44)
            if y+L>1254: L=1254-y
            x0=sx+sd*7 if sd>0 else sx-7-22
            r=(x0,y,22,L)
            if not(any(abs((y+L/2)-q)<L/2+7 for q in (992,1131))) and not(sx==1050 and y<905) and L>12: ROWS.append((r,sd))
            y+=L+1.5
def in_rect(p,r,m=0):
    x,y=p; return r[0]-m<=x<=r[0]+r[2]+m and r[1]-m<=y<=r[1]+r[3]+m

def district(p,hit=False):
    x,y=p
    if not in_wall(p, 0 if hit else 26): return None
    if in_alt(p):
        if y<897+OY: return 'lindenallee'
        if y<1046+OY: return 'markt'
        return 'festplatz'
    if inpoly(p,PEN):
        if y>1330 or alt_val(p)<1.34:                  # Hang und Gärten der Halbinsel bleiben grün
            if not hit: return None
            if y>1046+OY: return 'festplatz'
            if y>897+OY: return 'markt'
            if y>1330: return 'lindenallee'
        if y<850: return 'korn'
        return 'laende' if x>1275 else 'lauben'
    b=abear(p)
    if b>=222: return 'muehlen'
    if b>=135: return 'unter'
    if x>1800 and y<1605: return 'fischer'
    return 'gerber'
conf={
 'lindenallee':(21,(12,17),3,['#b5533c','#c46249','#a8482f']),
 'markt':(19,(11,15),3,['#c9744e','#d38457','#bd6a42']),
 'festplatz':(19,(10,15),3,['#c98d5e','#8f8fa3','#d9b36a','#b5533c']),
 'korn':(27,(15,22),3,['#b79a72','#a98d66','#c2a57c']),
 'lauben':(19,(11,15),1,['#b9b08f','#c6bd9b','#aaa180']),
 'laende':(23,(13,18),3,['#a5694a','#b37756','#975d40']),
 'muehlen':(22,(12,17),3,['#cdb67c','#d9c38c','#bda56b']),
 'gerber':(20,(10,15),3,['#8c6f55','#997b5f','#7f644c']),
 'fischer':(21,(11,16),3,['#7d8f96','#8b9ca2','#70838a']),
 'unter':(19,(10,14),4,['#9a8f86','#a89c92','#8b8077']),
}
EXTRA=[]
def blocked(p,s):
    for pl,w in streets:
        if dist_poly(p,pl)<w/2+s/2+2: return True
    for pl in lanes:
        if dist_poly(p,pl)<3+s/2+1: return True
    if dist_poly(p,RIV)<15+s/2: return True
    if abs(alt_val(p)-1)<0.11: return True
    for pl in (T1L,T1R,T2L,T2R):
        if dist_poly(p,pl)<5+s/2: return True
    for r in list(squares.values())+list(special.values())+greens+EXTRA+[r for r,_ in ROWS]:
        if in_rect(p,r,s/2+3): return True
    if inpoly(p,KORNMARKT) or dist_poly(p,KORNMARKT+[KORNMARKT[0]])<s/2+3: return True
    if math.hypot(p[0]-STUNDENTURM[0],p[1]-STUNDENTURM[1])<24+s/2: return True
    for m in mills:
        if math.hypot(p[0]-m[0],p[1]-m[1])<18+s/2: return True
    for c in speicher:
        if math.hypot(p[0]-c[0],p[1]-c[1])<30+s/2: return True
    if dist_seg(p,LA,LB)<34+s/2: return True
    return False

# ---------------- Daten der Viertel ----------------
def it(name,text,pos,rect=None,kind='g',lab='r',shape=None):
    return dict(name=name,text=text,pos=pos,rect=rect,kind=kind,lab=lab,shape=shape)
exec(open(os.path.join(HERE,'thalendor_daten.py'),encoding='utf-8').read())
for d in D:
    if d.get('alt'):                                   # Altstadt-Koordinaten stammen aus Fassung 1
        d['bbox']=shr(d['bbox'])
        for i in d['items']:
            i['pos']=(i['pos'][0]+OX,i['pos'][1]+OY)
            if i['rect']: i['rect']=shr(i['rect'])
EXTRA[:]=[i['rect'] for d in D for i in d['items'] if i['rect'] and not d.get('vor')]

houses=[]
for name,(cell,(smin,smax),jit,cols) in conf.items():
    y=400
    while y<2290:
        x=300
        while x<2060:
            p=(x+random.uniform(-jit,jit)+cell/2, y+random.uniform(-jit,jit)+cell/2)
            if district(p)==name:
                w=random.uniform(smin,smax); h=random.uniform(smin,smax); s=max(w,h)
                if not blocked(p,s):
                    if name in('lindenallee','markt','festplatz'): rot=abear(p)+random.uniform(-8,8)
                    elif name=='unter': rot=random.uniform(0,90)
                    elif name=='korn': rot=random.choice([0,0,5,-5])
                    elif name=='lauben': rot=0
                    elif name=='laende': rot=-42+random.uniform(-6,6)
                    elif name=='muehlen': rot=random.uniform(-14,14)
                    elif name=='fischer': rot=random.uniform(-10,10)
                    else: rot=abear(p)+random.uniform(-12,12)
                    houses.append((name,p[0],p[1],w,h,rot,random.choice(cols)))
            x+=cell
        y+=cell
counts={}
for h in houses: counts[h[0]]=counts.get(h[0],0)+1
counts['lauben']=counts.get('lauben',0)+len(ROWS)*2      # eine Zeile steht für zwei schmale Häuser

# Umland
C0=(1090,1350)
def cbear(x,y): return math.degrees(math.atan2(x-C0[0], C0[1]-y))%360
def dwall(p): return dist_poly(p,WALLC)
roads_out=[
 ([(1050,312),(1050,220),(1035,100),(1050,-10)],22),
 ([MUEHLENTOR,(240,1560),(120,1600),(-10,1620)],16),
 ([SEETOR,(2130,1360),(2270,1330),(2420,1335)],16),
 ([SUEDTOR,(1020,2400),(1045,2580),(1035,2760)],18),
]
def near_out(p,m):
    for pl,w in roads_out:
        if dist_poly(p,pl)<w/2+m: return True
    return dist_poly(p,river_n)<m+14 or dist_poly(p,river_e)<m+14
trees=[]
for i in range(4200):
    x=random.uniform(0,640); y=random.uniform(1020,2460)
    if inpoly((x,y),WALL): continue
    d=dwall((x,y))
    if d<70+abs(math.sin(y/37))*40: continue
    if x>330+ (y-1020)*0.12 and y<1250: continue
    if x>420 and y<1900: continue
    if dist_poly((x,y),roads_out[1][0])<26: continue
    if y>2100 and x>250+(2460-y)*0.9: continue
    trees.append((x,y,random.uniform(8,13)))
trees.sort(key=lambda t:t[1])
def in_forest(x,y): return x<470 and 980<y<2480
fields=[]
for i in range(900):
    x=random.uniform(50,MW-50); y=random.uniform(50,MH-50)
    if inpoly((x,y),WALL) or dwall((x,y))<105 or in_forest(x,y): continue
    w=random.uniform(70,130); h=random.uniform(46,84)
    if near_out((x,y),max(w,h)/2): continue
    if in_rect((x,y),FRIEDHOF,90) or in_rect((x,y),ERNTEWIESE,90): continue
    if x>MW-290 and y<340: continue
    if x>MW-420 and y>MH-150: continue
    if math.hypot(x-VORWERK[0],y-VORWERK[1])<120: continue
    if any(math.hypot(x-f[0],y-f[1])<118 for f in fields): continue
    fields.append((x,y,w,h,random.uniform(-25,25),random.choice(['#e6d283','#dcc670','#d3d08c','#e9d996'])))
farms=[]
for (fx,fy,*_) in fields[::3]:
    for k in range(random.randint(2,4)): farms.append((fx+random.uniform(-60,60),fy+random.uniform(-52,52)))
farms=[f for f in farms if not near_out(f,14) and not inpoly(f,WALL) and dwall(f)>70]
vorst=[]
for i in range(80):
    x=random.uniform(915,1190); y=random.uniform(110,290)
    if abs(x-1045)<26 or math.hypot(x-VORWERK[0],y-VORWERK[1])<62: continue
    vorst.append((x,y,'#b79a72'))
for i in range(50):
    x=random.uniform(900,1160); y=random.uniform(2290,2420)
    if dist_poly((x,y),roads_out[3][0])<22 or dwall((x,y))<34: continue
    vorst.append((x,y,'#9a8f86'))
for i in range(34):
    x=random.uniform(2110,2290); y=random.uniform(1420,1590)
    vorst.append((x,y,'#8c6f55'))

LEGENDE=[(1,'Große Festhalle'),(2,'Tempel mit dem hohen Turm'),(3,'Gasthaus „Zur Sichel“'),(4,'Ährenhaus (Rathaus)'),(5,'Brauerei Glutfaust'),(6,'Bühne auf dem Festplatz'),(7,'Lindentor (altes Haupttor)'),(8,'Steinbrücke'),(9,'Stundenturm und Stadtwache'),(10,'Die Fünf Speicher'),(11,'Kornhalle am Kornmarkt'),(12,'Die Drei Mühlen'),(13,'Spital'),(14,'Schmiede von „Eisenhand“ Grom'),(15,'Schlachthaus'),(16,'Kahnlände (Flusshafen)'),(17,'Badehaus „Zum Warmen Zuber“'),(18,'Haus der Offenen Hand'),(19,'Friedhof „Stiller Garten“'),(20,'Erntewiese'),(21,'Nordtor mit Vorwerk')]
BADGE={1:(1190,1407),2:(906,1408),3:(1141,1530),4:(964,1551),5:(845,1555),6:(1104,1691),7:(1084,1296),8:(786,1760),9:(1116,878),10:(1466,1136),11:(1145,688),13:(1667,1660),14:(1557,1453),15:(1622,1795),16:(1560,1205),17:(452,1656),18:(1114,2077),19:(1325,2445),20:(735,200),21:(1104,360)}

def build(karte):
    """karte=False: Skizze mit Legende. karte=True: Grundlage der anklickbaren Karte."""
    W,H=(MW,MH) if karte else (MW+650,MH)
    o=[]; A=o.append
    extra='id="map" role="img" aria-label="Karte von Thalendor" font-family="Alegreya, Liberation Serif, DejaVu Serif, Georgia, serif"' if karte else f'width="{W}" height="{H}" font-family="Liberation Serif, DejaVu Serif, serif"'
    A(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" {extra}>')
    A('''<defs>
<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="4" seed="5"/><feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.33  0 0 0 0 0.15  0 0 0 0.22 0"/></filter>
<pattern id="furche" width="9" height="9" patternUnits="userSpaceOnUse"><path d="M0 4.5 H9" stroke="#a8914a" stroke-width="1" opacity=".55"/></pattern>
<clipPath id="hangclip"><rect x="0" y="1318" width="2400" height="700"/></clipPath>
<style>
.lab{paint-order:stroke;stroke:#f3e6c4;stroke-width:7px;stroke-linejoin:round;fill:#2d2114}
.dist{font-size:32px;font-style:italic;font-weight:bold;letter-spacing:3px;text-anchor:middle}
.dist2{font-size:22px;font-style:italic;font-weight:bold;letter-spacing:2px;text-anchor:middle}
.sq{font-size:20px;font-weight:bold;text-anchor:middle}
.gate{font-size:23px;font-weight:bold}
.sm{font-size:18px;font-style:italic}
.out{font-size:28px;font-style:italic;fill:#4a3a22;text-anchor:middle;paint-order:stroke;stroke:#ead9ae;stroke-width:6px}
.num{font-size:19px;font-weight:bold;fill:#fff;text-anchor:middle;font-family:Liberation Sans, DejaVu Sans, sans-serif}
.leg{font-size:25px;fill:#2d2114}
</style></defs>''')
    A(f'<rect width="{W}" height="{H}" fill="#ead9ae"/>')
    A(f'<rect width="{W}" height="{H}" fill="#c9cf94" opacity=".45"/>')
    A(f'<rect width="{W}" height="{H}" filter="url(#paper)"/>')
    A('<path d="M0,980 L300,1010 L330,1200 L300,1500 L330,1800 L420,2000 L600,2200 L520,2480 L0,2520 Z" fill="#9db06e" opacity=".6"/>')   # Mühlenwald
    for (x,y,w,h,rot,col) in fields:
        A(f'<g transform="rotate({rot:.0f} {x:.0f} {y:.0f})"><rect x="{x-w/2:.0f}" y="{y-h/2:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{col}" stroke="#a8914a" stroke-width="1.5"/><rect x="{x-w/2:.0f}" y="{y-h/2:.0f}" width="{w:.0f}" height="{h:.0f}" fill="url(#furche)"/></g>')
    for pl,w in roads_out: A(f'<path d="{smooth(pl)}" stroke="#c9b07a" stroke-width="{w}" fill="none"/>')
    def water(d,w):
        A(f'<path d="{d}" stroke="#5f93b8" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" stroke="#a9cde3" stroke-width="{w-10}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    for pl in (river_n,river_e): water(smooth(pl),32)
    for (x,y) in farms: A(f'<rect x="{x:.0f}" y="{y:.0f}" width="15" height="12" fill="#b5533c" stroke="#4a3826" stroke-width="1"/>')
    for (x,y,c) in vorst: A(f'<rect x="{x:.0f}" y="{y:.0f}" width="15" height="12" fill="{c}" stroke="#4a3826" stroke-width="1"/>')
    for (x,y,r) in trees: A(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="#6f8f55" stroke="#3f5a35" stroke-width="1.4"/>')
    x,y,w,h=ERNTEWIESE; A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#b7cc8a" stroke="#6f8648" stroke-width="2.5" stroke-dasharray="9 6"/>')
    x,y,w,h=FRIEDHOF; A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#c7cf9e" stroke="#6b5636" stroke-width="2"/>')
    for i in range(32):
        gx=x+14+(i%8)*17; gy=y+12+(i//8)*19
        A(f'<path d="M{gx},{gy} v10 M{gx-4},{gy+3} h8" stroke="#4a3826" stroke-width="1.6"/>')
    # Stadtboden
    A(f'<path d="{path(WALL,True)}" fill="#efe2bf"/>')
    # Hang der Halbinsel: Gärten zwischen Alter Mauer und Fluss
    A(f'<path d="{path(PEN,True)}" fill="#c3cf95" opacity=".85" clip-path="url(#hangclip)"/>')
    A(f'<ellipse cx="{AX}" cy="{AY}" rx="{ARX+34}" ry="{ARY+34}" fill="#c3cf95"/>')
    for t in range(0,360,4):
        x1,y1=apt(t,8); x2,y2=apt(t,26 if t%8 else 32)
        A(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#7d8a55" stroke-width="1.5"/>')
    for (gx,gy) in ((1395,1470),(1388,1660),(1300,1800),(1150,1850),(950,1846),(742,1560),(735,1440),(1392,1400)):
        A(f'<circle cx="{gx}" cy="{gy}" r="7" fill="#7fa35c" stroke="#3f5a35" stroke-width="1.3"/><circle cx="{gx+13}" cy="{gy+9}" r="6" fill="#7fa35c" stroke="#3f5a35" stroke-width="1.3"/>')
    A(f'<ellipse cx="{AX}" cy="{AY}" rx="{ARX}" ry="{ARY}" fill="#f1e3bb"/>')
    water(smooth(river_in),32)
    for (x,y,w,h) in greens: A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2"/>')
    # Gassen und Straßen
    for pl in lanes: A(f'<path d="{smooth(pl)}" stroke="#d8c38f" stroke-width="6" fill="none" stroke-linecap="round"/>')
    for pl,w in streets: A(f'<path d="{smooth(pl)}" stroke="#cdb57c" stroke-width="{w}" fill="none" stroke-linecap="round"/>')
    A(f'<path d="{path(KORNMARKT,True)}" fill="#d9c48e" stroke="#8a7650" stroke-width="2"/>')
    for n,(x,y,w,h) in squares.items(): A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#d9c48e" stroke="#8a7650" stroke-width="2"/>')
    for (a,b) in (BR_STEIN,BR_SEE,BR_WEHR,BR_GERB):
        A(f'<path d="{path([a,b])}" stroke="#2d2114" stroke-width="19"/><path d="{path([a,b])}" stroke="#bfb39c" stroke-width="14"/>')
    A(f'<path d="{path([NORDTOR,(1050,372)])}" stroke="#2d2114" stroke-width="32"/><path d="{path([NORDTOR,(1050,372)])}" stroke="#e6d7ae" stroke-width="20"/>')   # Torzwinger
    # Häuser
    for (name,x,y,w,h,rot,col) in houses:
        A(f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" stroke="#4a3826" stroke-width="1" transform="rotate({rot:.0f} {x:.1f} {y:.1f})"/>')
    # Laubenzeilen
    for k,((x,y,w,h),sd) in enumerate(ROWS):
        col=['#b9b08f','#c6bd9b','#aaa180','#bfb596'][k%4]
        A(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h:.1f}" fill="{col}" stroke="#4a3826" stroke-width="1"/>')
        lx=x if sd>0 else x+w-5
        A(f'<rect x="{lx:.1f}" y="{y:.1f}" width="5" height="{h:.1f}" fill="#e9dfc0" stroke="#4a3826" stroke-width=".7"/>')
    # Brunnen in der Kornstraße
    for by in (930,1062,1222): A(f'<circle cx="1050" cy="{by}" r="5" fill="#a9cde3" stroke="#2d2114" stroke-width="1.8"/>')
    # Linden
    lind=sh([(1030+s*15,yy) for yy in range(796,912,19) for s in (-1,1)]+[(978,921),(1082,921),(978,999),(1082,999),(962,1080),(1098,1148),(962,1148),(940,800),(940,822),(1140,858),(1200,858)])
    lind+=[(1022,575),(1078,575),(1010,650),(1090,650),(1004,730),(1096,730)]
    for (x,y) in lind: A(f'<circle cx="{x}" cy="{y}" r="6.5" fill="#7fa35c" stroke="#3f5a35" stroke-width="1.4"/>')
    for yy in range(738,790,7): A(f'<line x1="{1018+OX}" y1="{yy+OY}" x2="{1042+OX}" y2="{yy+OY}" stroke="#6b5636" stroke-width="2"/>')
    for yy in (1040,1046,1052): A(f'<line x1="{1019+OX}" y1="{yy+OY}" x2="{1041+OX}" y2="{yy+OY}" stroke="#6b5636" stroke-width="2"/>')
    for pl in (T1L,T1R,T2L,T2R): A(f'<path d="{smooth(pl)}" fill="none" stroke="#6b5a45" stroke-width="5" stroke-linecap="round"/>')
    # Wichtige Gebäude
    for n,(x,y,w,h) in special.items(): A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')
    def R(x,y,w,h,f,sw=2): A(f'<rect x="{x+OX}" y="{y+OY}" width="{w}" height="{h}" fill="{f}" stroke="#2d2114" stroke-width="{sw}"/>')
    R(1196,800,20,30,'#8d6a4a')                                                             # Scheune am Hallenhof
    A(f'<circle cx="{842+OX}" cy="{808+OY}" r="13" fill="#5f5a52" stroke="#2d2114" stroke-width="3"/><circle cx="{842+OX}" cy="{808+OY}" r="5" fill="#2d2114"/>')  # Tempelturm
    R(1122,902,16,16,'#5f5a52',2.5)                                                         # Turm der Sichel
    for (cx_,cy_) in ((802,1000),(822,1004),(842,1000)): A(f'<circle cx="{cx_+OX}" cy="{cy_+OY}" r="7" fill="#b98a55" stroke="#2d2114" stroke-width="1.8"/>')
    sx,sy=STUNDENTURM
    A(f'<rect x="{sx-15}" y="{sy-15}" width="30" height="30" fill="#5f5a52" stroke="#2d2114" stroke-width="3"/><circle cx="{sx}" cy="{sy}" r="8" fill="#f3e6c4" stroke="#2d2114" stroke-width="2"/><path d="M{sx},{sy} v-6 M{sx},{sy} h4" stroke="#2d2114" stroke-width="1.6"/>')
    for (cx_,cy_) in speicher: A(f'<rect x="{cx_-11:.0f}" y="{cy_-24:.0f}" width="22" height="48" fill="#7a3b2e" stroke="#2d2114" stroke-width="2" transform="rotate(-42 {cx_:.0f} {cy_:.0f})"/>')
    qa=(LA[0]-13,LA[1]-12); qb=(LB[0]-13,LB[1]-12)
    A(f'<path d="{path([qa,qb])}" stroke="#2d2114" stroke-width="15"/><path d="{path([qa,qb])}" stroke="#8a7a66" stroke-width="10"/>')    # Kahnlände
    for t in (0.2,0.5,0.8):
        kx,ky=lerp(LA,LB,t); A(f'<ellipse cx="{kx+3:.0f}" cy="{ky+3:.0f}" rx="13" ry="4.5" fill="#8d6a4a" stroke="#2d2114" stroke-width="1.5" transform="rotate(-47 {kx+3:.0f} {ky+3:.0f})"/>')
    for (x,y) in mills:
        A(f'<rect x="{x-11}" y="{y-9}" width="22" height="18" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/><circle cx="{x+17}" cy="{y}" r="7.5" fill="none" stroke="#2d2114" stroke-width="2.5"/>')
    A(f'<circle cx="{1030+OX}" cy="{965+OY}" r="8" fill="#a9cde3" stroke="#2d2114" stroke-width="2.2"/>')
    R(1021,919,18,9,'#e2a93b',1.8)
    A(f'<path d="M{977+OX},{1003+OY} l8,-12 l8,12 z" fill="#7b5ea7" stroke="#2d2114" stroke-width="1.6"/>')
    mx,my=1030+OX,1118+OY
    A(f'<circle cx="{mx}" cy="{my}" r="5" fill="#fff" stroke="#2d2114" stroke-width="2"/><path d="M{mx},{my-14} v28 M{mx-14},{my} h28" stroke="#8a2d21" stroke-width="1.6"/>')
    zx,zy=985+OX,1134+OY
    A(f'<circle cx="{zx}" cy="{zy}" r="12" fill="#e8c23a" stroke="#2d2114" stroke-width="2"/><path d="M{zx},{zy-12} v24 M{zx-12},{zy} h24" stroke="#b8472e" stroke-width="2"/>')
    A(f'<path d="M{1004+OX},{1152+OY} l8,-12 l8,12 z" fill="#8f8f8f" stroke="#2d2114" stroke-width="1.6"/>')
    # Alte Mauer
    A(f'<path d="{path(ALT,True)}" fill="none" stroke="#4a3826" stroke-width="7" stroke-linejoin="round"/>')
    for t in range(20,360,24):
        if abs(t-90)<10 or abs(t-225)<10: continue
        x,y=apt(t); A(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>')
    # Ringmauer mit Türmen
    A(f'<path d="{path(WALL,True)}" fill="none" stroke="#2d2114" stroke-width="10" stroke-linejoin="round"/>')
    gates=[NORDTOR,SEETOR,SUEDTOR,MUEHLENTOR,WEHR_O,WEHR_U]
    tw=[]
    for i,p in enumerate(WALL):
        q=WALL[(i+1)%len(WALL)]; tw.append(p)
        L=math.hypot(q[0]-p[0],q[1]-p[1])
        if L>230: tw.append(lerp(p,q,0.5))
        if L>420: tw[-1]=lerp(p,q,1/3); tw.append(lerp(p,q,2/3))
    for (x,y) in tw:
        if min(math.hypot(x-g[0],y-g[1]) for g in gates)<40: continue
        A(f'<rect x="{x-12:.1f}" y="{y-12:.1f}" width="24" height="24" fill="#8d8474" stroke="#2d2114" stroke-width="3" transform="rotate(45 {x:.1f} {y:.1f})"/>')
    def gate(p,b,big=True):
        x,y=p; s=22 if big else 13
        A(f'<rect x="{x-s:.1f}" y="{y-s*0.7:.1f}" width="{2*s}" height="{s*1.4:.1f}" fill="#6b2f24" stroke="#2d2114" stroke-width="3" transform="rotate({b} {x:.1f} {y:.1f})"/>')
    gate(SEETOR,96); gate(SUEDTOR,182); gate(MUEHLENTOR,268)
    gate(BRUECKENTOR,225,False); gate(SICHELPF,90,False)
    # Nordtor: Torburg mit zwei Türmen, Torzwinger, davor das Vorwerk
    x,y=NORDTOR
    A(f'<rect x="{x-20}" y="{y-14}" width="40" height="34" fill="#6b2f24" stroke="#2d2114" stroke-width="3"/><rect x="{x-38}" y="{y-16}" width="20" height="32" fill="#8d8474" stroke="#2d2114" stroke-width="3"/><rect x="{x+18}" y="{y-16}" width="20" height="32" fill="#8d8474" stroke="#2d2114" stroke-width="3"/>')
    vx,vy=VORWERK
    A(f'<path d="M{vx-34},{vy+24} A36,36 0 1 1 {vx+34},{vy+24} Z" fill="#e6d7ae" stroke="#2d2114" stroke-width="7" stroke-linejoin="round"/>')
    A(f'<rect x="{vx-11}" y="{vy-40}" width="22" height="16" fill="#6b2f24" stroke="#2d2114" stroke-width="2.5"/><rect x="{vx+8}" y="{vy-4}" width="16" height="13" fill="#7a3b2e" stroke="#2d2114" stroke-width="2"/>')
    x,y=LINDENTOR
    A(f'<rect x="{x-15}" y="{y-10}" width="30" height="20" fill="#6b2f24" stroke="#2d2114" stroke-width="3"/><circle cx="{x-22}" cy="{y}" r="11" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/><circle cx="{x+22}" cy="{y}" r="11" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/>')
    for g in (WEHR_O,WEHR_U):
        A(f'<circle cx="{g[0]:.1f}" cy="{g[1]:.1f}" r="16" fill="#a9cde3" stroke="#2d2114" stroke-width="3"/><path d="M{g[0]-11:.1f},{g[1]:.1f} h22 M{g[0]:.1f},{g[1]-11:.1f} v22" stroke="#2d2114" stroke-width="2"/>')
    if not karte:
        def badge(n,x,y): A(f'<circle cx="{x}" cy="{y}" r="15" fill="#1f3a5f" stroke="#fff" stroke-width="2"/><text class="num" x="{x}" y="{y+6.5}">{n}</text>')
        for n,(x,y) in BADGE.items(): badge(n,x,y)
        for (x,y) in mills: badge(12,x-30,y)
    # ---- Beschriftung ----
    def T(cls,x,y,s,rot=None,anchor=None,fs=None):
        tr=f' transform="rotate({rot} {x} {y})"' if rot is not None else ''
        st=';'.join(([f'text-anchor:{anchor}'] if anchor else [])+([f'font-size:{fs}px'] if fs else []))
        st=f' style="{st}"' if st else ''
        A(f'<text class="lab {cls}" x="{x}" y="{y}"{tr}{st}>{s}</text>')
    T('dist',1340,600,'KORNHÖFE')
    T('dist',815,1075,'LAUBENVIERTEL',fs=26)
    T('dist',1470,940,'SPEICHERUFER',fs=26)
    T('dist',520,1250,'MÜHLENVIERTEL',rot=-80,fs=27)
    T('dist',1660,1700,'GERBERGASSE',fs=27)
    T('dist',1905,1330,'FISCHERVIERTEL',fs=22)
    T('dist',1130,2150,'UNTERSTADT')
    T('dist2',945,1355,'LINDENALLEE')
    T('dist2',1235,1612,'MARKTVIERTEL')
    T('dist2',1180,1780,'AM FESTPLATZ')
    T('sq',1050,1600,'Marktplatz'); T('sq',1032,1692,'Festplatz')
    T('sq',1050,790,'Kornmarkt'); T('sq',1935,1466,'Seeplatz'); T('sq',502,1562,'Mühlenplatz'); T('sq',1218,2030,'Fischmarkt')
    T('sm',1066,1180,'Kornstraße',rot=90,anchor='middle')
    T('sm',1640,1462,'Seegasse',rot=-22,anchor='middle')
    T('sm',940,2040,'Südstraße',rot=55,anchor='middle')
    T('sm',560,1650,'Mühlenweg',rot=38,anchor='middle')
    T('sm',1130,1868,'Silbra',anchor='middle')
    T('sm',1050,1838,'Alte Mauer',anchor='middle')
    T('sm',1098,858,'Stundenturm')
    T('gate',1100,420,'Nordtor')
    T('gate',2045,1372,'Seetor')
    T('gate',1075,2290,'Südtor')
    T('gate',315,1528,'Mühlentor',anchor='end')
    T('sm dup',1090,1290,'Lindentor')
    T('sm dup',775,1758,'Steinbrücke',anchor='end')
    T('sm dup',535,985,'Oberes Wehr',anchor='end')
    T('sm dup',1800,1030,'Kahnpforte')
    T('sm dup',1612,1222,'Kahnlände')
    def O(x,y,s,fs=None,anchor=None,cls='nm'):
        st=';'.join(([f'font-size:{fs}'] if fs else [])+([f'text-anchor:{anchor}'] if anchor else []))
        st=f' style="{st}"' if st else ''
        A(f'<text class="out {cls}" x="{x}" y="{y}"{st}>{s}</text>')
    O(190,1330,'MÜHLENWALD','30px;letter-spacing:4px')
    O(735,140,'Erntewiese')
    O(1250,215,'Vor dem Nordtor','24px')
    O(1325,2520,'Stiller Garten','24px')
    O(800,2400,'Vor dem Südtor','24px')
    O(2200,1640,'Fischerhütten','24px')
    O(1700,330,'Höfe am Stadtrand')
    O(250,520,'Silbra','22px')
    O(1140,40,'nach Hirsefurt ↑','22px','start','dir')
    O(20,1665,'← nach Baldir','22px','start','dir')
    O(MW-20,1300,'zum See →','22px','end','dir')
    O(1075,2725,'↓ nach Süden, Häfen nach Seranth','22px','start','dir')
    O(MW-20,1150,'Silbra, zum See →','22px','end','dir')
    A('<g transform="translate(2260,170)"><circle r="62" fill="#efe2bf" stroke="#2d2114" stroke-width="3"/><path d="M0,-52 L13,0 L0,52 L-13,0 Z" fill="#2d2114"/><path d="M0,-52 L13,0 L-13,0 Z" fill="#8a2d21"/><text y="-70" text-anchor="middle" font-size="34" font-weight="bold" fill="#2d2114">N</text></g>')
    A(f'<g transform="translate({MW-300},{MH-50})"><rect x="0" y="-12" width="118" height="12" fill="#2d2114"/><rect x="118" y="-12" width="118" height="12" fill="#efe2bf" stroke="#2d2114" stroke-width="2"/><rect x="0" y="-12" width="236" height="12" fill="none" stroke="#2d2114" stroke-width="2"/><text x="118" y="-22" text-anchor="middle" font-size="24" fill="#2d2114" class="lab">200 m (650 Fuß)</text></g>')
    if not karte:
        LX=MW+30
        A(f'<rect x="{LX-20}" y="30" width="{W-LX-10}" height="1600" rx="14" fill="#f3e6c4" stroke="#2d2114" stroke-width="3"/>')
        A(f'<text x="{LX+10}" y="100" font-size="58" font-weight="bold" fill="#2d2114">Thalendor</text>')
        A(f'<text x="{LX+10}" y="140" font-size="26" font-style="italic" fill="#4a3a22">Stadt des Fests der Goldenen Ähre, von oben</text>')
        y=205
        for n,s in LEGENDE:
            A(f'<circle cx="{LX+28}" cy="{y-9}" r="17" fill="#1f3a5f" stroke="#fff" stroke-width="2"/><text class="num" x="{LX+28}" y="{y-2}" style="font-size:20px">{n}</text><text class="leg" x="{LX+62}" y="{y}">{s}</text>')
            y+=44
        y+=16
        A(f'<line x1="{LX}" y1="{y-30}" x2="{W-50}" y2="{y-30}" stroke="#2d2114" stroke-width="2"/>')
        y+=14
        for sym,s in [
          (f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#2d2114" stroke-width="10"/><rect x="{LX+18}" y="YY" width="20" height="20" fill="#8d8474" stroke="#2d2114" stroke-width="3" transform="translate(0,-10)"/>','Ringmauer mit Turm'),
          (f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#4a3826" stroke-width="7"/>','Alte Mauer um die Altstadt'),
          (f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#6b2f24" stroke="#2d2114" stroke-width="3" transform="translate(0,-12)"/>','Tor oder Pforte'),
          (f'<circle cx="{LX+28}" cy="YY" r="11" fill="#a9cde3" stroke="#2d2114" stroke-width="3"/>','Wehr mit Gitter in der Silbra'),
          (f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5" transform="translate(0,-12)"/>','Wichtiges Gebäude'),
          (f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#d9c48e" stroke="#8a7650" stroke-width="2" transform="translate(0,-12)"/>','Platz'),
          (f'<rect x="{LX+10}" y="YY" width="36" height="24" rx="6" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2" transform="translate(0,-12)"/>','Garten oder Wiese'),
          (f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#e6d283" stroke="#a8914a" stroke-width="2" transform="translate(0,-12)"/>','Kornfeld'),
        ]:
            A(sym.replace('YY',str(y-9))); A(f'<text class="leg" x="{LX+62}" y="{y}">{s}</text>'); y+=42
        y+=10
        for k,s in enumerate(('Dachfarben zeigen die Viertel.','Das Oval in der Flussschleife ist die Altstadt','aus dem Stadtbild mit dem Fest.','Skizze, nicht maßstabsgenau bis aufs Haus.')):
            A(f'<text x="{LX}" y="{y+30*k}" font-size="22" font-style="italic" fill="#4a3a22">{s}</text>')
        A('</svg>')
    else:                                              # Rand außerhalb der Karte abdecken
        A(f'<path d="M-4000,-4000H{MW+4000}V{MH+4000}H-4000Z M0,0V{MH}H{MW}V0Z" fill="#ead9ae" fill-rule="evenodd" pointer-events="none"/>')
    return o,A

# ---------------- Ausgabe 1: Skizze ----------------
o,A=build(False)
open(os.path.join(OUTDIR,'Thalendor-Skizze-von-oben.svg'),'w',encoding='utf-8').write("\n".join(o))

# ---------------- Ausgabe 2: anklickbare Karte ----------------
o,A=build(True)
def hit(p):
    d=district(p,True)
    if d: return d
    x,y=p
    if not(8<x<MW-8 and 8<y<MH-8) or inpoly(p,WALL): return None
    dd=dwall(p)
    if dd<8 or dd>480: return None
    b=cbear(x,y)
    if b>=292 or b<62: return 'hoefe'
    if b<128: return 'see'
    if b<212: return 'suedtor'
    return 'wald'
S=4; paths={}
y=0
while y<MH:
    x=0; cur=None; x0=None
    while x<=MW+2:
        h=hit((x+S/2,y+S/2)) if x<MW else None
        if h!=cur:
            if cur: paths.setdefault(cur,[]).append(f"M{x0},{y}h{x-x0}v{S+0.6}h{-(x-x0)}z")
            cur=h; x0=x
        x+=S
    y+=S
A('<g id="hits">')
for d in D:
    A(f'<path class="hit" data-d="{d["id"]}" d="{" ".join(paths[d["id"]])}"><title>{d["name"]}</title></path>')
A('</g>')
KC={'g':'#7a3b2e','s':'#e2a93b','gr':'#9dbb74'}
for d in D:
    A(f'<g class="detail" data-d="{d["id"]}">')
    for i in d['items']:
        if i['rect']:
            x,y,w,h=i['rect']; rx=5 if i['kind']=='gr' else 0
            A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{KC.get(i["kind"],"#7a3b2e")}" stroke="#2d2114" stroke-width="2"/>')
    for n,i in enumerate(d['items'],1):
        x,y=i['pos']; lab=i['lab']
        dx,dy,an={'r':(13,4,'start'),'l':(-13,4,'end'),'t':(0,-13,'middle'),'b':(0,21,'middle')}[lab]
        nm=i['name'].replace('&','&amp;')
        A(f'<g class="mk" data-n="{n}" tabindex="0" role="button" aria-label="{n}: {nm}" transform="translate({x} {y})"><g class="mks"><circle r="9.5"/><text class="mn" y="4">{n}</text><text class="ml" x="{dx}" y="{dy}" text-anchor="{an}">{nm}</text></g></g>')
    A('</g>')
A('</svg>')
svg="\n".join(o)
geb={k:int(round(v,-1)) for k,v in counts.items()}
def tsd(n): return f"{n:,}".replace(',','.')
tg=te=0
for d in D:
    if d['id'] in geb:
        d['geb']=geb[d['id']]; e=int(round(d['geb']*d['f'],-2)); d['ew']=tsd(e)
    else: e=int(d['ew'].replace('.',''))
    tg+=d['geb']; te+=e
    print(f"{d['name']:22} {d['geb']:5} {d['ew']:>7}")
print('gesamt',tg,te)
data=[{k:v for k,v in d.items() if k not in('items','f','alt')}|{'items':[{'name':i['name'],'text':i['text'],'kind':i['kind']} for i in d['items']]} for d in D]
tpl=open(os.path.join(HERE,'karte-vorlage.html'),encoding='utf-8').read()
html=tpl.replace('/*DATA*/',json.dumps(data,ensure_ascii=False)).replace('<!--MAP-->',svg).replace('/*GEB*/',tsd(int(round(tg,-2)))).replace('/*EW*/',tsd(int(round(te,-2))))
open(os.path.join(OUTDIR,'Thalendor-Karte-anklickbar.html'),'w',encoding='utf-8').write(html)
print(counts, 'Höfe:',len(farms),'Vorstadt:',len(vorst), len(html))
