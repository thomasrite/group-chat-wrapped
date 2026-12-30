import unittest, tempfile, zipfile, sys, json
from pathlib import Path
from score import analyse,read,customise,first_names
from wrapped import check_print
from film import script,frame,AWARDS,reveal,length,cues,soundtrack
from stats import census,compose,wanted,FACTS
from page import poster

CHAT="""[31/12/2025, 23:59:00] Before: Did anybody reply?
[01/01/2026, 00:00:00] Ana: Why?
[01/01/2026, 00:01:01] Ana: Who’s coming?
[01/01/2026, 00:02:02] Ana: just leaving
[01/01/2026, 00:03:03] Ben: WORDS
[01/01/2026, 00:04:04] Cam: Fair
[01/01/2026, 02:45:01] Dan: you owe me a tenner
[01/01/2026, 12:00:00] Cam: WHY ARE WE SHOUTING
[01/01/2026, 12:05:00] Ben: she brought the air fryer
[01/01/2026, 12:05:30] Cam: 😂
[01/01/2026, 12:06:00] Cam: hahaha
[01/01/2026, 12:07:00] Dan: lol
[01/01/2026, 12:10:01] Ana: lmao
[01/01/2026, 13:00:00] Cam: did it fit?
[31/12/2026, 23:59:59] Ana: yep
[01/01/2027, 00:00:00] After: lol""".replace('WORDS','word '*80)
class Tests(unittest.TestCase):
    def setUp(self):
        self.data,self.quotes,self.names=analyse(CHAT,'uk')
    def test_dates(self):
        self.assertEqual(self.data['range'],['2026-01-01','2026-12-31'])
        self.assertEqual(self.data['total'],14)
        self.assertEqual(self.data['people'],4)
        self.assertNotIn('Before',self.names)
        self.assertNotIn('After',self.names)
    def test_formats(self):
        data=analyse('12/31/26, 11:59 PM - Sam: yo\n12/31/26, 11:59 PM - Ben: good\n2/31/26, 11:59 PM - Cam: invalid','us')[0]
        self.assertEqual(data['total'],2)
        with self.assertRaises(ValueError):analyse('31/12/25, 11:59 pm - Sam: yo','uk')
    def test_scores(self):
        self.assertEqual({a['key']:a['n'] for a in self.data['awards']},dict(beg=1,cool=1,aired=1,planner=1,solo=2,book=1,night=1,late=1,revive=1,cash=1,mouth=5,caps=1))
        self.assertEqual(self.quotes,[(2,2,'she brought the air fryer')])
    def test_no_leak(self):
        d=customise(self.data,{},self.quotes)
        self.assertFalse(any(s in json.dumps(d) for s in [*self.names,'air fryer']))
        self.assertNotIn('quote',d)
    def test_ties(self):
        d=analyse('2026-01-01, 00:01 - Q: hello\n2026-01-01, 00:02 - W: ok','uk')[0]
        self.assertEqual(d['awards'],[{'key':'mouth','id':1,'n':1}])
    def test_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'chat.zip'
            with zipfile.ZipFile(p,'w') as f:
                f.writestr('folder/_chat.txt',CHAT)
                f.writestr('../test.txt','oops')
            self.assertEqual(read(p),CHAT)
    def test_edits(self):
        d=customise(self.data,{'pick':['beg'],'names':{'1':'T'},'quote':1},self.quotes)
        self.assertEqual(d['quote']['text'],self.quotes[0][2])
        self.assertEqual(d['awards'][0]['name'],'T')
        for edit in [{'scores':{}},{'pick':['missing']},{'quote':0},{'quote':True},{'names':{'1':'0777777777777'}},{'lines':{'cool':'https://invalid'}}]:
            with self.assertRaises(ValueError):customise(self.data,edit,self.quotes)
    def test_sensitive_context(self):
        ctx={}
        stats=analyse(CHAT,"uk",ctx)[0]
        self.assertEqual(stats,self.data)
        self.assertEqual(ctx[("cool",3)][0][-1],(3,"Fair"))
        self.assertNotIn("Before",str(ctx))
        self.assertNotIn("After",str(ctx))
    def test_missing_glyph(self):
        with self.assertRaises(ValueError):check_print(customise(self.data,{'names':{'1':'🚀'}},self.quotes))
    def test_typeset(self):
        for k in AWARDS:
            d=customise(self.data,{'pick':[k],'names':{str(i):'M'*18 for i in range(1,5)},'lines':{k:'W'*66}},self.quotes)
            check_print(d)
            self.assertEqual(frame(d,script(d),2,reveal(k)+1.9).size,(720,1280))
    def test_suspense(self):
        """Nothing gives the winner away before the reveal."""
        for k in AWARDS:
            films=[customise(self.data,{'pick':[k],'names':{str(i):n for i in range(1,5)},'lines':{k:n}},self.quotes) for n in ('Tom','Maya')]
            shots=lambda t:[frame(d,script(d),2,t).tobytes() for d in films]
            self.assertEqual(*shots(reveal(k)-.03))
            self.assertNotEqual(*shots(reveal(k)+.3))
            self.assertGreaterEqual(length(k)-reveal(k),4)
        self.assertGreater(reveal('aired'),reveal('beg'))
    def test_soundtrack(self):
        for pick in (['beg'],['beg','aired'],['beg','cool','aired','night','late']):
            for extra in ({},{'quote':1}):
                acts=script(customise(self.data,{'pick':pick,**extra},self.quotes))
                self.assertEqual(len(cues(acts)),len(pick)+len(extra))
                self.assertTrue(all(b%1==0 for _,b in cues(acts)))
                self.assertIn('atrim',soundtrack(acts))
    STATS="""[01/02/2026, 09:00:00] The Lads: \u200eMessages and calls are end-to-end encrypted.
[01/02/2026, 09:00:00] The Lads: \u200eAna created this group
[01/02/2026, 10:00:00] Ana: Fuck FUCKING fuuuck
and shit 😂😂
[01/02/2026, 10:01:00] Ben: a pint in Scunthorpe with Arsenal and shiitake 🤣
[01/02/2026, 10:02:00] Ana: Pints? pinting
\u200e[01/02/2026, 10:03:00] Ben: \u200eimage omitted
[01/02/2026, 10:04:00] Ana: twat
[01/01/2027, 10:04:00] Ana: fuck
fuck"""
    def test_census(self):
        c=census(self.STATS,'uk',[['pint','pints']])
        self.assertEqual(c['board'],[{'id':1,'n':3},{'id':2,'n':2}])
        self.assertEqual(c['swears'],{'total':5,'words':[['fuck',3],['shit',1],['twat',1]],'most':{'id':1,'n':5},'least':{'id':2,'n':0}})
        self.assertEqual((c['laughs']['total'],c['laughs']['joy'],c['laughs']['rofl']),(3,2,1))
        self.assertEqual(c['words'],[{'n':2,'id':1,'by':1}])
        self.assertEqual(c['facts']['media']['n'],1)
        self.assertEqual(c['total'],analyse(self.STATS,'uk')[0]['total'])
    def test_stats_edits(self):
        edit={'names':{'1':'T'},'stats':{'order':['laughs','swears'],'titles':{'swears':'Potty|mouths'},'picks':[{'words':['pint','pints'],'title':'Pint|watch'},{'fact':'media'}]}}
        page=compose(census(self.STATS,'uk',wanted(edit)),edit)
        self.assertEqual([p['value'] for p in page['picks']],['2','1'])
        self.assertEqual(page['picks'][0]['who'],'T said 1')
        self.assertFalse(any(n in json.dumps(page) for n in ('Ana','Ben','Lads')))
        for bad in [{'total':9},{'picks':[{'fact':'nope'}]},{'picks':[{'fact':'media','value':'9'}]},{'picks':[{'fact':'media'}]*2},{'picks':[{'words':['zebra'],'title':'Zoo'}]},{'order':['board','board']},{'notes':{'board':'x'*65}}]:
            with self.assertRaises(ValueError):compose(census(self.STATS,'uk',wanted({'stats':bad})),{'stats':bad})
    def test_stats_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            for text in (CHAT,self.STATS):
                raw=census(text,'uk')
                for picks in (None,[{'fact':k} for k in list(raw['facts'])[:3]],[]):
                    edit={'names':{str(i):'M'*18 for i in range(1,5)},'stats':{} if picks is None else {'picks':picks}}
                    data={'sample':False,'stats':compose(raw,edit)}
                    self.assertEqual(poster(data,Path(tmp)/'x.png').width,1440)
    def test_sample_adds_up(self):
        d=json.loads((Path(__file__).parent.parent/'examples/sample.json').read_text(encoding='utf8'))
        self.assertEqual(sum(p['n'] for p in d['stats']['board']),d['total'])
        self.assertEqual((d['stats']['total'],len(d['stats']['board'])),(d['total'],d['people']))
        check_print(d)
    def test_first_names(self):
        full=['Tom Pritchard','tom reed','Maya \U0001f338','~ Big Dave From Leeds FC','+44 7700 900123','Mum','JJ','SARAH Jones','Dr Shah','Zoë O’Neill','محمد','Ben','Ben']
        got=first_names({n+' '*k:k+1 for k,n in enumerate(full)})
        self.assertEqual(list(got.values()),['Tom P','Tom R','Maya','Big Dave','Mate 5','Mum','JJ','Sarah','Dr Shah','Zoë','Mate 11','Ben','Ben 2'])
        check_print(customise(self.data,{'names':got},self.quotes))
        self.assertTrue(all(len(n)<=18 for n in first_names({'x'*60+' '+'y'*50:1,'x'*60+' z':2,'x'*60:3}).values()))
if __name__=='__main__':unittest.main()
