"""Local, order-stable scoring for the 2026 edition. Python 3.10+."""
import re, zipfile, collections, datetime, unicodedata
from pathlib import Path

# Key, on-screen name, short unit singular and plural, stock punchline.
AWARDS = {
 'beg': ('Biggest|beg', 'triple text','triple texts', 'They saw the first one, mate.'),
 'cool': ('Most nonchalant|prick','tiny reply to an essay','tiny replies to essays','Could’ve saved a syllable there.'),
 'aired': ('Most|aired','question met with silence','questions met with silence','The other chat was buzzing.'),
 'night': ('Go the fuck|to bed','message from 2 to 5am','messages from 2 to 5am','Even the burglars are home.'),
 'late': ('On my way,|my arse','departure update','departure updates','Sent from the shower, presumably.'),
 'planner': ('The group’s|unpaid PA','planning question','planning questions','Apparently nobody else has a calendar.'),
 'solo': ('Talking to|yourself','follow-up to your own question','follow-ups to your own questions','Glad you two got that sorted.'),
 'book': ('Weapon of mass|discussion','80+ word epic','80+ word epics','Put a contents page on it.'),
 'revive': ('The grave|digger','chat revival','chat revivals','It died for a reason.'),
 'cash': ('The Monzo|mafia','money reminder','money reminders','It’s £1.40. Give us a minute.'),
 'caps': ('Biggest|bitch fit','all-caps outburst','all-caps outbursts','We can hear you in lowercase.'),
 'mouth': ('Professional|gobshite','message','messages','Do your thumbs get annual leave?')
}
HEADER=re.compile(r'^\[?(\d{1,4})[./-](\d{1,2})[./-](\d{1,4}),?\s+(\d{1,2}):(\d\d)(?::(\d\d))?\s*([ap]\.?m\.?)?\s*(?:\]\s*(?:-\s*)?|[-–]\s+)(.*)$',re.I)
TRIM=dict.fromkeys(map(ord,'\u200e\u200f\u202a\u202b\u202c\u202d\u202e\ufeff\u2066\u2067\u2068\u2069'))
LAUGH=re.compile(r'😂|🤣|\b(?:l+o+l+|lmao+|lmfao+|rofl|(?:ha){2,}h?|(?:ah){2,}a?)\b',re.I)
SMALL=re.compile(r'(?:k|ok|okay|fair|fair enough|mad|lol|nice|cool|sound|calm|peak|wild|damn|yh|yeah|right|true|decent|sure|yep|wow|👍[🏻-🏿]?)[.! ]*',re.I)
PLAN=re.compile(r"\b(who['’]?s (coming|in|free|about|up for)|who is (coming|free|in)|what time (are we|shall we|we meeting)|shall i book|are we still on|is everyone free|anyone free|can everyone do)\b",re.I)
LATE=re.compile(r'\b(on my way|otw|just leaving|5 min(ute)?s away)\b',re.I)
CASH=re.compile(r'\b(pay me back|you owe|owe me|bank details|monzo request|send me (the )?money|transfer me)\b',re.I)
PRIVATE=re.compile(r'https?[:/]|www\.|@|(?:\d[\s+().-]*){5}|omitted|deleted this message|message was deleted|<attached|file attached',re.I)
# iPhone exports file group notices under a sender, marked with an invisible character. They are not messages.
NOTICE=re.compile(r"end-to-end encrypted|\b(?:created|left|joined) (?:this |the |using |via )?.*\b(?:group|link|community)|\b(?:added|removed) |^.{1,80} left\.?$|changed (?:the|this|their|to|your)\b|now an admin|(?:turned|pinned|updated|reset) .*(?:messages?|timer|settings|link|admin)",re.I)
LIMIT=50*1024**2

