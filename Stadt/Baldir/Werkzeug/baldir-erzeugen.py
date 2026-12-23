# Baldir, Hafenstadt an der Sichelbucht: Skizze von oben und anklickbare Karte.
# Aufruf:  python3 -I Werkzeug/baldir-erzeugen.py <Ausgabeordner>
# Erzeugt: Baldir-Skizze-von-oben.svg (mit Legende) und Baldir-Karte-anklickbar.html
# (aus Werkzeug/karte-vorlage.html). Das PNG entsteht als Screenshot der SVG (2700 x 2000).
import json, math, os, random, sys
random.seed(11)
HERE=os.path.dirname(os.path.abspath(__file__))
OUTDIR=sys.argv[1] if len(sys.argv)>1 else '.'
WMAP,H=2050,2000          # Kartenfläche
WFULL=2700                # mit Legende
HC=(1235,900)             # innerster Punkt der Bucht: von hier steigt der Hang nach allen Seiten

# ---------- Hilfen ----------
def pol(b,d):
    a=math.radians(b); return (HC[0]+d*math.sin(a), HC[1]-d*math.cos(a))
def bearing(p):
    return math.degrees(math.atan2(p[0]-HC[0], HC[1]-p[1]))%360
def dist(p,q=HC): return math.hypot(p[0]-q[0],p[1]-q[1])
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
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def path(pl,close=False):
    return "M"+" L".join(f"{x:.1f},{y:.1f}" for x,y in pl)+(" Z" if close else "")
def cr(pl,n=10):
    # Catmull-Rom als dichte Punktfolge (damit Abstände zur geglätteten Linie stimmen)
    out=[]
    for i in range(len(pl)-1):
        p0=pl[max(i-1,0)]; p1=pl[i]; p2=pl[i+1]; p3=pl[min(i+2,len(pl)-1)]
        for k in range(n):
            t=k/n; t2=t*t; t3=t2*t
            out.append(tuple(0.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0,1)))
    out.append(pl[-1]); return out
def in_rect(p,r,m=0):
    x,y=p; return r[0]-m<=x<=r[0]+r[2]+m and r[1]-m<=y<=r[1]+r[3]+m

# ---------- Küste, Mauer, Stadtfläche ----------
COAST_RAW=[(470,-30),(500,140),(480,280),(520,400),(590,510),(690,600),(800,670),(920,725),(1040,765),(1150,800),
           (1235,860),(1262,960),(1225,1075),(1140,1190),(1015,1320),(865,1455),(695,1600),(515,1755),(335,1900),(205,2030)]
COAST=cr(COAST_RAW,8)
def ci(pt): return min(range(len(COAST)),key=lambda i:dist(COAST[i],pt))
I_TIP=ci((590,510)); I_ENGE_END=ci((1040,765)); I_WALL_N=ci((500,330)); I_WALL_S=ci((1140,1190))
SEA=COAST+[(-30,2030),(-30,-30)]
LAND=COAST+[(WMAP+30,2030),(WMAP+30,-30)]
WALL=[(505,318),(590,262),(740,228),(930,212),(1130,225),(1360,285),(1560,400),(1700,560),(1770,760),(1760,930),(1680,1100),(1540,1215),(1380,1262),(1240,1235),(1150,1200)]
LANDTOR=(1770,760); SUEDPFORTE=(1380,1262)
CITY=WALL+[COAST[i] for i in range(I_WALL_S,I_WALL_N-1,-1)]
CLIFF_N=COAST[I_TIP:I_ENGE_END+1]       # Nordufer der Bucht: Kliff mit schmalem Strand davor
CLIFF_W=COAST[:I_TIP+1]                 # Aussenseite der Landzunge: Kliff direkt am Meer
QUAY=COAST[I_ENGE_END:I_WALL_S+1]       # Kaimauer
BEACH=COAST[I_WALL_S:]                  # Sandstrand der Sichelbucht

# ---------- Strassen ----------
KLIFFSTR=cr([LANDTOR,(1700,800),(1640,790),(1557,699),(1440,625),(1405,690),(1470,790),(1492,905),(1440,915),(1380,850),(1318,893)],10)
GLEITER=[(834,468),(930,560),(1030,665),(1108,738)]             # Grosse Leiter
RINNE=[(850,410)]+[(x+17,y-15) for x,y in GLEITER]+[(1160,775),(1178,812)]
STAIRS={  # Treppengassen, radial den Hang hinunter
 'Seilerleiter':[pol(6,560),pol(5,200)],
 'Möwenleiter':[pol(42,500),pol(46,170)],
 'Netzleiter':[pol(116,440),pol(112,120)],
 'Krabbenstiege':[pol(342,470),pol(345,190)],
 'Lotsenstiege':[pol(148,330),pol(150,140)],
}
def ring(r,b1,b2,step=3):
    pts=[]; b=b1
    while b<=b2:
        p=pol(b%360,r)
        if inpoly(p,CITY) and dist_poly(p,CLIFF_N)>95 and dist_poly(p,WALL)>22: pts.append(p)
        b+=step
    return pts
RINGS=[ring(185,300,360+165),ring(285,296,360+158),ring(385,294,360+140),ring(485,292,360+128),ring(590,290,360+60),ring(672,300,335)]
KAISTR=[]
for i in range(I_ENGE_END-6,I_WALL_S+1):
    a=COAST[max(i-1,0)]; b=COAST[min(i+1,len(COAST)-1)]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
    KAISTR.append((COAST[i][0]+dy/L*26, COAST[i][1]-dx/L*26))
TURMWEG=[(668,452),(730,462),(790,470),(834,468)]
KASERNENWEG=[(735,350),(770,400),(790,440)]
ZUR_PFORTE=[SUEDPFORTE,(1400,1160),(1420,1060),(1470,960)]
streets=[(KLIFFSTR,13),(KAISTR,11),(TURMWEG,9),(ZUR_PFORTE,9)]
stairs=[GLEITER]+list(STAIRS.values())
lanes=[r for r in RINGS if len(r)>1]+[KASERNENWEG,[(1700,800),(1655,870),(1600,905),(1492,905)]]

squares={
 'Gezeitenplatz':(772,438,68,52),
 'Salzmarkt':(1612,770,88,62),
 'Treppenmarkt':(952,582,52,44),
 'Kaiplatz':(1286,866,58,58),
 'Fischmarkt':(1092,712,62,40),
}
special={  # Nummer: Rechteck
 2:(692,318,66,34), 3:(772,384,62,36), 4:(868,428,30,46), 6:(1614,722,84,34),
 7:(1292,826,42,28), 8:(1352,872,26,36), 9:(1160,742,48,26), 10:(1326,700,42,30),
 11:(1290,936,50,30), 14:(1046,726,30,20), 15:(1146,462,46,30),
}
TOWER=(640,430)
speicher=[(1284,985,40,24),(1278,1018,40,24),(1266,1051,40,24),(1248,1084,40,24)]
gardens=[(905,250,80,34),(1150,262,90,34),(1385,330,70,34)]
EXTRA=[]

def cliff_band(p):
    return dist_poly(p,CLIFF_N)<92 or dist_poly(p,CLIFF_W)<40
def district(p):
    if not inpoly(p,CITY): return None
    dn=dist_poly(p,CLIFF_N)
    d=dist(p); b=bearing(p)
    if dn<44 and p[0]<1010: return 'enge'
    if cliff_band(p) and p[0]<1035: return None
    if dist_poly(p,WALL)<15: return None
    if d<236 or dist_poly(p,QUAY)<70: return 'kai'
    if (255<=b<=322 and d>535) or p[0]<900: return 'turm'
    if (b>322 or b<38) and d>495: return 'kapitaen'
    if 38<=b<=128 and d>405: return 'sattel'
    return 'leitern'

