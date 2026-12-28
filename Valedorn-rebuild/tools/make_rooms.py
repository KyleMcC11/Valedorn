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
    def hills(s,c,g,plan):
        '''rolling ground: f = flat for n columns, u/d = up or down n steps, each two columns long'''
        for p in plan.split():
            n=int(p[1:])
            if p[0]=='f':
                s.box(c,g,min(s.w-1,c+n-1),s.h-1);c+=n
            for _ in range(n if p[0]!='f' else 0):
                if p[0]=='u': g-=1
                s.box(c,g+1,c+1,s.h-1);s.g[g][c],s.g[g][c+1]=('a','b') if p[0]=='u' else ('y','z')
                if p[0]=='d': g+=1
                c+=2
        return s
    def text(s): return '\n'.join([s.head]+[''.join(r).replace(' ','.') for r in s.g]+s.e)
r=R('First Vow',2,3,2,1,'chapel','nave',.3)
r.box(0,15,63,17).box(43,14,43,14).box(44,13,63,17).cut(0,11,0,14).cut(63,9,63,12)
r.put('shrine 21 15','candles 16 15','candles 26 15','candelabrum 33 15','candelabrum 48 13','banner 38 3','banner 52 3','lantern 29 2','urn 37 15 We carved our names beneath the chapel steps.','window 32 6','grave 8 15','talk 10 15 digger')
r=R('Old Steps',1,3,1,3,'chapel','oldsteps',.45)
r.box(0,0,6,53).cut(0,5,6,8).box(22,15,31,17).cut(31,11,31,14)
for i,y in enumerate(range(15,50,3)):
    r.bar(8,12,y,'=') if i%2==0 else r.bar(14,18,y,'=')
