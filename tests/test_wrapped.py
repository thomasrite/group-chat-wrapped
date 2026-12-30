import unittest, tempfile, zipfile, sys, json
from pathlib import Path
from score import analyse,read,customise
from wrapped import check_print
from film import script,frame,AWARDS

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
            self.assertEqual(frame(d,script(d),2,2.41).size,(720,1280))
if __name__=='__main__':unittest.main()