conf={ # Zelle, Hausgrösse, Streuung, Dachfarben
 'turm':(30,(15,22),3,['#b9ad98','#c6baa4','#a89c88']),
 'kapitaen':(27,(15,21),3,['#d8c9a0','#e3d6b0','#cdbb8e']),
 'sattel':(22,(13,18),3,['#b79a72','#a98d66','#c2a57c']),
 'leitern':(20,(10,15),2,['#c0714f','#cc7f5b','#b36645','#c98d5e']),
 'kai':(21,(13,19),2,['#8c6f55','#997b5f','#7f644c']),
 'enge':(17,(8,11),3,['#7f644c','#8c6f55']),
}
def blocked(p,s):
    for r in EXTRA:
        if in_rect(p,r,s/2+3): return True
    for pl,w in streets:
        if dist_poly(p,pl)<w/2+s/2+2: return True
    for pl in stairs:
        if dist_poly(p,pl)<5+s/2: return True
    for pl in lanes:
        if dist_poly(p,pl)<3+s/2+1: return True
    if dist_poly(p,RINNE)<7+s/2: return True
    for r in squares.values():
        if in_rect(p,r,s/2+3): return True
    for v in special.values():
        if in_rect(p,v,s/2+3): return True
    for r in speicher+gardens:
        if in_rect(p,r,s/2+3): return True
    if dist(p,TOWER)<46+s/2: return True
    if dist_poly(p,COAST)<13+s/2: return True
    return False

def build(extra):
    global EXTRA
    EXTRA=extra
    random.seed(11)
    houses=[]; greens=[]
    for name,(cell,(smin,smax),jit,cols) in conf.items():
        y=180
        while y<1300:
            x=480
            while x<1800:
                p=(x+random.uniform(-jit,jit)+cell/2, y+random.uniform(-jit,jit)+cell/2)
                if district(p)==name:
                    w=random.uniform(smin,smax); h=random.uniform(smin,smax); s=max(w,h)
                    if name=='enge' and random.random()<0.45: pass
                    elif not blocked(p,s):
                        if name=='kapitaen' and random.random()<0.22: greens.append((p[0],p[1],w+7,h+7,bearing(p)))
                        elif name=='turm' and random.random()<0.18: greens.append((p[0],p[1],w+5,h+5,0))
                        else:
                            rot=random.choice([0,0,7,-7]) if name=='turm' else bearing(p)+random.uniform(-6,6)
                            houses.append((name,p[0],p[1],w,h,rot,random.choice(cols)))
                x+=cell
            y+=cell
    return houses,greens

# ---------- Viertel und was dort ist (Text der anklickbaren Karte) ----------
def it(name,text,pos,rect=None,kind='g',lab='r'):
    return dict(name=name,text=text,pos=pos,rect=rect,kind=kind,lab=lab)