r.box(20,33,31,35).cut(31,29,31,32).box(7,51,31,53).cut(31,47,31,50).box(30,47,30,50,'D').box(20,36,31,46)
r.put('candles 26 15','lantern 28 2','candelabrum 24 33','grave 28 33','candles 24 51','banner 25 3','hint 27 51 The gate is barred from the far side.','lantern 26 47','pilgrim 24 33')
r.bar(21,21,15,'=').box(21,16,21,32,'H').bar(19,19,33,'=').box(19,34,19,50,'H')   # ladders
r.cut(14,0,18,1).put('anchor 16 9','anchor 16 3','bones 27 33')
r=R('Undercrypt',2,4,2,1,'sanctuary','parish',.6)
r.box(0,15,63,17).cut(0,11,0,14).cut(63,11,63,14).box(28,15,32,17,'X').box(12,14,17,14).box(13,13,16,13).box(44,14,49,14)
r.box(20,2,23,4).box(38,2,40,5)
r.put('pilgrim 21 15','pilgrim 47 14','coffin 53 15','tallcandle 50 15','tallcandle 57 15','bones 24 15','bones 10 15','candles 14 13','candles 46 14','lantern 26 2','lantern 35 2','lantern 57 2','hint 30 15 Cracked mortar. A falling blade would break it.','coffin 37 15','urn 60 15 You tied the loose strap of my sword with red silk.')
r=R('Burial Vault',4,4,1,1,'sanctuary','parish',.6)
r.box(0,15,31,17).cut(0,11,0,14).cut(12,0,22,1)
r.bar(12,15,12,'c').bar(18,21,9,'e').bar(12,15,6,'c').bar(18,21,3,'e').bar(12,15,0,'c')
r.put('relic 26 15 ring','candles 24 15','candles 28 15','candelabrum 30 15','coffin 8 15','tallcandle 5 15','tallcandle 12 15','lantern 5 2')
r=R('Broken Bridge',4,3,2,1,'chapel','parish',.5)
r.cut(0,0,63,1).cut(0,0,0,12).cut(63,0,63,12).box(0,0,0,8).box(63,0,63,8)
r.box(0,13,11,17).box(23,13,31,17).box(55,13,63,17).box(32,16,54,17).box(32,15,54,15,'^')
r.bar(14,17,13,'e').bar(18,21,15,'e').bar(34,37,12,'e').bar(40,43,12,'c').bar(46,49,12,'e').bar(51,53,12,'c')
r.put('candelabrum 3 13','bones 27 13','candles 29 13','candelabrum 59 13','hint 27 13 Gold holds the living. Blue holds the dead. Exchange in mid-air.')
r=R('West Walk',6,3,1,1,'sanctuary','parish',.3)
r.box(0,13,31,17).cut(0,9,0,12).cut(31,9,31,12).cut(13,13,17,17).bar(13,17,13,'=').bar(13,15,15,'=')
r.put('shrine 23 13','candles 20 13','candles 26 13','candelabrum 4 13','banner 7 3','banner 26 3','lantern 15 2')
r=R('Smithy',6,4,1,1,'sanctuary','parish',.35)
r.box(0,15,31,17).cut(13,0,17,1)
for y in (12,9,6,3,0): r.bar(13 if y%2 else 15,15 if y%2 else 17,y,'=')
r.box(1,2,6,10).box(6,11,6,14,'T')
r.put('relic 27 15 plunge','pilgrim 22 15','candelabrum 24 15','candelabrum 30 15','vessel 3 15','lantern 22 2','urn 9 15 I left the forge lit for you. It never went out.')
r=R('Tree of Vows',7,2,1,2,'roots','parish',.45)
r.box(0,31,31,35).cut(0,27,0,30).box(27,2,31,26).cut(31,27,31,30).box(27,27,27,30,'T').cut(13,0,19,1)
r.bar(8,13,25,'=').bar(17,22,19,'=').bar(8,13,13,'=').bar(17,22,7,'=').bar(13,19,2,'=')
r.put('pilgrim 18 31','sister 12 22','grave 6 31','grave 22 31','candles 10 31','leaves 2 31','leaves 14 31','hint 24 31 Black thorns. Only something half a ghost could pass.','urn 21 7 I remember your voice before I remember my own.')
r=R('Floodgate',2,5,2,1,'sanctuary','parish',.65)
r.box(0,15,63,17).cut(0,11,0,14).box(63,11,63,14,'B').cut(28,0,32,1).box(38,14,40,14).box(39,13,40,13).box(41,12,46,14).box(52,2,53,9)
r.put('lever 6 15 gate','relic 58 15 mist','pilgrim 20 15','coffin 25 15','tallcandle 22 15','bones 15 15','bones 32 15','bones 57 15','sister 48 10','candles 43 12','candles 55 15','candelabrum 61 15','lantern 12 2','lantern 36 2','water 8 30 15','urn 45 12 Our last harvest tasted of smoke.')
r=R('Sick Ward',8,3,2,1,'roots','parish',.6)
r.box(0,13,63,17).cut(0,9,0,12).cut(63,9,63,12).cut(18,13,22,14).box(18,15,22,15,'^').cut(36,13,42,14).box(36,15,42,15,'^').bar(38,40,11,'=').box(28,12,31,12)
r.put('sister 14 9','pilgrim 27 13','sister 45 8','pilgrim 48 13','shrine 56 13','candles 53 13','candles 59 13','talk 61 13 nun','lantern 10 2','lantern 33 2','lantern 50 2','grave 8 13','grave 25 13')
r=R('Plague Doctor',10,3,1,1,'roots','parish',.7)
r.box(0,13,31,17).cut(0,9,0,12).put('doctor 22 13','candelabrum 5 13','candelabrum 28 13','lantern 10 2','lantern 21 2')
r=R('Bell Tower',7,0,1,2,'cathedral','parish',.4)
r.box(0,33,31,35).cut(13,33,19,35).bar(13,19,33,'=').bar(8,12,28,'c').bar(18,22,23,'e').bar(10,14,18,'c').box(0,13,6,17).cut(0,9,0,12)
r.put('bell 16 2','sister 24 26','lantern 26 2','candles 3 13','candelabrum 25 33','leaves 2 33')
r=R('Belfry',6,0,1,1,'cathedral','parish',.35)
r.box(0,13,31,17).cut(31,9,31,12).put('shrine 23 13','door 9 13','candelabrum 3 13','candelabrum 15 13','candles 20 13','candles 26 13','banner 18 3','lantern 28 2')
r.cut(0,9,0,12).box(16,14,18,17,'B').bar(16,18,13,'=').put('anchor 17 9')
r=R('Reliquary',0,3,1,1,'chapel','parish',.3)
r.box(0,9,31,17).cut(31,5,31,8).put('vessel 8 9','candles 5 9','candles 11 9','candelabrum 16 9','candelabrum 3 9','urn 22 9 Two rings, one niche. Someone always meant to stay behind.')
# ---- the Crimson Citadel
r=R('Outer Wall',4,0,2,1,'iron','rampart',.4)
r.cut(0,0,63,1).cut(0,0,0,12).cut(63,0,63,12).box(0,0,0,8).box(63,0,63,8)
r.box(0,13,13,17).box(14,16,19,17).box(14,15,19,15,'^').box(20,13,35,17).box(25,11,30,12).box(36,16,42,17).box(36,15,42,15,'^').box(43,13,63,17).box(46,12,51,12)
r.bar(15,17,11,'=').bar(38,40,11,'=')
r.put('brazier 60 13','brazier 22 13','warbanner 54 4','ballista 48 12','guard 28 11','guard 50 12','ballista 7 13','brazier 11 13','urn 33 13 He marched out singing. The gate kept the echo.','grave 57 13')
r=R('Watchfire',3,0,1,1,'iron','rampart',.4)
r.cut(0,0,31,1).box(0,13,31,17).cut(0,0,0,12).cut(31,0,31,12).box(0,0,0,8).box(31,0,31,8).box(10,11,16,12)
r.put('beacon 13 11','shrine 24 13','brazier 28 13','talk 27 13 soldier','brazier 3 13','urn 19 13 One fire on the wall, so the dead could find the road home.')
r=R('Barracks',1,0,2,1,'iron','rampart',.3)
r.box(0,13,63,17).cut(0,9,0,12).cut(63,9,63,12).box(28,2,35,5)
r.bar(8,14,9,'=').bar(18,23,6,'=').bar(41,47,9,'=').bar(50,55,6,'=').box(56,2,56,6,'T').box(57,6,62,8).cut(57,3,62,5)
r.put('guard 14 13','guard 44 13','widow 31 9','rack 6 13','rack 22 13','rack 50 13','brazier 3 13','brazier 32 13','brazier 60 13','warbanner 16 2','warbanner 38 2','warbanner 48 2','vessel 60 6','urn 53 6 Forty beds, forty names. Yours was cut the deepest.')
r=R('Siege Lift',0,0,1,3,'iron','rampart',.45)
r.box(20,13,31,17).cut(31,9,31,12).box(0,26,11,28).box(20,36,31,38).box(0,49,31,53).cut(31,45,31,48)
for a,b,y in ((14,18,16),(8,12,19),(14,18,22),(14,18,28),(20,24,31),(13,17,34),(7,11,37),(13,17,40),(7,11,43),(13,17,46)): r.bar(a,b,y,'=')
r.put('lantern 25 2','brazier 28 13','guard 7 26','brazier 2 26','widow 23 25','brazier 28 36','rack 25 36','relic 6 49 thread','brazier 3 49','brazier 10 49','guard 22 49','anvil 17 49','hint 28 13 The lift has fallen. Its chains still hold.')
r=R('Cinder Well',1,1,1,2,'iron','rampart',.5)
r.box(1,31,6,35).cut(0,27,0,30).box(13,30,13,35).box(19,30,19,35).bar(14,18,30,'=').cut(14,35,18,35).box(26,31,30,35)
r.box(7,35,12,35).box(20,35,25,35).box(7,33,12,34,'m').box(20,33,25,34,'m').box(24,13,31,17).cut(31,9,31,12).box(1,12,5,14).bar(6,11,21,'=')
r.put('anchor 16 25','anchor 12 19','anchor 9 14','anchor 16 15','anchor 20 11','brazier 3 31','brazier 28 31','brazier 28 13','vessel 3 12','widow 23 20','hint 4 31 {thread}   Throw the Red Thread to an iron ring.','urn 29 31 The thread runs from my hand to yours. Pull.')
r=R('Iron Foundry',2,1,2,1,'iron','rampart',.4)
r.cut(0,9,0,12).cut(63,9,63,12).box(0,13,11,17).box(12,17,27,17).box(12,15,27,16,'m').box(28,13,38,17).box(39,17,51,17).box(39,15,51,16,'m').box(52,13,63,17).box(30,2,35,4)
r.bar(43,46,12,'=')
r.put('anchor 16 6','anchor 23 6','vent 31 13 0','vent 36 13 1.2','vent 44 12 0.6','vent 58 13 0','guard 33 13','widow 46 7','anvil 8 13','anvil 55 13','brazier 3 13','brazier 61 13','urn 53 13 They melted the bells first. Then the plows. Then the rings.')
r=R('Red Keep',4,1,2,1,'iron','rampart',.3)
r.box(0,13,63,17).cut(0,9,0,12).cut(63,9,63,12).box(16,12,43,12).box(19,11,40,11).box(22,10,37,10)
r.bar(10,14,8,'=').bar(45,49,8,'=')
r.put('guard 14 13','guard 30 10','guard 46 13','widow 38 6','warbanner 8 2','warbanner 20 2','warbanner 40 2','warbanner 52 2','brazier 24 10','brazier 35 10','brazier 5 13','shrine 57 13','brazier 53 13','brazier 61 13','urn 12 8 Until one remains, I said. I never asked which.')
r=R('Headless General',6,1,1,1,'iron','rampart',.35)
r.box(0,13,31,17).cut(0,9,0,12).box(16,0,18,1,'B')
r.put('general 23 13','anchor 7 6','anchor 25 6','anchor 17 4','brazier 3 13','brazier 29 13','warbanner 11 2','warbanner 23 2')
# ---- the Starving Kingdom
r=R('Harvest Road',4,5,2,1,'wheat','fields',.4)
r.cut(0,0,63,17).box(0,0,0,10).box(63,0,63,10).hills(0,15,'f10 u3 f5 d2 f4 u3 f6 d4 f15')
r.put('scarecrow 7 15','fence 19 12','stook 17 12','reaper 27 14','carcass 38 11','reaper 39 11','talk 47 15 miller','shrine 55 15','stook 60 15','cart 51 15','urn 60 15 You said the fields would feed us all our lives. They did.','hint 3 15 Run downhill and the hill runs with you. {dash}, as Caelen   Roll.')
r=R('Broken Mill',6,5,1,2,'wheat','fields',.45)
r.cut(0,2,0,14).box(0,2,0,10).box(1,15,12,17).box(9,2,12,9).box(9,18,12,28).box(18,6,31,35).cut(31,2,31,5).box(0,33,17,35).box(0,18,0,32)
r.put('relic 4 33 grip','stook 7 33','lantern 5 18','lantern 15 2','fence 5 15','stook 3 15','stook 27 6','scarecrow 23 6','urn 8 33 Up there the sails still turn. I counted them until I forgot your name.','hint 14 33 Press against the stone and hold. Then leap.')
r=R('Fields of Want',7,4,3,2,'wheat','fields',.4)
r.cut(0,0,95,35).box(0,0,0,19).box(95,0,95,10).box(95,15,95,28).hills(0,24,'f10 d4 f4 u2 f6 d5 f4 u3 f6 d4 f5 u2 f5 d3 f10')
r.bar(61,65,25,'=').bar(68,72,22,'c').bar(61,65,19,'e').bar(69,74,16,'=').box(86,15,95,16)
r.put('anchor 80 9','anchor 60 13','scarecrow 5 24','stook 8 24','fence 28 26','reaper 20 28','reaper 30 26','carcass 45 31','pilgrim 44 31','widow 50 20','reaper 55 28','cart 54 28','stook 57 28','scarecrow 69 32','reaper 77 30','stook 79 30','shrine 90 33','candles 93 33','fence 88 33','urn 70 32 He asked for one grain from every house. Then he asked again.','stook 90 15','scarecrow 88 15')
r=R('The Granary',10,4,1,1,'wheat','fields',.4)
r.cut(0,11,0,14).box(1,15,30,17).box(12,13,20,14).bar(23,27,10,'=')
r.put('vessel 25 10','stook 14 13','stook 18 13','stook 28 15','stook 5 15','lantern 8 2','lantern 24 2','candles 22 15','talk 26 15 granary')
r=R('The Empty Table',10,5,1,1,'wheat','fields',.4)
r.cut(0,0,30,14).box(0,0,0,10).box(1,15,30,17).box(31,0,31,17)
r.put('famine 23 15','longtable 16 15','candelabrum 4 15','candelabrum 28 15')
# ---- the Cathedral of Silence
r=R('The Silent Nave',8,0,3,2,'cathedral','silence',.4)
r.box(0,15,21,17).box(31,15,39,17).box(53,15,95,17).box(70,14,95,14).box(74,13,95,13).box(78,12,95,12)
r.hills(1,32,'f17 u2 f8 d2 f6 u2 f7 d2 f42')
r.cut(95,28,95,31).bar(51,54,27,'=').bar(46,49,24,'=').bar(51,54,21,'=').bar(46,49,18,'=')
r.put('door 5 15','hint 10 15 They kneel and listen. Her steps make no sound. His do.','hushed 17 15','hushed 35 15','anchor 46 6','hushed 63 15','vessel 91 12','candles 84 12','candles 94 12','candelabrum 80 12','urn 60 15 They cut the tongues from the bells first. Then they looked at one another.','candelabrum 2 15',
 'shrine 8 32','candles 5 32','candles 11 32','talk 14 32 verger','coffin 37 32','hushed 60 32','hushed 72 32','coffin 66 32','tallcandle 57 32','tallcandle 79 32','candles 84 32','bones 47 30')