def read(path):
    path=Path(path)
    if path.suffix.lower()=='.zip':
        with zipfile.ZipFile(path) as z:
            entries=[i for i in z.infolist() if i.filename.lower().endswith('.txt') and '__MACOSX' not in i.filename]
            main=[i for i in entries if i.filename.split('/')[-1]=='_chat.txt']
            if len(main or entries)!=1: raise ValueError('Please extract and select just the chat .txt')
            file=(main or entries)[0]
            if file.file_size>LIMIT: raise ValueError('Chat is over 50 MiB')
            with z.open(file) as f: data=f.read(LIMIT+1)
    else:
        with path.open('rb') as f: data=f.read(LIMIT+1)
    if len(data)>LIMIT: raise ValueError('Chat is over 50 MiB')
    return data.decode('utf-8-sig')

def messages(text,order,full=False):
    """Yield each 2026 message: its first line, or all of its lines when full."""
    if order not in ('uk','us'): raise ValueError('Choose uk for day first or us for month first')
    held=None
    for line in text.splitlines():
        plain=line.translate(TRIM).strip()
        m=HEADER.match(plain)
        if not m:
            if held and full: held[2]+='\n'+plain
            continue
        if held: yield tuple(held)
        held=parse(m,order,line)
    if held: yield tuple(held)

def parse(m,order,line):
    a,b,c,h,minute,s,ap,body=m.groups()
    name,sep,msg=body.partition(': ')
    if not sep or not name.strip() or len(name)>120: return
    if ': \u200e' in line and NOTICE.search(msg): return
    y,mo,d=map(int,(a,b,c) if len(a)==4 else (c,b,a) if order=='uk' else (c,a,b))
    if y not in (26,2026): return
    h=int(h)
    if ap:
        if not 1<=h<=12: return
        h=h%12+(12 if ap.lower().startswith('p') else 0)
    try: time=datetime.datetime(2026,mo,d,h,int(minute),int(s or 0))
    except ValueError: return
    return [time,name.strip(),msg.strip()]

def analyse(text,order,contexts=None):
    scores={k:collections.Counter() for k in AWARDS}
    ids={}; prev=None; run=collections.deque(maxlen=3); counted=False
    first=last=None; total=0; best=[]; candidate=None
    def finish():
        if candidate and candidate[3]:
            best.append((len(candidate[3]),candidate[1],candidate[2]))
            best.sort(key=lambda x:-x[0])
            del best[5:]
    recent=collections.deque(maxlen=3)
    for t,who,msg in messages(text,order):
        first=min(first,t) if first else t
        last=max(last,t) if last else t
        pid=ids.setdefault(who,len(ids)+1)
        if contexts is not None: recent.append((pid,msg[:240]))
        def mark(k,ident=pid,omit_last=False):
            scores[k][ident]+=1
            if contexts is not None:
                bucket=contexts.setdefault((k,ident),[])
                if len(bucket)<3:
                    snippet=list(recent)
                    bucket.append(snippet[:-1] if omit_last else snippet)
        total+=1; mark('mouth')
        words=len(msg.split())
        dt=(t-prev[0]).total_seconds() if prev else -1
        same=prev and pid==prev[1]
        if not same or not 0<=dt<=600: run.clear(); counted=False
        run.append(t)
        if not counted and len(run)==3 and (t-run[0]).total_seconds()<=600:
            mark('beg'); counted=True
        if prev and dt>=0:
            if dt<=600 and not same and prev[2]>=40 and SMALL.fullmatch(msg): mark('cool')
            if prev[3] and dt>=21600: mark('aired',prev[1],True)
            if prev[3] and same and dt<=300: mark('solo')
            if dt>=172800: mark('revive')
        if 2<=t.hour<5: mark('night')
        if LATE.search(msg): mark('late')
        if PLAN.search(msg): mark('planner')
        if CASH.search(msg): mark('cash')
        if words>=80: mark('book')
        if words>=3 and msg.isupper() and sum(c.isalpha() for c in msg)>=12: mark('caps')
        prev=(t,pid,words,msg.endswith(('?','？')))
        laugh=bool(LAUGH.search(msg))
        if candidate and (not laugh or not 0<=(t-candidate[0]).total_seconds()<=300):
            finish(); candidate=None
        if laugh:
            if candidate and pid!=candidate[1]: candidate[3].add(pid)
        elif 4<=len(msg)<=118 and not PRIVATE.search(msg):
            candidate=(t,pid,msg,set())
    finish()
    if not total: raise ValueError('No supported 2026 messages. Check date format and export.')
    if len(ids)<2: raise ValueError('Need at least two distinct 2026 senders.')
    return {'sample':False,'people':len(ids),'total':total,'range':[x.date().isoformat() for x in (first,last)],
            'awards':[{'key':k,'id':min(c,key=lambda i:(-c[i],i)),'n':max(c.values())} for k,c in scores.items() if c]},best,ids