D=[
 dict(id='turm',name='Turmhöhe',lage='Ganz oben im Westen, auf der Landzunge über dem Kliff',hoehe='55 bis 68 m über dem Wasser',geb=45,ew='300',bbox=(500,215,470,440),
  wer='Archivare, Turmwache, Ratsleute, Schreiber',
  bild='Der höchste Punkt der Stadt. Graue Steinhäuser, Schieferdächer, immer Wind. Über allem steht der Gezeitenturm, den man von jedem Platz der Stadt und weit vom Meer aus sieht. Im Volk heißt das Viertel nur „die Höhe“.',
  items=[
   it('Gezeitenturm','Der alte Leuchtturm, sieben Stockwerke hoch. Darin das Gezeitenarchiv: Bücher, Seekarten, Schiffstagebücher, Strandgut. Regel des Hauses: flüstern, Waffen bleiben im Fass am Eingang. Archivarin Nerida.',(640,430),kind='g',lab='l'),
   it('Gezeitenorakel','Im 7. Stock des Turms: Messing-Mechanik aus Pendeln und Mondrädern. Sie berechnet Ebbe und Flut auf die Stunde. Einmal im Jahr, in der Nacht der tiefsten Ebbe, gibt sie den Riegel des Gewölbes frei.',(640,400),kind='o',lab='t'),
   it('Lesehaus des Archivs','Anbau am Turm mit Lesesaal, Schreibstube und den Kammern der Gehilfen. Im 2. Stock Bruder Edriks Kammer mit seinem Tagebuch.',(690,428),(668,416,44,30),'g','r'),
   it('Gewölbe der Vier','Tief unter dem Turm, älter als die Stadt: die Grabstätte der Vier mit vier Steinbetten und vier leeren Halterungen. Vor sechs Wochen aufgebrochen. Auf der Karte gestrichelt.',(628,470),kind='o',lab='l'),
   it('Flutkanal','Alter Kanal vom Gewölbe durch den Fels bis zum Meer. Bei Flut steht er unter Wasser. Durch ihn reichte Edrik die Reliquien ins Boot. Die Mündung liegt am Fuß des Kliffs, vom Land aus nicht zu sehen.',(612,528),kind='o',lab='l'),
   it('Kaserne der Turmwache','Unterkunft für 60 Wachen, Waffenkammer, Stall für 12 Pferde. Die Turmwache ist die Stadtwache von Baldir. Hauptmann Ansgar Dünning.',(725,335),lab='t'),
   it('Haus der Gezeiten','Das Rathaus. Hier tagt der Rat der Sieben unter Stadtvögtin Marthe Seewald. Im Keller die Stadtkasse.',(803,402),lab='t'),
   it('Gezeitenplatz','Gepflasterter Platz mit Blick über die ganze Bucht. Hier beginnt die Große Leiter. Eine Bronzetafel zeigt die Stunden von Ebbe und Flut für den Tag.',(806,464),kind='p',lab='b'),
   it('Seemannskapelle','Kleine Kapelle mit Schiffsmodellen an der Decke. An der Wand stehen die Namen aller, die das Meer behalten hat. Die jüngsten zwanzig Namen sind die der Kompanie der Salzklingen. Kapellenwärterin Alte Berit.',(883,451),lab='r'),
   it('Turmquell','Die Quelle der Stadt. Ihr Wasser läuft als „die Rinne“ in einer Steinrinne neben der Großen Leiter bis in den Hafen.',(850,410),kind='o',lab='t'),
   it('Kliffstiege','Schmale Treppe mit Seilgeländer, in den Fels gehauen. Der einzige Weg von der Höhe hinunter in die Enge. Bei Sturm gesperrt.',(742,560),kind='o',lab='r'),
   it('Signalfeuer','Eisenkorb auf der Mauerecke über dem Kliff. Brennt er, ist der Hafen geschlossen.',(520,330),kind='o',lab='r'),
  ]),
 dict(id='kapitaen',name='Kapitänshang',lage='Oben im Norden, unter der Landmauer',hoehe='40 bis 55 m über dem Wasser',geb=65,ew='450',bbox=(880,190,740,390),
  wer='Kapitäne, Reeder, Kaufleute, Lotsen im Ruhestand',
  bild='Helle Häuser mit Gärten hinter Mauern, jedes mit einem Ausguck zum Meer. Wer hier wohnt, sieht jedes Schiff, das in die Bucht kommt. Ruhig, sauber, windig.',
  items=[
   it('Reederhaus Brandt','Das größte Haus am Hang. Reederin Almut Brandt gehören sechs der elf Handelsschiffe von Baldir. Sitzt im Rat.',(1100,300),(1082,288,40,28),'s','t'),
   it('Lotsenhaus','Hier wohnen die vier Lotsen der Stadt. Wer ein fremdes Schiff in die Bucht bringen will, braucht einen von ihnen. Ältester Lotse Hinnerk Tiede.',(1290,330),(1276,320,30,22),'s','t'),
   it('Kartenstube „Lot und Linie“','Seekarten, Küstenkarten, Kompasse, Fernrohre. Kartenzeichnerin Sibbe Maren zeichnet auch die Küstenkarte zum Grauhorn.',(980,330),(966,320,28,20),'s','b'),
   it('Hanggärten','Kohl, Bohnen, Apfelbäume und Ziegen hinter Trockenmauern, direkt unter der Landmauer.',(1195,279),kind='p',lab='b'),
   it('Ausguck','Steinerne Bank an der Mauer. Von hier sieht man bei klarem Wetter im Osten ein Flirren, wo Thalendor liegt.',(1440,372),kind='o',lab='b'),
   it('Oberer Weg','Der oberste Ringweg der Stadt. Er führt ohne Stufen von der Turmhöhe bis zum Salzmarkt.',(1010,432),kind='o',lab='b'),
  ]),
 dict(id='sattel',name='Am Salzmarkt',lage='Oben im Osten, hinter dem Landtor',hoehe='30 bis 47 m über dem Wasser',geb=105,ew='700',bbox=(1430,470,400,790),
  wer='Fuhrleute, Salzhändler, Wirte, Zöllner',
  bild='Hier kommt an, wer über Land nach Baldir reist. Breite Höfe, Ställe, Herbergen, Fässer und Säcke. Vom Landtor aus sieht man zum ersten Mal die ganze Stadt unter sich liegen, Terrasse um Terrasse bis zum Wasser.',
  items=[
   it('Landtor','Das einzige große Tor, mit zwei Türmen. Dahinter die Straße nach Thalendor. Seit die Flüchtlinge kommen, stehen hier doppelte Wachen.',(1770,760),kind='t',lab='l'),
   it('Salzmarkt','Der Marktplatz der Oberstadt. Salz, Korn, Tuch und alles, was über Land kommt. Markt an zwei Tagen der Woche.',(1672,818),kind='p',lab='b'),
   it('Salzhalle','Markthalle und Zollhaus. Hier wird das Salz der Stadt gewogen, gesiegelt und verzollt. Zöllner Rupert Maat.',(1656,739),lab='t'),
   it('„Zum Trockenen Fuß“','Herberge für Fuhrleute und Reisende mit großem Stall. Wirt Pelle Brack. Kammer 4 Silber, Schlafsaal 5 Kupfer.',(1590,848),(1572,838,38,24),'s','l'),
   it('Fuhrhof Klamm','Wagen, Maultiere und Pferde zu mieten. Bringt Lasten die Kliffstraße hinunter, für 1 Silber pro Fass.',(1712,690),(1694,678,38,26),'s','l'),
   it('Schmiede „Harpune“','Waffen, Harpunen, Enterhaken, Reparaturen. Schmiedin Runa Harpun.',(1560,762),(1544,752,30,22),'s','l'),
   it('Kliffstraße','Die einzige Straße für Wagen. Sie führt in drei weiten Kehren vom Landtor hinunter zum Kai. Zu Fuß eine Viertelstunde.',(1500,662),kind='o',lab='t'),
   it('Zisterne','Großes Wasserbecken unter dem Salzmarkt für trockene Sommer und Belagerungen.',(1622,782),kind='o',lab='l'),
   it('Südhang','Kleine Häuser von Salzsiedern und Tagelöhnern am Weg zur Südpforte.',(1600,1060),kind='o',lab='b'),
  ]),
 dict(id='leitern',name='Die Leitern',lage='Der ganze mittlere Hang zwischen Höhe und Hafen',hoehe='10 bis 45 m über dem Wasser',geb=350,ew='2.400',bbox=(900,380,780,880),
  wer='Handwerker, Fischerfamilien, Seeleute, Krämer',
  bild='Das Herz der Stadt. Windschiefe Häuser in Terrassen, eines über dem anderen. Quer laufen die Ringwege, steil hinunter die Treppengassen, die alle nur „die Leitern“ nennen. Wäsche und Netze hängen über den Gassen. Wer nach unten will, geht einfach bergab und steht am Ende am Wasser.',
  items=[
   it('Große Leiter','Die Haupttreppe der Stadt: 260 Stufen vom Gezeitenplatz bis zum Fischmarkt, 4 m breit. Daneben plätschert die Rinne.',(905,535),kind='o',lab='l'),
   it('Treppenmarkt','Kleiner Platz auf halber Höhe der Großen Leiter mit dem Muschelbrunnen. Jeden Morgen Stände mit Brot, Gemüse und Fisch.',(978,604),kind='p',lab='l'),
   it('Bäckerei „Salzkruste“','Brot, Zwieback für die Schiffe, Fischpasteten. Bäcker Arne Krume.',(1022,598),(1010,588,24,18),'s','r'),
   it('Haus der Stillen Flut','Das Spital der Stadt mit 20 Betten. Heilerin Ilse Seetang verkauft auch Heiltränke und Salben.',(1169,477),lab='l'),
   it('Seilerbahn','200 m lange Bahn quer am Hang, auf der die Seiler ihr Tauwerk drehen. Seilerei Knoop: Seile, Netze, Taue.',(1368,468),(1250,462,110,12),'s','r'),
   it('Segelmacherei Thorsen','Segel, Planen, Seesäcke, Ölzeug. Mette Thorsen.',(1385,560),(1372,550,28,20),'s','r'),
   it('„Zum Nassen Hund“','Kellerkneipe ohne Schild an der Krabbenstiege. Treffpunkt des Schwarzen Ankers. Wirt Stumpen-Kalle. Wer den Anker sprechen will, legt eine Kupfermünze mit der Zahl nach unten auf die Theke.',(1150,640),(1140,632,20,15),'s','l'),
   it('Trödel Vinke','Kauft und verkauft alles, was das Meer anspült, und manches, was nie im Wasser war. Jasper Vinke.',(1262,600),(1250,592,22,16),'s','r'),
   it('Seilerleiter','Treppengasse von der Seilerbahn hinunter zum Kai.',(1262,560),kind='o',lab='l'),
   it('Möwenleiter','Die steilste Treppe der Stadt. Oben nisten die Möwen in den Dachrinnen.',(1500,640),kind='o',lab='r'),
   it('Netzleiter','Treppengasse im Südhang. Vor jeder Tür hängen Netze zum Flicken.',(1560,1040),kind='o',lab='r'),
   it('Mittelweg','Der mittlere Ringweg. Er läuft fast eben um die ganze Bucht.',(1380,655),kind='o',lab='b'),
   it('Böttcherei Dauben','Fässer für Salz, Fisch und Wasser. Meister Hauke Dauben.',(1560,960),(1548,950,26,20),'s','l'),
  ]),
 dict(id='kai',name='Der Kai',lage='Ganz unten am Wasser, rund um das Hafenbecken',hoehe='0 bis 10 m über dem Wasser',geb=95,ew='600',bbox=(1010,690,420,560),
  wer='Hafenarbeiter, Händler, Wirte, Seeleute auf Landgang',
  bild='Zwei Molen aus schwarzem Basalt, Fischerboote, Handelsschiffe, Möwengeschrei. Es riecht nach Salz, Teer und gebratenem Fisch. Morgens Fischmarkt, abends volle Schenken.',
  items=[
   it('Kaiplatz','Der Platz am Hafenbecken. Hier endet die Kliffstraße, hier werden Schiffe be- und entladen.',(1315,900),kind='p',lab='b'),
   it('Hafenmeisterei','Amtsstube von Hafenmeisterin Brenka. Sie weiß, welches Schiff wann fährt und wer mit wem Ärger hat. Bestechlich mit gutem Tabak.',(1313,840),lab='t'),
   it('Wachstube der Turmwache','Sechs Wachen bei Tag und Nacht. Hier lagern die Feuerfässchen.',(1365,890),lab='r'),
   it('Haus der Hafengilde','Schwerer Steinbau mit einem Ladekran am Giebel, darum im Volk „der Kran“. Gildemeister Oswin Krane.',(1315,951),lab='r'),
   it('Salzspeicher','Vier Speicher am Handelskai für Salz, Fisch in Fässern und Handelsware.',(1300,1040),lab='r'),
   it('Handelskai','Die Südseite des Hafenbeckens. Liegeplatz für bis zu vier Handelsschiffe.',(1226,1000),kind='o',lab='l'),
   it('Fischmarkt','Jeden Morgen ab Sonnenaufgang. Laut, glitschig, großartig. Hier endet die Große Leiter.',(1123,732),kind='p',lab='t'),
   it('Fischhalle','Überdachte Halle für Eis, Salz und die Waage der Fischer.',(1184,755),lab='r'),
   it('Bootsverleih','Ruderboote und kleine Segler. Mit dem Boot ist man in einer Stunde in der Bucht unter dem Grauhorn. Bootsbauer Tönnies.',(1061,736),lab='l'),
   it('„Zur Salzigen Möwe“','Taverne direkt über dem Hafen, in ein altes Schiffsheck hineingebaut. Muschelpfanne und Turmbrand. Wirtin Dörte Hallig. Stammgast: Fischer Grim. Zimmer 5 Silber die Nacht.',(1347,715),lab='t'),
   it('„Kettenstube“','Schenke der Hafenarbeiter am Handelskai. Billig, laut, ehrlich. Wirt Bosse Kett.',(1330,990),(1318,982,24,16),'s','r'),
   it('Nordmole','Mole aus schwarzem Basalt mit dem Molenfeuer an der Spitze.',(1088,870),kind='o',lab='l'),
   it('Südmole mit Molenturm','Im Turm liegt die Hafenkette. Nachts und bei Gefahr wird sie zur Nordmole hinübergezogen.',(1097,992),kind='g',lab='l'),
   it('Schwarzes Brett','An der Wand der Hafenmeisterei: Heuer, Vermisstenzettel, Brenkas Belohnung für Hinweise auf Schmuggler.',(1296,858),kind='o',lab='l'),
  ]),
 dict(id='enge',name='Die Enge',lage='Schmaler Strand am Fuß des Kliffs, am Nordkai',hoehe='am Wasser, darüber 40 m Fels',geb=20,ew='130 und rund 400 Flüchtlinge',bbox=(560,470,560,340),
  wer='Muschelsammler, Tagelöhner, Flüchtlinge aus Richtung Thalendor',
  bild='Ein Streifen Kies und Sand, kaum 30 m breit, zwischen dem Wasser und der Felswand. Bei Sturm schlägt die Brandung bis an die Hütten. Seit Wochen stehen hier die Zelte der Flüchtlinge.',
  items=[
   it('Nordkai','Der gepflasterte Weg vom Fischmarkt in die Enge.',(1020,742),kind='o',lab='t'),
   it('Flüchtlingslager','Zelte und Bretterbuden für rund 400 Menschen aus Richtung Thalendor. Hier hört man die neuesten Berichte über die Kuppel der Dunkelheit.',(880,690),kind='o',lab='t'),
   it('Suppenküche','Die Seemannskapelle kocht hier einmal am Tag Fischsuppe für die Flüchtlinge.',(950,722),(940,713,20,14),'s','b'),
   it('Kliffstiege','Treppe mit Seilgeländer hinauf zur Turmhöhe.',(745,612),kind='o',lab='r'),
   it('Kliffhöhlen','Drei Höhlen im Fels, bei Flut nur mit dem Boot zu erreichen. Lager des Schwarzen Ankers. Die Turmwache weiß davon und schaut weg.',(690,585),kind='o',lab='b'),
   it('Mündung des Flutkanals','Ein Spalt im Fels an der Spitze der Landzunge, bei Ebbe gerade breit genug für ein Ruderboot. Kratzspuren am Stein.',(608,522),kind='o',lab='r'),
   it('Hütten der Muschelsammler','Bretterhütten auf Pfählen, mit Körben voller Miesmuscheln davor.',(800,650),kind='o',lab='t'),
  ]),
 dict(id='fischer',name='Fischerende',lage='Vor der Südpforte, am langen Strand der Sichelbucht',hoehe='am Wasser',geb=85,ew='520',bbox=(430,1170,1330,800),vor=True,
  wer='Fischer, Salzsieder, Räucherer, Bootsbauer',
  bild='Der flache Bogen der Bucht. Niedrige Hütten mit Grasdächern, Boote kieloben im Sand, Netze auf Gestellen, Rauch aus den Räucherhütten. Hier beginnt die Küstenstraße zum Grauhorn.',
  items=[
   it('Südpforte','Kleines Tor in der Landmauer. Dahinter die Küstenstraße nach Süden.',(1380,1262),kind='t',lab='r'),
   it('Werft Eikholt','Hier werden Fischerboote gebaut und geflickt. Auf der Helling liegt ein halbfertiger Kutter. Schiffszimmerer Bram Eikholt.',(1190,1290),(1160,1262,58,30),'s','r'),
   it('Bootsplan','Flacher Sand, auf den die Fischer ihre Boote ziehen. Rund 40 Boote.',(1010,1395),kind='p',lab='r'),
   it('Grims Hütte','Hier wohnt der alte Fischer Grim mit seinem Bruder Piet, der seit der Nacht am Bergtor nicht mehr spricht und nur zum Berg starrt.',(1105,1450),(1094,1441,22,16),'s','r'),
   it('Räucherhütten','Sechs Hütten, aus denen Tag und Nacht Rauch zieht. Aal, Hering, Makrele. Gesine Rauch.',(905,1590),kind='g',lab='r'),
   it('Salzgärten','Flache Becken hinter dem Strand, in denen Meerwasser verdunstet. Vom Salz lebt die halbe Stadt. Salzmeister Folkert Sode.',(760,1740),kind='p',lab='r'),
   it('Friedhof Möwenruh','Am Hang über dem Strand, mit Blick aufs Meer. Viele Steine tragen einen Namen, aber kein Grab.',(1620,1380),kind='p',lab='b'),
   it('Küstenstraße','Führt nach Süden zum Grauhorn, drei Meilen. Auf halbem Weg liegt in einer Felsnische das Lager der Schmuggler.',(1010,1745),kind='o',lab='r'),
  ]),
 dict(id='ostfeld',name='Ostfeld',lage='Vor dem Landtor, auf der Hochfläche',hoehe='rund 50 m über dem Wasser',geb=15,ew='90',bbox=(1720,440,340,640),vor=True,
  wer='Bauern, Schäfer, der Müller',
  bild='Windiges Weideland mit Schafen, ein paar Höfen und der Windmühle. Von hier sieht man die Stadt nicht: Sie liegt hinter der Kante am Hang.',
  items=[
   it('Straße nach Thalendor','Fünf Tagesreisen nach Osten. Seit Wochen kommen auf ihr nur noch Flüchtlinge.',(1950,722),kind='o',lab='t'),
   it('Windmühle','Mahlt das Korn der Höfe. Müller Detlef Schrot.',(1905,600),kind='g',lab='t'),
   it('Höfe im Ostfeld','Schafe, Kohl, Gerste.',(1890,860),kind='o',lab='b'),
   it('Torschänke „Letzter Krug“','Für alle, die abends zu spät ans Landtor kommen. Wirtin Gunda.',(1838,792),(1826,783,24,17),'s','b'),
  ]),
]
EXTRA_ALL=[i['rect'] for d in D for i in d['items'] if i['rect'] and not d.get('vor')]
houses,greens=build(EXTRA_ALL)
counts={}
for h in houses: counts[h[0]]=counts.get(h[0],0)+1
print(counts,sum(counts.values()))