r=R('The Long Fall',11,1,1,5,'cathedral','silence',.45)
r.cut(0,10,0,13).box(0,14,8,16)
r.box(18,22,31,24).bar(23,29,21,'^').box(0,31,13,33).bar(2,8,30,'^').box(16,45,31,47).bar(21,28,44,'^').box(0,55,11,57).box(14,69,31,71).bar(19,28,68,'^')
for a,b,y,c in ((11,15,19,'='),(8,13,27,'='),(17,21,36,'='),(24,28,41,'='),(9,13,50,'='),(16,20,60,'='),(23,27,64,'='),(6,10,74,'='),(11,15,78,'='),(20,24,83,'=')): r.bar(a,b,y,c)
r.box(0,88,31,89).cut(12,88,19,89).bar(12,19,88,'=')
r.put('hint 5 14 It is a long way down. She falls more slowly than he does.','candles 2 14','hushed 7 55','candles 3 55','candelabrum 1 55','urn 9 55 I was the last to fall silent. I had only wanted to say goodnight.','sister 22 57','widow 10 38','lantern 26 71','candles 28 88','bones 6 88','bones 24 88','sister 8 82')
r=R('The Named Dead',9,6,3,2,'cathedral','silence',.5)
r.cut(76,0,83,1).box(0,15,95,17).bar(74,78,3,'=').bar(84,88,7,'=').bar(72,76,11,'=')
r.cut(56,15,63,16).bar(56,63,16,'^').cut(36,15,44,16).bar(36,44,16,'^').bar(39,41,12,'c').box(9,15,13,17,'X')
r.box(0,32,95,35).cut(0,28,0,31).bar(15,19,20,'=').bar(8,12,24,'=').bar(14,18,28,'=')
r.box(58,30,66,31).box(60,28,64,29).cut(46,32,52,32).bar(46,52,32,'^')
r.put('candles 90 15','coffin 86 15','hushed 68 15','tallcandle 70 15','hushed 50 15','coffin 47 15','sister 30 10','hushed 24 15','coffin 28 15','tallcandle 20 15','hint 17 15 The floor is cracked here too. It is hollow below.','urn 4 15 Every name in Valedorn is cut into these walls. Ours has been scratched out twice.',
 'shrine 23 32','candles 20 32','candles 26 32','candelabrum 30 32','tallcandle 4 32','hushed 38 32','coffin 41 32','widow 56 26','bones 62 28','hushed 72 32','hushed 80 32','coffin 76 32','vessel 91 32','candles 88 32','candles 93 32')
