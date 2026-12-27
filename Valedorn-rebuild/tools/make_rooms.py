"""First draft of data/rooms.txt. After this, edit rooms.txt by hand; it is plain text."""
out=[]
class R:
    def __init__(s,name,c,r,w,h,theme,bg,fog=.35):
        s.w,s.h=w*32,h*18;s.g=[[' ']*s.w for _ in range(s.h)];s.e=[];s.head=f'@ {name} | {c},{r} | {w},{h} | {theme} | {bg} | {fog}'
        s.box(0,0,s.w-1,1);s.box(0,0,0,s.h-1);s.box(s.w-1,0,s.w-1,s.h-1);out.append(s)
    def box(s,c0,r0,c1,r1,ch='#'):
        for y in range(r0,r1+1):
            for x in range(c0,c1+1): s.g[y][x]=ch
        return s
    def cut(s,c0,r0,c1,r1): return s.box(c0,r0,c1,r1,' ')
    def bar(s,c0,c1,r,ch): return s.box(c0,r,c1,r,ch)
    def put(s,*items):
        for i in items: s.e.append('+ '+i)
        return s
    def text(s): return '\n'.join([s.head]+[''.join(r).replace(' ','.') for r in s.g]+s.e)
r=R('First Vow',2,3,2,1,'chapel','nave',.3)
r.box(0,15,63,17).box(43,14,43,14).box(44,13,63,17).cut(0,11,0,14).cut(63,9,63,12)
r.put('shrine 21 15','candles 16 15','candles 26 15','candelabrum 33 15','candelabrum 48 13','banner 38 3','banner 52 3','column 12 15','column 41 15','column 58 13','lantern 29 2','urn 37 15 We carved our names beneath the chapel steps.','window 32 6','grave 8 15')
r=R('Old Steps',1,3,1,3,'chapel','belltower',.45)
r.box(0,0,6,53).cut(0,5,6,8).box(22,15,31,17).cut(31,11,31,14)
for i,y in enumerate(range(15,50,3)):
    r.bar(8,12,y,'=') if i%2==0 else r.bar(14,18,y,'=')