# Words that need the next one to make sense: "Big Dave", "Uncle Phil", "Dr Shah".
LEAD=set('big little lil wee old young fat tall mad mr mrs ms miss dr prof sir uncle aunty auntie aunt nan nana gran grandad grandma granny cousin the'.split())
NAME=re.compile(r"[A-Za-zÀ-ÖØ-öø-ž]+(?:['’.-][A-Za-zÀ-ÖØ-öø-ž]+)*")

def first_names(ids):
    """What the group would call each person, from their name in the export. {number: name}

    Two people who share a first name get an initial. A bare phone number has no name in it, so stays as Mate 3.
    """
    tidy=lambda w:w.capitalize() if w.islower() or (w.isupper() and len(w)>3) else w
    first={};rest={}
    for full,i in ids.items():
        words=[tidy(w) for w in NAME.findall(unicodedata.normalize('NFC',full))]
        take=2 if len(words)>1 and words[0].lower() in LEAD else 1
        first[i]=' '.join(words[:take])[:18].strip(); rest[i]=words[take:]
    shared=collections.Counter(n.casefold() for n in first.values() if n)
    names={};used=set()
    for i,n in first.items():
        if not n: n=f'Mate {i}'
        elif shared[n.casefold()]>1 and rest[i]: n=f'{n[:16]} {rest[i][-1][0].upper()}'
        base,k=n,2
        while n.casefold() in used: n=f'{base[:15]} {k}'; k+=1
        used.add(n.casefold()); names[str(i)]=n
    return names

def safe(s,limit):
    if isinstance(s,str) and len(s)>limit: raise ValueError(f'Shorten this to {limit} characters: {s}')
    if not isinstance(s,str) or not s.strip() or PRIVATE.search(s):
        raise ValueError('Check nickname or text length and remove contact info or links.')
    return ' '.join(unicodedata.normalize('NFC',s).split())

def customise(data,edit,shortlist):
    if not isinstance(edit,dict) or set(edit)-{'names','lines','pick','quote','stats'}: raise ValueError('Unknown edit key')
    awards={a['key']:a.copy() for a in data['awards']}
    names=edit.get('names',{}); lines=edit.get('lines',{})
    if not isinstance(names,dict) or not isinstance(lines,dict) or set(lines)-awards.keys(): raise ValueError('Invalid names or lines')
    for a in awards.values():
        a['name']=safe(names.get(str(a['id']),'Mate '+str(a['id'])),18)
        a['line']=safe(lines.get(a['key'],AWARDS[a['key']][3]),66)
    pick=edit.get('pick',list(awards))
    if not isinstance(pick,list) or not pick or any(k not in awards for k in pick) or len(set(pick))!=len(pick):
        raise ValueError('Choose distinct winning award keys')
    result={**data,'awards':[awards[k] for k in pick[:5]]}
    if 'quote' in edit:
        q=edit['quote']
        if type(q)!=int or not 1<=q<=len(shortlist): raise ValueError('Unknown quote number')
        n,pid,quote=shortlist[q-1]
        result['quote']={'text':safe(quote,118),'name':safe(names.get(str(pid),'Mate '+str(pid)),18),'n':n}
    return result