r=R('Where Death Waits',8,7,1,1,'cathedral','silence',.5)
r.box(0,14,31,17).cut(31,10,31,13)
r.put('death 9 14','stair 16 14','candles 3 14','candles 28 14')
r=R('Where Two Stand',5,8,3,2,'cathedral','cradle',.3)
r.cut(1,0,94,1).box(0,14,17,17).box(23,12,39,16).box(50,9,63,12).box(28,25,44,28).box(48,22,58,24).box(70,20,95,35)
r.bar(42,44,12,'c').bar(46,48,10,'e').bar(66,69,13,'=').bar(65,68,17,'=').bar(18,21,18,'=').bar(23,26,21,'=').bar(72,79,5,'=')
r.box(1,35,69,35).bar(1,69,34,'^')
r.put('door 5 14','hint 9 14 When one of you strikes, so does the other. {swap} changes who leads.','shrine 13 14','candles 11 14','candles 16 14','grave 26 12','grave 37 12','pilgrim 30 12','pilgrim 35 12','sister 33 8','guard 58 9','candles 52 9','widow 46 18','reaper 37 25','urn 42 25 They say she had a child. They say that was the start of all of it.','anchor 64 5','anchor 63 15','vessel 77 5','hushed 78 20','tallcandle 74 20','guard 84 20','candles 88 20','candles 93 20','stair 91 20')
r=R('What She Kept',9,9,2,1,'cathedral','cradle',.35)
r.cut(1,0,62,1).box(0,14,63,17).cut(63,10,63,13).bar(17,22,10,'=').bar(25,31,7,'=').bar(36,41,10,'=')
r.put('door 4 14','talk 13 14 nurse','urn 28 7 In a careful hand, folded very small: I have tried everything but letting go.','candles 9 14','candles 24 14','candles 44 14','shrine 52 14','candles 55 14','tallcandle 60 14')
r=R('The Cradle',11,9,1,1,'cathedral','cradle',.35)
r.cut(1,0,30,1).box(0,14,31,17).cut(0,10,0,13)
r.put('mother 23 14','stair 16 14','candles 3 14','candles 28 14')
open('data/rooms.txt','w').write('''# Valedorn rooms. Each room is drawn in letters; one letter is one 20-pixel tile.
#   # stone      = ledge (drop with Down+Jump)    c gold ledge, holds Caelen    e blue ledge, holds Elara
#   H ladder    ^ spikes     X cracked floor     T thorns     D barred gate     m molten iron     B grate, opens when the General falls     . open air
#   ab slope rising to the right     yz slope falling to the right
# Header:  @ name | map column,row | width,height in screens | stone theme | backdrop | fog
# Then things to place:  + kind column ground-row extra
'''+'\n\n'.join(x.text() for x in out)+'\n')