# ---------- Zeichnen ----------
def draw(full):
    W=WFULL if full else WMAP
    o=[]; A=o.append
    attrs=f'viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Serif, DejaVu Serif, serif"' if full else f'viewBox="0 0 {W} {H}" id="map" role="img" aria-label="Karte von Baldir" font-family="Alegreya, Liberation Serif, DejaVu Serif, Georgia, serif"'
    A(f'<svg xmlns="http://www.w3.org/2000/svg" {attrs}>')
    A(f'''<defs>
<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="4" seed="5"/><feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.33  0 0 0 0 0.15  0 0 0 0.22 0"/></filter>
<pattern id="grass" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M5 9 l2 -5 l2 5 M17 21 l2 -5 l2 5" stroke="#8a9a5b" stroke-width="1.1" fill="none" opacity=".55"/></pattern>
<pattern id="waves" width="70" height="38" patternUnits="userSpaceOnUse"><path d="M6 12 q8 -7 16 0 t16 0 M40 30 q7 -6 14 0 t14 0" stroke="#5f93b8" stroke-width="1.6" fill="none" opacity=".45"/></pattern>
<clipPath id="cLand"><path d="{path(LAND,True)}"/></clipPath>
<clipPath id="cSea"><path d="{path(SEA,True)}"/></clipPath>
<clipPath id="cCity"><path d="{path(CITY,True)}"/></clipPath>
<style>
.lab{{paint-order:stroke;stroke:#f3e6c4;stroke-width:7px;stroke-linejoin:round;fill:#2d2114}}
.dist{{font-size:34px;font-style:italic;font-weight:bold;letter-spacing:3px;text-anchor:middle}}
.sq{{font-size:21px;font-weight:bold;text-anchor:middle}}
.gate{{font-size:24px;font-weight:bold}}
.sm{{font-size:19px;font-style:italic}}
.out{{font-size:28px;font-style:italic;fill:#4a3a22;text-anchor:middle;paint-order:stroke;stroke:#ead9ae;stroke-width:6px}}
.sea{{font-style:italic;fill:#2f5878;text-anchor:middle;paint-order:stroke;stroke:#cfe3ec;stroke-width:6px}}
.num{{font-size:19px;font-weight:bold;fill:#fff;text-anchor:middle;font-family:Liberation Sans, DejaVu Sans, sans-serif}}
.leg{{font-size:25px;fill:#2d2114}}
</style></defs>''')
    A(f'<rect width="{W}" height="{H}" fill="#ead9ae"/>')
    A(f'<rect width="{W}" height="{H}" filter="url(#paper)"/>')
    # Weideland auf der Hochfläche und Dünen im Süden
    green="M1500,0 L2080,0 L2080,2000 L1300,2000 L1450,1700 L1560,1500 L1650,1290 L1700,1100 L1770,930 L1780,760 L1710,560 L1570,400 L1700,240 Z"
    A(f'<path d="{green}" fill="#b9c48a" opacity=".5"/><path d="{green}" fill="url(#grass)"/>')
    north="M520,0 L1500,0 L1700,240 L1560,400 L1360,285 L1130,225 L930,212 L740,228 L590,262 L505,318 Z"
    A(f'<path d="{north}" fill="#b9c48a" opacity=".5" clip-path="url(#cLand)"/><path d="{north}" fill="url(#grass)" clip-path="url(#cLand)"/>')
    # Meer
    A(f'<path d="{path(SEA,True)}" fill="#b4d3e3"/>')
    A(f'<path d="{path(COAST)}" stroke="#d6e9f0" stroke-width="120" fill="none" clip-path="url(#cSea)" opacity=".9"/>')
    A(f'<path d="{path(SEA,True)}" fill="url(#waves)"/>')
    # Strand
    A(f'<path d="{path(BEACH)}" stroke="#f3e7bd" stroke-width="110" fill="none" clip-path="url(#cLand)"/>')
    A(f'<path d="{path(BEACH)}" stroke="#d9c48e" stroke-width="2" fill="none" stroke-dasharray="3 9" transform="translate(30,26)" clip-path="url(#cLand)"/>')
    # Strassen ausserhalb
    A(f'<path d="{path(cr([LANDTOR,(1900,740),(2000,700),(2090,690)]))}" stroke="#c9b07a" stroke-width="20" fill="none"/>')
    KUEST=cr([SUEDPFORTE,(1330,1400),(1190,1560),(1040,1720),(900,1870),(800,2010)])
    A(f'<path d="{path(KUEST)}" stroke="#c9b07a" stroke-width="16" fill="none"/>')
    A(f'<path d="{path(cr([(1330,1400),(1450,1390),(1560,1372)]))}" stroke="#c9b07a" stroke-width="8" fill="none"/>')
    # Stadtgrund mit Höhenstufen (unten hell, oben dunkler)
    A(f'<path d="{path(CITY,True)}" fill="#dcc999"/>')
    tints=['#dfcd9f','#e3d2a6','#e7d7ad','#ebdcb4','#eee1bb','#f2e7c5']
    for k,col in zip(range(6,0,-1),tints):
        A(f'<circle cx="{HC[0]}" cy="{HC[1]}" r="{135+99*k}" fill="{col}" clip-path="url(#cCity)"/>')
    for k in range(1,7):
        A(f'<circle cx="{HC[0]}" cy="{HC[1]}" r="{135+99*k}" fill="none" stroke="#a48d5c" stroke-width="2" stroke-dasharray="10 7" opacity=".9" clip-path="url(#cCity)"/>')
    # Kliff: Fels am Nordufer der Bucht und an der Aussenseite der Landzunge
    A(f'<g clip-path="url(#cLand)"><path d="{path(CLIFF_N[:-3])}" stroke="#a79f90" stroke-width="184" fill="none" stroke-linecap="round"/>')
    A(f'<path d="{path(CLIFF_W)}" stroke="#a79f90" stroke-width="80" fill="none"/>')
    A(f'<path d="{path(CLIFF_N[:-4])}" stroke="#eadcb4" stroke-width="88" fill="none" stroke-linecap="round"/></g>')
    def hach(pl,d0,d1,step=3):
        for i in range(1,len(pl)-1,step):
            a=pl[i-1]; b=pl[i+1]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1
            nx,ny=dy/L,-dx/L; x,y=pl[i]
            A(f'<line x1="{x+nx*d0:.0f}" y1="{y+ny*d0:.0f}" x2="{x+nx*d1:.0f}" y2="{y+ny*d1:.0f}" stroke="#5a4c3a" stroke-width="1.5"/>')
    A('<g clip-path="url(#cLand)">')
    hach(cr(CLIFF_N[:-4],3),48,78,2); hach(cr(CLIFF_W,3),4,30,2)
    A('</g>')
    def off(pl,d):
        out=[]
        for i in range(len(pl)):
            a=pl[max(i-1,0)]; b=pl[min(i+1,len(pl)-1)]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1
            out.append((pl[i][0]+dy/L*d,pl[i][1]-dx/L*d))
        return out
    A(f'<path d="{path(off(CLIFF_N[:-4],90))}" stroke="#5a4c3a" stroke-width="2.5" fill="none"/>')
    A(f'<path d="{path(off(CLIFF_N[:-4],45))}" stroke="#5a4c3a" stroke-width="1.5" fill="none"/>')
    A(f'<path d="{path(off(CLIFF_W,38))}" stroke="#5a4c3a" stroke-width="2.5" fill="none" clip-path="url(#cLand)"/>')
    # Küstenlinie
    A(f'<path d="{path(COAST)}" stroke="#5a4c3a" stroke-width="2.5" fill="none"/>')
    # Kaimauer, Molen, Stege
    A(f'<path d="{path(QUAY)}" stroke="#4b4640" stroke-width="12" fill="none" stroke-linejoin="round"/>')
    NM=cr([(1112,788),(1090,840),(1085,890),(1100,932)]); SM=cr([(1216,1092),(1160,1070),(1115,1035),(1097,992)])
    for m in (NM,SM): A(f'<path d="{path(m)}" stroke="#2d2a27" stroke-width="15" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="{path(m)}" stroke="#6a655e" stroke-width="7" fill="none" stroke-linecap="round"/>')
    A('<circle cx="1097" cy="992" r="15" fill="#8d8474" stroke="#2d2114" stroke-width="3"/>')
    A('<circle cx="1100" cy="932" r="8" fill="#e2a93b" stroke="#2d2114" stroke-width="2.5"/>')
    A('<path d="M1100,932 L1097,992" stroke="#2d2114" stroke-width="2" stroke-dasharray="3 4"/>')
    for (x1,y1,x2,y2) in [(1232,872,1186,884),(1248,920,1196,926),(1252,968,1200,966),(1240,1020,1192,1008),(1168,812,1160,856),(1128,800,1126,842)]:
        A(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#7a5c3a" stroke-width="6" stroke-linecap="round"/>')
    def boat(x,y,r,s=1,col='#8c6f55'):
        A(f'<path d="M-9,0 Q0,-5 9,0 Q0,5 -9,0 Z" fill="{col}" stroke="#2d2114" stroke-width="1.2" transform="translate({x:.0f} {y:.0f}) rotate({r:.0f}) scale({s})"/>')
    def ship(x,y,r):
        A(f'<g transform="translate({x} {y}) rotate({r})"><path d="M-26,0 Q-10,-11 22,-6 L30,0 L22,6 Q-10,11 -26,0 Z" fill="#8c6f55" stroke="#2d2114" stroke-width="1.8"/><circle cx="-6" r="2.5" fill="#2d2114"/><circle cx="10" r="2.5" fill="#2d2114"/></g>')
    ship(1206,1040,-55); ship(1175,950,-80); ship(700,1010,20); ship(360,640,-30)
    for (x,y,r) in [(1180,870,10),(1172,900,-20),(1150,838,70),(1140,870,80),(1190,985,5),(1120,845,85),(1000,900,30),(880,1080,-40),(960,1170,10),(600,1300,-25)]: boat(x,y,r,1.2)
    # Stadtgrund: Wege
    for pl in lanes: A(f'<path d="{path(pl)}" stroke="#d2bb83" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    for pl,w in streets: A(f'<path d="{path(pl)}" stroke="#c7ad72" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    # Rinne
    RS=cr(RINNE,6)
    A(f'<path d="{path(RS)}" stroke="#5f93b8" stroke-width="7" fill="none" stroke-linecap="round"/><path d="{path(RS)}" stroke="#a9cde3" stroke-width="3" fill="none" stroke-linecap="round"/>')
    # Treppengassen
    for pl in stairs:
        A(f'<path d="{path(pl)}" stroke="#bfa56c" stroke-width="10" fill="none"/><path d="{path(pl)}" stroke="#6b5636" stroke-width="10" fill="none" stroke-dasharray="1.6 4.4"/>')
    KS=[(726,545),(748,566),(730,588),(752,610),(740,632)]
    A(f'<path d="{path(KS)}" stroke="#eadcb4" stroke-width="7" fill="none"/><path d="{path(KS)}" stroke="#4a3826" stroke-width="7" fill="none" stroke-dasharray="1.6 3.4"/>')
    for (x,y,w,h) in gardens: A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2" transform="rotate({bearing((x+w/2,y+h/2))-360 if bearing((x+w/2,y+h/2))>180 else bearing((x+w/2,y+h/2)):.0f} {x+w/2} {y+h/2})"/>')
    for (x,y,w,h,r) in greens: A(f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="5" fill="#a8c07e" stroke="#6f8648" stroke-width="1" transform="rotate({r:.0f} {x:.1f} {y:.1f})"/>')
    for n,(x,y,w,h) in squares.items(): A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#d9c48e" stroke="#8a7650" stroke-width="2"/>')
    A('<circle cx="978" cy="604" r="5" fill="#a9cde3" stroke="#2d2114" stroke-width="1.8"/>')
    A('<circle cx="850" cy="410" r="6" fill="#a9cde3" stroke="#2d2114" stroke-width="2"/>')
    # Häuser
    for (name,x,y,w,h,rot,col) in houses:
        A(f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" stroke="#4a3826" stroke-width="1" transform="rotate({rot:.0f} {x:.1f} {y:.1f})"/>')
    # Zelte der Flüchtlinge in der Enge
    random.seed(3)
    for i in range(46):
        t=random.uniform(0.18,0.8); j=int(t*(len(CLIFF_N)-1)); x,y=off(CLIFF_N,random.uniform(14,38))[j]
        if 815<x<985: A(f'<path d="M{x-6:.0f},{y+5:.0f} l6,-11 l6,11 z" fill="#f4efe0" stroke="#4a3826" stroke-width="1.2"/>')
    # Wichtige Gebäude
    for n,(x,y,w,h) in special.items(): A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')
    for (x,y,w,h) in speicher: A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#7a3b2e" stroke="#2d2114" stroke-width="2" transform="rotate(-14 {x+w/2} {y+h/2})"/>')
    A(f'<circle cx="{TOWER[0]}" cy="{TOWER[1]}" r="40" fill="#d9ccb0" stroke="#8a7650" stroke-width="2"/>')
    A(f'<circle cx="{TOWER[0]}" cy="{TOWER[1]}" r="23" fill="#8d8474" stroke="#2d2114" stroke-width="3.5"/><circle cx="{TOWER[0]}" cy="{TOWER[1]}" r="11" fill="#e2a93b" stroke="#2d2114" stroke-width="2.5"/>')
    # Landmauer mit Türmen und Toren
    A(f'<path d="{path(WALL)}" fill="none" stroke="#2d2114" stroke-width="9" stroke-linejoin="round"/>')
    for i,(x,y) in enumerate(WALL):
        if (x,y) in (LANDTOR,SUEDPFORTE): continue
        A(f'<circle cx="{x}" cy="{y}" r="12" fill="#8d8474" stroke="#2d2114" stroke-width="3"/>')
    def gate(p,b,big=True):
        x,y=p; s=22 if big else 13
        A(f'<rect x="{x-s:.1f}" y="{y-s*0.7:.1f}" width="{2*s}" height="{s*1.4:.1f}" fill="#6b2f24" stroke="#2d2114" stroke-width="3" transform="rotate({b} {x:.1f} {y:.1f})"/>')
    gate(LANDTOR,88); gate(SUEDPFORTE,15,False)
    A('<path d="M512,330 h16 M520,322 v16" stroke="#e2a93b" stroke-width="4"/>')
    # Vor der Mauer: Fischerende
    random.seed(21)
    B2=cr(BEACH[::6],6)
    for i in range(230):
        j=random.randrange(4,int(len(B2)*0.72)); x,y=off(B2,random.uniform(62,215))[j]
        if dist_poly((x,y),KUEST)<17 or inpoly((x,y),CITY) or dist_poly((x,y),WALL)<26: continue
        if in_rect((x,y),(1150,1252,80,50)) or in_rect((x,y),(700,1690,150,110)) or in_rect((x,y),(1084,1431,42,36)) : continue
        if any(dist((x,y),q)<21 for q in getattr(draw,'fh',[])): continue
        draw.fh=getattr(draw,'fh',[])+[(x,y)]
        if len(draw.fh)>85: break
        A(f'<rect x="{x-7:.0f}" y="{y-5.5:.0f}" width="14" height="11" fill="#cdb98a" stroke="#4a3826" stroke-width="1" transform="rotate({random.uniform(-35,-55):.0f} {x:.0f} {y:.0f})"/>')
    draw.fh=[]
    for i in range(34):
        j=random.randrange(2,int(len(B2)*0.6)); x,y=off(B2,random.uniform(14,40))[j]
        boat(x,y,random.uniform(20,60),1.0,'#a98d66')
    for i in range(6): A(f'<rect x="{862+i*17-(i//3)*51}" y="{1578+(i//3)*20}" width="12" height="12" fill="#7a3b2e" stroke="#2d2114" stroke-width="1.8" transform="rotate(-45 905 1590)"/>')
    for i in range(12):
        x=705+(i%4)*36; y=1695+(i//4)*34
        A(f'<rect x="{x}" y="{y}" width="30" height="28" fill="#e9eef0" stroke="#6b5636" stroke-width="1.6" transform="rotate(-42 775 1745)"/>')
    A('<rect x="1560" y="1335" width="120" height="84" rx="8" fill="#c7cf9e" stroke="#6b5636" stroke-width="2"/>')
    for i in range(24):
        x=1572+(i%8)*14; y=1349+(i//8)*24
        A(f'<path d="M{x},{y} v10 M{x-4},{y+3} h8" stroke="#4a3826" stroke-width="1.6"/>')
    # Ostfeld
    for (x,y) in [(1850,640),(1885,655),(1930,790),(1960,810),(1850,880),(1880,905),(1990,620),(2010,650),(1840,1000),(1960,960),(1985,985),(1830,540),(1865,520)]:
        A(f'<rect x="{x}" y="{y}" width="18" height="14" fill="#b79a72" stroke="#4a3826" stroke-width="1"/>')
    A('<circle cx="1905" cy="600" r="11" fill="#8d8474" stroke="#2d2114" stroke-width="2.5"/><path d="M1889,584 L1921,616 M1921,584 L1889,616" stroke="#2d2114" stroke-width="3"/>')
    return o,A

def labels(A,full):
    def T(cls,x,y,s,rot=None,anchor=None,extra=''):
        tr=f' transform="rotate({rot} {x} {y})"' if rot is not None else ''
        an=f' text-anchor="{anchor}"' if anchor else ''
        A(f'<text class="lab {cls}" x="{x}" y="{y}"{tr}{an}{extra}>{s}</text>')
    T('dist',735,290,'TURMHÖHE')
    T('dist',1215,388,'KAPITÄNSHANG')
    T('dist',1640,930,'AM SALZMARKT',rot=74)
    T('dist',1185,585,'DIE LEITERN')
    T('dist',1392,1042,'DER KAI',rot=-52)
    T('dist',850,648,'DIE ENGE',rot=27)
    T('sq',806,508,'Gezeitenplatz')
    T('sq',1656,852,'Salzmarkt')
    T('sq',940,640,'Treppenmarkt')
    T('sq',1372,932,'Kaiplatz',anchor='start')
    T('sq',1123,704,'Fischmarkt')
    T('sm',640,378,'Gezeitenturm',anchor='middle')
    T('sm',940,540,'Große Leiter',rot=47,anchor='middle')
    T('sm',1525,640,'Kliffstraße',rot=32,anchor='middle')
    T('sm',1040,870,'Nordmole',anchor='end')
    T('sm',1075,1010,'Molenturm',anchor='end')
    T('sm',1250,470,'Seilerleiter',rot=90,anchor='middle')
    T('sm',1500,588,'Möwenleiter',rot=-45,anchor='middle')
    T('gate',1800,745,'Landtor')
    T('gate',1408,1290,'Südpforte')
    T('sm',1010,206,'Landmauer',anchor='middle')
    T('sm',610,595,'Kliff',rot=38,anchor='middle')
    for k,b in ((1,62),(2,30),(3,22),(4,18),(5,16)):
        x,y=pol(b,135+99*k); A(f'<text x="{x:.0f}" y="{y:.0f}" font-size="16" font-style="italic" font-weight="bold" fill="#6b5a36" text-anchor="middle" class="hl" style="paint-order:stroke;stroke:#f0e4c0;stroke-width:4px">{k*10} m</text>')
    def O(x,y,s,fs=None,anchor=None,cls='nm'):
        st=f' style="font-size:{fs}px"' if fs else ''
        an=f' text-anchor="{anchor}"' if anchor else ''
        A(f'<text class="out {cls}" x="{x}" y="{y}"{st}{an}>{s}</text>')
    O(1010,1560,'Fischerende')
    O(1010,1412,'Bootsplan',22)
    O(700,1840,'Salzgärten',22)
    O(960,1640,'Räucherhütten',22)
    O(1620,1450,'Friedhof Möwenruh',22)
    O(1920,560,'Ostfeld')
    O(1925,635,'Windmühle',20)
    O(1240,1300,'Werft',22,'start')
    O(1010,130,'Weiden und Schafe',24)
    O(1960,720,'nach Thalendor →',22,cls='dir')
    O(905,1955,'↓ Küstenstraße zum Grauhorn, 3 Meilen',22,'start',cls='dir')
    A('<text class="sea" x="250" y="1010" font-size="52" letter-spacing="8">WESTMEER</text>')
    A('<text class="sea" x="800" y="1130" font-size="40" letter-spacing="5" transform="rotate(-38 800 1130)">SICHELBUCHT</text>')
    A('<text class="sea" x="1160" y="945" font-size="19">Hafen</text>')
    A('<g transform="translate(250,180)"><circle r="62" fill="#efe2bf" stroke="#2d2114" stroke-width="3"/><path d="M0,-52 L13,0 L0,52 L-13,0 Z" fill="#2d2114"/><path d="M0,-52 L13,0 L-13,0 Z" fill="#8a2d21"/><text y="-70" text-anchor="middle" font-size="34" font-weight="bold" fill="#2d2114">N</text></g>')
    A('<g transform="translate(120,1950)"><rect x="0" y="-12" width="120" height="12" fill="#2d2114"/><rect x="120" y="-12" width="120" height="12" fill="#efe2bf" stroke="#2d2114" stroke-width="2"/><rect x="0" y="-12" width="240" height="12" fill="none" stroke="#2d2114" stroke-width="2"/><text x="120" y="-22" text-anchor="middle" font-size="24" fill="#2d2114" style="paint-order:stroke;stroke:#cfe3ec;stroke-width:6px">200 m (650 Fuß)</text></g>')

# ---------- 1) Skizze mit Legende ----------
o,A=draw(True); labels(A,True)
badges={1:(640,430),2:(725,335),3:(803,402),4:(883,451),5:(1770,760),6:(1656,739),7:(1313,840),8:(1365,890),9:(1184,755),10:(1347,715),
        11:(1315,951),12:(1097,992),13:(1300,1040),14:(1061,736),15:(1169,477),16:(1380,1262),17:(1189,1277),18:(905,1590),19:(775,1745),20:(1620,1377)}
A('<rect x="1160" y="1262" width="58" height="30" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')
for n,(x,y) in badges.items():
    A(f'<circle cx="{x}" cy="{y}" r="15" fill="#1f3a5f" stroke="#fff" stroke-width="2"/><text class="num" x="{x}" y="{y+6.5}">{n}</text>')
LX=2080
A(f'<rect x="{LX-30}" y="0" width="{WFULL-LX+30}" height="{H}" fill="#ead9ae"/>')
A(f'<rect x="{LX-20}" y="30" width="{WFULL-LX-10}" height="{H-60}" rx="14" fill="#f3e6c4" stroke="#2d2114" stroke-width="3"/>')
A(f'<text x="{LX+10}" y="100" font-size="58" font-weight="bold" fill="#2d2114">Baldir</text>')
A(f'<text x="{LX+10}" y="140" font-size="26" font-style="italic" fill="#4a3a22">Hafenstadt an der Sichelbucht</text>')
items=[(1,'Gezeitenturm mit Archiv'),(2,'Kaserne der Turmwache'),(3,'Haus der Gezeiten (Rathaus)'),(4,'Seemannskapelle'),(5,'Landtor'),(6,'Salzhalle (Markt und Zoll)'),(7,'Hafenmeisterei'),(8,'Wachstube am Kai'),(9,'Fischhalle'),(10,'Taverne „Zur Salzigen Möwe“'),(11,'Haus der Hafengilde'),(12,'Molenturm mit Hafenkette'),(13,'Salzspeicher am Handelskai'),(14,'Bootsverleih'),(15,'Haus der Stillen Flut (Spital)'),(16,'Südpforte'),(17,'Werft'),(18,'Räucherhütten'),(19,'Salzgärten'),(20,'Friedhof Möwenruh')]
y=205
for n,s in items:
    A(f'<circle cx="{LX+28}" cy="{y-9}" r="17" fill="#1f3a5f" stroke="#fff" stroke-width="2"/><text class="num" x="{LX+28}" y="{y-2}" style="font-size:20px">{n}</text><text class="leg" x="{LX+62}" y="{y}">{s}</text>')
    y+=46
y+=16
A(f'<line x1="{LX}" y1="{y-30}" x2="{WFULL-50}" y2="{y-30}" stroke="#2d2114" stroke-width="2"/>')
y+=14
def leg(sym,s):
    global y
    A(sym.replace('YY',str(y-9))); A(f'<text class="leg" x="{LX+62}" y="{y}">{s}</text>'); y+=44
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#2d2114" stroke-width="9"/><circle cx="{LX+28}" cy="YY" r="11" fill="#8d8474" stroke="#2d2114" stroke-width="3"/>','Landmauer mit Turm')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#6b2f24" stroke="#2d2114" stroke-width="3" transform="translate(0,-12)"/>','Tor oder Pforte')
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#bfa56c" stroke-width="10"/><line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#6b5636" stroke-width="10" stroke-dasharray="1.6 4.4"/>','Treppengasse („Leiter“)')
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#c7ad72" stroke-width="12"/>','Straße für Wagen')
leg(f'<line x1="{LX+4}" y1="YY" x2="{LX+52}" y2="YY" stroke="#a48d5c" stroke-width="2" stroke-dasharray="10 7"/>','Höhenlinie, alle 10 m')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#a79f90" stroke="#5a4c3a" stroke-width="2" transform="translate(0,-12)"/>','Kliff (Felswand)')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5" transform="translate(0,-12)"/>','Wichtiges Gebäude')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" fill="#d9c48e" stroke="#8a7650" stroke-width="2" transform="translate(0,-12)"/>','Platz')
leg(f'<rect x="{LX+10}" y="YY" width="36" height="24" rx="6" fill="#9dbb74" stroke="#5d7a3c" stroke-width="2" transform="translate(0,-12)"/>','Garten')
leg(f'<path d="M{LX+17},YY l10,-16 l10,16 z" fill="#f4efe0" stroke="#4a3826" stroke-width="1.5" transform="translate(0,8)"/>','Zelte der Flüchtlinge')
y+=10
A(f'<text x="{LX}" y="{y}" font-size="22" font-style="italic" fill="#4a3a22">Entwurf, nicht maßstabsgenau bis aufs Haus.</text>')
y+=70
A(f'<line x1="{LX}" y1="{y-40}" x2="{WFULL-50}" y2="{y-40}" stroke="#2d2114" stroke-width="2"/>')
A(f'<text x="{LX}" y="{y}" font-size="27" font-weight="bold" fill="#2d2114">Schnitt: vom Landtor zum Wasser</text>')
PX=LX+6; PY=y+222; PW=WFULL-LX-70
steps=[(0,47,'Landtor'),(0.17,40,'Salzmarkt'),(0.36,30,''),(0.52,20,'Die Leitern'),(0.68,10,''),(0.8,2,'Kai')]
prof=[(PX,PY)]
for i,(t,hh,nm) in enumerate(steps):
    x0=PX+t*PW; x1=PX+(steps[i+1][0] if i+1<len(steps) else 0.9)*PW; yy=PY-hh*3.7
    prof+= [(x0,yy),(x1-10,yy)]
prof+=[(PX+0.9*PW,PY+14),(PX+PW,PY+14),(PX+PW,PY+30),(PX,PY+30)]
A(f'<rect x="{PX+0.88*PW:.0f}" y="{PY-2}" width="{0.12*PW+6:.0f}" height="32" fill="#b4d3e3"/>')
A(f'<path d="{path(prof,True)}" fill="#d8c79a" stroke="#2d2114" stroke-width="2.5" stroke-linejoin="round"/>')
cols=['#b79a72','#b79a72','#c0714f','#c0714f','#c0714f','#8c6f55']
for i,(t,hh,nm) in enumerate(steps):
    x0=PX+t*PW; x1=PX+(steps[i+1][0] if i+1<len(steps) else 0.9)*PW; yy=PY-hh*3.7
    xx=x0+8
    while xx<x1-34:
        A(f'<path d="M{xx:.0f},{yy:.0f} v-15 l9,-9 l9,9 v15 z" fill="{cols[i]}" stroke="#2d2114" stroke-width="1.5"/>'); xx+=27
    A(f'<text x="{x0+2:.0f}" y="{PY+56}" font-size="19" fill="#2d2114">{hh} m</text>')
A(f'<rect x="{PX-4}" y="{PY-47*3.7-34:.0f}" width="12" height="34" fill="#6b2f24" stroke="#2d2114" stroke-width="2"/>')
A(f'<text x="{PX+PW-34:.0f}" y="{PY+56}" font-size="19" font-style="italic" fill="#2f5878">Hafen</text>')
A('</svg>')
open(os.path.join(OUTDIR,'Baldir-Skizze-von-oben.svg'),'w',encoding='utf-8').write("\n".join(o))

# ---------- 2) Anklickbare Karte ----------
o,A=draw(False); labels(A,False)
A('<rect x="1160" y="1262" width="58" height="30" fill="#7a3b2e" stroke="#2d2114" stroke-width="2.5"/>')
def hit(p):
    if inpoly(p,CITY):
        d=district(p)
        if d: return d
        if p[0]<1035 and dist_poly(p,CLIFF_N)<95: return 'enge'
        if p[0]<900: return 'turm'
        b=bearing(p); dd=dist(p)
        if dd<236: return 'kai'
        if (b>322 or b<38) and dd>495: return 'kapitaen'
        if 38<=b<=128 and dd>405: return 'sattel'
        return 'leitern'
    if inpoly(p,SEA):
        if dist(p)<200 and p[0]>1070: return 'kai'
        if dist_poly(p,CLIFF_N)<30 and p[0]<1035: return 'enge'
        if dist_poly(p,BEACH)<40 and p[1]<1800: return 'fischer'
        return None
    if p[0]>1778 and 450<p[1]<1070 and p[0]<2050: return 'ostfeld'
    if p[1]>1190 and p[1]<1960 and dist_poly(p,BEACH)<330 and p[0]>430: return 'fischer'
    if in_rect(p,(1540,1320,160,150)): return 'fischer'
    return None
S=8; paths={}
y=200
while y<1970:
    x=440; cur=None; x0=None
    while x<=2056:
        h=hit((x+S/2,y+S/2)) if x<2050 else None
        if h!=cur:
            if cur: paths.setdefault(cur,[]).append(f"M{x0},{y}h{x-x0}v{S+0.6}h{-(x-x0)}z")
            cur=h; x0=x
        x+=S
    y+=S
A('<g id="hits">')
for d in D: A(f'<path class="hit" data-d="{d["id"]}" d="{" ".join(paths[d["id"]])}"><title>{d["name"]}</title></path>')
A('</g>')
KC={'g':'#7a3b2e','s':'#e2a93b','gr':'#9dbb74'}
for d in D:
    A(f'<g class="detail" data-d="{d["id"]}">')
    if d['id'] in ('turm','enge'):
        A('<path d="M640,452 L628,490 L612,528 L603,545" fill="none" stroke="#1f3a5f" stroke-width="3" stroke-dasharray="7 5"/>')
    if d['id']=='turm':
        A('<rect x="612" y="458" width="32" height="24" fill="rgba(169,205,227,.35)" stroke="#1f3a5f" stroke-width="2.5" stroke-dasharray="6 4"/>')
    if d['id']=='enge':
        for (x,y) in [(676,588),(692,598),(708,607)]: A(f'<path d="M{x-7},{y} a7,7 0 0 1 14,0 z" fill="#2d2114"/>')
    for i in d['items']:
        if i['rect']:
            x,y,w,h=i['rect']; A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{KC[i["kind"]]}" stroke="#2d2114" stroke-width="2"/>')
    for n,i in enumerate(d['items'],1):
        x,y=i['pos']; dx,dy,an={'r':(13,4,'start'),'l':(-13,4,'end'),'t':(0,-13,'middle'),'b':(0,21,'middle')}[i['lab']]
        nm=i['name'].replace('&','&amp;')
        A(f'<g class="mk" data-n="{n}" tabindex="0" role="button" aria-label="{n}: {nm}" transform="translate({x} {y})"><g class="mks"><circle r="9.5"/><text class="mn" y="4">{n}</text><text class="ml" x="{dx}" y="{dy}" text-anchor="{an}">{nm}</text></g></g>')
    A('</g>')
A('</svg>')
svg="\n".join(o)
data=[{k:v for k,v in d.items() if k!='items'}|{'items':[{'name':i['name'],'text':i['text'],'kind':i['kind']} for i in d['items']]} for d in D]
tpl=open(os.path.join(HERE,'karte-vorlage.html'),encoding='utf-8').read()
html=tpl.replace('/*DATA*/',json.dumps(data,ensure_ascii=False)).replace('<!--MAP-->',svg)
open(os.path.join(OUTDIR,'Baldir-Karte-anklickbar.html'),'w',encoding='utf-8').write(html)
print(len(html))