r.box(20,33,31,35).cut(31,29,31,32).box(7,51,31,53).cut(31,47,31,50).box(30,47,30,50,'D').box(20,36,31,46)
r.put('candles 26 15','lantern 28 2','candelabrum 24 33','grave 28 33','candles 24 51','banner 25 3','hint 27 51 The gate is barred from the far side.','lantern 26 47','pilgrim 24 33')
r=R('Undercrypt',2,4,2,1,'sanctuary','crypt',.6)
r.box(0,15,63,17).cut(0,11,0,14).cut(63,11,63,14).box(28,15,32,17,'X').box(12,14,17,14).box(13,13,16,13).box(44,14,49,14)
r.box(20,2,23,4).box(38,2,40,5)
r.put('pilgrim 21 15','pilgrim 47 14','candles 14 13','candles 46 14','lantern 26 2','lantern 35 2','lantern 57 2','column 9 15','column 24 15','column 36 15','column 54 15','hint 30 15 Cracked mortar. A falling blade would break it.','grave 40 15','grave 7 15','urn 60 15 You tied the loose strap of my sword with red silk.')
r=R('Burial Vault',4,4,1,1,'sanctuary','vault',.6)
r.box(0,15,31,17).cut(0,11,0,14).cut(12,0,22,1)
r.bar(12,15,12,'c').bar(18,21,9,'e').bar(12,15,6,'c').bar(18,21,3,'e').bar(12,15,0,'c')
r.put('relic 26 15 ring','candles 24 15','candles 28 15','candelabrum 30 15','grave 7 15','grave 10 15','lantern 5 2')
r=R('Broken Bridge',4,3,2,1,'chapel','bridge',.5)
r.cut(0,0,63,1).cut(0,0,0,12).cut(63,0,63,12).box(0,0,0,8).box(63,0,63,8)
r.box(0,13,11,17).box(23,13,31,17).box(55,13,63,17).box(32,16,54,17).box(32,15,54,15,'^')
r.bar(14,17,13,'e').bar(18,21,15,'e').bar(34,37,12,'e').bar(40,43,12,'c').bar(46,49,12,'e').bar(51,53,12,'c')
r.put('candelabrum 3 13','grave 26 13','candles 29 13','candelabrum 59 13','hint 27 13 Gold holds the living. Blue holds the dead. Exchange in mid-air.')
r=R('West Walk',6,3,1,1,'sanctuary','reliquary',.3)
r.box(0,13,31,17).cut(0,9,0,12).cut(31,9,31,12).cut(13,13,17,17).bar(13,17,13,'=').bar(13,15,15,'=')
r.put('shrine 23 13','candles 20 13','candles 26 13','candelabrum 4 13','banner 7 3','banner 26 3','column 10 13','column 29 13','lantern 15 2')
r=R('Smithy',6,4,1,1,'sanctuary','citadel',.35)
r.box(0,15,31,17).cut(13,0,17,1)
for y in (12,9,6,3,0): r.bar(13 if y%2 else 15,15 if y%2 else 17,y,'=')
r.box(1,2,6,10).box(6,11,6,14,'T')
r.put('relic 27 15 plunge','pilgrim 22 15','candelabrum 24 15','candelabrum 30 15','vessel 3 15','lantern 22 2','column 19 15','urn 9 15 I left the forge lit for you. It never went out.')
r=R('Tree of Vows',7,2,1,2,'roots','tree',.45)
r.box(0,31,31,35).cut(0,27,0,30).box(27,2,31,26).cut(31,27,31,30).box(27,27,27,30,'T').cut(13,0,19,1)
r.bar(8,13,25,'=').bar(17,22,19,'=').bar(8,13,13,'=').bar(17,22,7,'=').bar(13,19,2,'=')
r.put('pilgrim 18 31','sister 12 22','grave 6 31','grave 22 31','candles 10 31','leaves 2 31','leaves 14 31','hint 24 31 Black thorns. Only something half a ghost could pass.','urn 21 7 I remember your voice before I remember my own.')
r=R('Floodgate',2,5,2,1,'sanctuary','ossuary',.65)
r.box(0,15,63,17).cut(0,11,0,14).cut(28,0,32,1).box(38,14,40,14).box(39,13,40,13).box(41,12,46,14).box(52,2,53,9)
r.put('lever 6 15 gate','relic 58 15 mist','pilgrim 20 15','sister 48 10','candles 43 12','candles 55 15','candelabrum 61 15','lantern 12 2','lantern 36 2','column 16 15','column 34 15','water 8 30 15','urn 45 12 Our last harvest tasted of smoke.')
r=R('Sick Ward',8,3,2,1,'roots','ward',.6)
r.box(0,13,63,17).cut(0,9,0,12).cut(63,9,63,12).cut(18,13,22,14).box(18,15,22,15,'^').cut(36,13,42,14).box(36,15,42,15,'^').bar(38,40,11,'=').box(28,12,31,12)
r.put('sister 14 9','pilgrim 27 13','sister 45 8','pilgrim 48 13','shrine 56 13','candles 53 13','candles 59 13','lantern 10 2','lantern 33 2','lantern 50 2','grave 8 13','grave 25 13','column 5 13')
r=R('Plague Doctor',10,3,1,1,'roots','ward',.7)
r.box(0,13,31,17).cut(0,9,0,12).put('doctor 22 13','candelabrum 5 13','candelabrum 28 13','lantern 10 2','lantern 21 2','column 2 13')
r=R('Bell Tower',7,0,1,2,'cathedral','belltower',.4)
r.box(0,33,31,35).cut(13,33,19,35).bar(13,19,33,'=').bar(8,12,28,'c').bar(18,22,23,'e').bar(10,14,18,'c').box(0,13,6,17).cut(0,9,0,12)
r.put('bell 16 2','sister 24 26','lantern 26 2','candles 3 13','candelabrum 25 33','leaves 2 33')
r=R('Belfry',6,0,1,1,'cathedral','cathedral',.35)
r.box(0,13,31,17).cut(31,9,31,12).put('shrine 23 13','door 9 13','candelabrum 3 13','candelabrum 15 13','candles 20 13','candles 26 13','banner 18 3','lantern 28 2')
r=R('Reliquary',0,3,1,1,'chapel','reliquary',.3)
r.box(0,9,31,17).cut(31,5,31,8).put('vessel 8 9','candles 5 9','candles 11 9','candelabrum 16 9','candelabrum 3 9','urn 22 9 Two rings, one niche. Someone always meant to stay behind.')
open('data/rooms.txt','w').write('''# Valedorn rooms. Each room is drawn in letters; one letter is one 20-pixel tile.
#   # stone      = ledge (drop with Down+Jump)    c gold ledge, holds Caelen    e blue ledge, holds Elara
#   ^ spikes     X cracked floor     T thorns     D barred gate     . open air
# Header:  @ name | map column,row | width,height in screens | stone theme | backdrop | fog
# Then things to place:  + kind column ground-row extra
'''+'\n\n'.join(x.text() for x in out)+'\n')
