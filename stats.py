"""Counts for the stats page. Everything here is counted from the export; nothing is estimated."""
import collections, datetime, re, statistics
from score import messages, safe, PRIVATE

# On-page label: every spelling that counts towards it. Slurs are deliberately not listed or counted.
SWEARS={k:re.compile(r'\b(?:'+v+r')\b',re.I) for k,v in {
 'fuck':r'(?:mother|cluster)?f+u+c+k+\w*', 'shit':r'(?:bull|horse|dip)?s+h+i+t+(?!ake)\w*', 'cunt':r'c+u+n+t+(?:s|y|ish|ing)?',
 'wank':r'wank\w*', 'twat':r'twat(?:s|ted|ting)?', 'prick':r'pricks?', 'dick':r'dick(?:s|head\w*)?', 'bollocks':r'bollocks|bollox',
 'bastard':r'bastards?', 'arse':r'arse(?:s|d|hole\w*)?', 'piss':r'piss(?:ed|ing|es|y|take\w*|head\w*)?', 'bloody':'bloody',
 'bugger':r'bugger\w*', 'knob':r'knob(?:s|head\w*)?', 'tosser':'tossers?', 'bellend':'bell-?ends?', 'bitch':r'bitch\w*',
 'crap':'crap(?:s|py)?', 'damn':'(?:god)?damn(?:ed|it)?', 'ass':r'ass(?:es|hole\w*)?', 'wtf':'wtf', 'ffs':'ffs'}.items()}
MEDIA=re.compile(r'^(?:<media omitted>|(?:image|video|audio|sticker|gif|document|contact card|video note)\s+omitted|<attached:.*>)|\(file attached\)',re.I)
GONE=re.compile(r'^(?:this message was deleted|you deleted this message)\.?$',re.I)
LINK=re.compile(r'https?://|\bwww\.',re.I)
SORRY=re.compile(r'\b(?:sorry|soz|apologies|my bad)\b',re.I)
WORD=re.compile(r"[a-zà-öø-ÿ]+(?:['’][a-z]+)?",re.I)
DULL=set('''about actually after again already also always anyone around aint because been before being better both come comes coming could
couldnt didnt does doesnt doing done dont down each even ever every everyone from genuinely getting give goes going gonna good gotta hahaha haha have
havent having heres here honestly into isnt itll just keep know last later least less like literally little look looks made make many maybe mean might
more most much must need never next nice nothing okay only other over people pretty probably quite really right said same saying says should
shouldnt since some someone something soon still stuff such sure take tell than thank thanks that thats their them then there theres these they theyll theyre
thing things think this those though thought time today tomorrow tonight took trying until very wait wanna want wanted wasnt week well went were weve what
whats when where which while whole will with without wont work would wouldnt yeah year yesterday youd youll your youre youve lmao edited message omitted image
video'''.split())
DAYS=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']

# Fact key: stock title, unit under the figure (singular, plural), stock note.
FACTS={
 'duo':('Get a|room','back-and-forth','back-and-forths','The rest of you are extras.'),
 'peak_hour':('Peak|nonsense','message in that hour','messages in that hour','Employers, look away.'),
 'essay':('Longest|message','word','words','Nobody read past line two.'),
 'quick':('Phone|glued to hand','typical reply','typical reply','Do you ever put it down?'),
 'slow':('Replies by|carrier pigeon','typical reply','typical reply','Lovely of you to join us.'),
 'streak':('Longest|monologue','message in a row','messages in a row','Nobody interrupted. Nobody dared.'),
 'peak_day':('The day it|kicked off','message in one day','messages in one day','You know what you did.'),
 'peak_weekday':('Busiest|day','message','messages','Same time next week, then.'),
 'quiet':('Longest|silence','without a word','without a word','Bliss.'),
 'daily':('Longest|streak','day without a day off','days without a day off','Duolingo could never.'),
 'morning':('First one|up','day started','days started','Nobody asked for this at breakfast.'),
 'last':('Must have the|last word','day finished','days finished','And another thing.'),
 'night':('Should be|asleep','message from 2 to 5am','messages from 2 to 5am','Drink some water.'),
 'questions':('So many|questions','question','questions','Google is free.'),
 'sorry':('Sorry about|that','apology','apologies','Probably not enough.'),
 'deleted':('What did it|say','deleted message','deleted messages','We all saw it.'),
 'links':('Nobody clicked|that','link','links','Seen it. In March.'),
 'media':('Camera roll|menace','photo, video or sticker','photos, videos and stickers','Storage almost full.'),
}
SECTIONS={
 'board':('Who never|shuts up','Someone check on {least}.'),
 'swears':('The swear|jar','Your nans would be devastated.'),
 'laughs':('Actual|laughs','Some of these were even genuine.'),
}

def span(seconds):
    """A figure people would actually say."""
    for size,one,many in [(86400,'day','days'),(3600,'hour','hours'),(60,'min','mins')]:
        if seconds>=size:
            n=int(seconds//size)
            return f'{n} {one if n==1 else many}'
    return f'{int(seconds)} sec'
def clock(h):return f"{h%12 or 12}{'am' if h<12 else 'pm'}"
def date(d):return f'{d.day} {d:%b}'

def census(text,order,words=()):
    """Count the whole of every 2026 message, including the lines after the first."""
    C=collections.Counter
    ids={}; sent=C(); swears={}; laughs={}; extra=[C() for _ in words]
    looks=[re.compile(r'(?<!\w)(?:'+'|'.join(re.escape(w) for w in sorted(ws,key=len,reverse=True))+r')(?!\w)',re.I) for ws in words]
    tally={k:C() for k in ('night','questions','sorry','deleted','links','media')}
    hours=C(); days=C(); weekdays=C(); pairs=C(); replies=collections.defaultdict(list); vocab=C()
    essay=(0,None); streak=(0,None); run=0; quiet=0; opened={}; closed={}; prev=None; first=last=None
    for t,who,msg in messages(text,order,full=True):
        i=ids.setdefault(who,len(ids)+1)
        first=min(first,t) if first else t; last=max(last,t) if last else t
        sent[i]+=1; hours[t.hour]+=1; days[t.date()]+=1; weekdays[t.weekday()]+=1
        swears.setdefault(i,C()); laughs.setdefault(i,C())
        gap=(t-prev[0]).total_seconds() if prev else -1
        run=run+1 if prev and prev[1]==i else 1
        if run>streak[0]: streak=(run,i)
        if gap>quiet: quiet=gap
        if prev and prev[1]!=i and 0<=gap<=21600:
            replies[i].append(gap)
            if gap<=600: pairs[tuple(sorted((i,prev[1])))]+=1
        prev=(t,i)
        day=(t-datetime.timedelta(hours=5)).date()
        if day not in opened or t<opened[day][0]: opened[day]=(t,i)
        if day not in closed or t>=closed[day][0]: closed[day]=(t,i)
        if 2<=t.hour<5: tally['night'][i]+=1
        msg=msg.replace('<This message was edited>','').strip()
        if MEDIA.search(msg): tally['media'][i]+=1; continue
        if GONE.match(msg): tally['deleted'][i]+=1; continue
        if LINK.search(msg): tally['links'][i]+=1
        if '?' in msg or '？' in msg: tally['questions'][i]+=1
        tally['sorry'][i]+=len(SORRY.findall(msg))
        n=len(msg.split())
        if n>essay[0]: essay=(n,i)
        for k,rx in SWEARS.items():
            hits=len(rx.findall(msg))
            if hits: swears[i][k]+=hits
        for face in '😂🤣': laughs[i][face]+=msg.count(face)
        for c,rx in zip(extra,looks): c[i]+=len(rx.findall(msg))
        if not PRIVATE.search(msg): vocab.update(w for w in (re.sub("['’]",'',x.lower()) for x in WORD.findall(msg)) if len(w)>3)
    if not ids: raise ValueError('No supported 2026 messages. Check date format and export.')

    top=lambda c:min(c,key=lambda k:(-c[k],k))
    low=lambda c:max(ids.values(),key=lambda k:(-c[k],k))
    facts={}
    def add(k,n,value=None,who=(),unit=None):
        if n>0: facts[k]={'fact':k,'n':n,'value':value or f'{n:,}','who':list(who),'unit':unit or FACTS[k][1 if n==1 else 2]}
    if pairs: p=top(pairs); add('duo',pairs[p],who=p)
    h=top(hours); add('peak_hour',hours[h],clock(h),unit=f'{hours[h]:,} '+FACTS['peak_hour'][1 if hours[h]==1 else 2])
    d=top(days); add('peak_day',days[d],unit=f'{FACTS["peak_day"][1 if days[d]==1 else 2]}, {date(d)}')
    w=top(weekdays); add('peak_weekday',weekdays[w],DAYS[w],unit=f'{weekdays[w]:,} '+FACTS['peak_weekday'][1 if weekdays[w]==1 else 2])
    if essay[0]>=40: add('essay',essay[0],who=[essay[1]])
    if streak[0]>=3: add('streak',streak[0],who=[streak[1]])
    if quiet>=43200: add('quiet',int(quiet),span(quiet))
    best=length=0; before=None
    for d in sorted(days):
        length=length+1 if before and (d-before).days==1 else 1
        best=max(best,length); before=d
    if best>=3: add('daily',best)
    for k,source in (('morning',opened),('last',closed)):
        c=C(i for _,i in source.values())
        if len(source)>=5: add(k,c[top(c)],who=[top(c)])
    pace={i:statistics.median(v) for i,v in replies.items() if len(v)>=20}
    if len(pace)>=2:
        a,b=min(pace,key=lambda i:(pace[i],i)),max(pace,key=lambda i:(pace[i],-i))
        # Android exports have no seconds, so a typical reply can round down to nought.
        if pace[a]>=1: add('quick',int(pace[a]),span(pace[a]),[a])
        else: add('quick',1,'<1 min',[a])
        if pace[b]>=max(60,3*pace[a]): add('slow',int(pace[b]),span(pace[b]),[b])
    for k,c in tally.items():
        if sum(c.values()): add(k,c[top(c)],who=[top(c)])

    foul=C({i:sum(c.values()) for i,c in swears.items()}); said=sum(swears.values(),C())
    giggle=C({i:sum(c.values()) for i,c in laughs.items()})
    most=lambda c:{'id':top(c),'n':c[top(c)]}
    least=lambda c:{'id':low(c),'n':c[low(c)]}
    result={'range':[first.date().isoformat(),last.date().isoformat()],'total':sum(sent.values()),
      'board':[{'id':i,'n':n} for i,n in sorted(sent.items(),key=lambda x:(-x[1],x[0]))],
      'swears':{'total':sum(foul.values()),'words':[[k,n] for k,n in sorted(said.items(),key=lambda x:(-x[1],x[0]))],'most':most(foul),'least':least(foul)},
      'laughs':{'total':sum(giggle.values()),'joy':sum(c['😂'] for c in laughs.values()),'rofl':sum(c['🤣'] for c in laughs.values()),'most':most(giggle),'least':least(giggle)},
      'facts':facts}
    if words: result['words']=[{'n':sum(c.values()),'id':top(c) if sum(c.values()) else None,'by':c[top(c)] if sum(c.values()) else 0} for c in extra]
    names={w.lower() for name in ids for w in WORD.findall(name)}
    swearing=lambda w:any(rx.fullmatch(w) for rx in SWEARS.values())
    result['vocabulary']=[[w,n] for w,n in vocab.most_common(600) if n>2 and w not in DULL and w not in names and not swearing(w) and not re.fullmatch('(?:ha|ah)+h?a?|l+o+l+',w)][:60]
    return result

def title(s):
    if not isinstance(s,str) or s.count('|')>1: raise ValueError('A title is one line, or two split by a single |')
    return '|'.join(safe(x,20) for x in s.split('|'))

def wanted(edit):
    """The word lists an edit asks to have counted, checked before they are searched for."""
    picks=edit.get('stats',{}).get('picks',[]) if isinstance(edit,dict) and isinstance(edit.get('stats',{}),dict) else []
    found=[]
    for p in picks if isinstance(picks,list) else []:
        if isinstance(p,dict) and 'words' in p:
            ws=p['words']
            if not isinstance(ws,list) or not 1<=len(ws)<=12: raise ValueError('List 1 to 12 spellings to count')
            found.append([safe(w,24) for w in ws])
    return found

def compose(raw,edit):
    """Turn counts plus the model's choices into a page. Choices change words and order, never figures."""
    names=edit.get('names',{}); custom=edit.get('stats',{})
    if not isinstance(custom,dict) or set(custom)-{'title','order','titles','notes','picks'}: raise ValueError('Unknown stats key')
    name=lambda i:safe(names.get(str(i),'Mate '+str(i)),18)
    person=lambda p:{'name':name(p['id']),'n':p['n']}
    order=custom.get('order',list(SECTIONS)); titles=custom.get('titles',{}); notes=custom.get('notes',{})
    if not isinstance(order,list) or not order or set(order)-SECTIONS.keys() or len(set(order))!=len(order): raise ValueError('Order uses board, swears and laughs, once each')
    if any(not isinstance(x,dict) or set(x)-SECTIONS.keys() for x in (titles,notes)): raise ValueError('Titles and notes use board, swears and laughs')
    board=[person(p) for p in raw['board']]
    page={'title':title(custom.get('title','The|receipts')),'range':raw['range'],'total':raw['total'],'order':order,'board':board,
          'titles':{k:title(titles.get(k,SECTIONS[k][0])) for k in order},'notes':{}}
    for k in ('swears','laughs'):
        page[k]={**raw[k],'most':person(raw[k]['most']),'least':person(raw[k]['least'])}
    page['swears']['words']=raw['swears']['words'][:4]
    stock={k:SECTIONS[k][1].format(least=board[-1]['name']) for k in SECTIONS}
    if not raw['swears']['total']: stock['swears']='Not one. Who are you people?'
    if not raw['laughs']['total']: stock['laughs']='Not a single one. Bleak.'
    for k in order: page['notes'][k]=safe(notes.get(k,stock[k]),64)
    picks=custom.get('picks')
    if picks is None: picks=[{'fact':k} for k in FACTS if k in raw['facts']][:4]
    if not isinstance(picks,list) or len(picks)>4: raise ValueError('Pick up to four highlights')
    counted=iter(raw.get('words',[])); page['picks']=[]; seen=set()
    for p in picks:
        if not isinstance(p,dict) or set(p)-{'fact','words','title','note'} or ('fact' in p)==('words' in p): raise ValueError('A highlight has either a fact or words, plus an optional title and note')
        if 'fact' in p:
            k=p['fact']
            if k not in raw['facts'] or k in seen: raise ValueError(f'Choose each highlight once, from the facts found: {", ".join(raw["facts"])}')
            seen.add(k); f=raw['facts'][k]
            page['picks'].append({'title':title(p.get('title',FACTS[k][0])),'value':f['value'],'unit':f['unit'],
                'who':' + '.join(name(i) for i in f['who']),'note':safe(p.get('note',FACTS[k][3]),48)})
        else:
            c=next(counted)
            if not c['n']: raise ValueError(f'Nobody said {p["words"][0]}. Choose something they did say.')
            if 'title' not in p: raise ValueError('A word highlight needs a title')
            page['picks'].append({'title':title(p['title']),'value':f"{c['n']:,}",'unit':'mention' if c['n']==1 else 'mentions',
                'who':f"{name(c['id'])} said {c['by']:,}",'note':safe(p.get('note','And counting.'),48)})
    return page

def strings(page):
    """Every piece of text on the page that did not come from this project."""
    yield page['title']; yield from page['titles'].values(); yield from page['notes'].values()
    yield from (p['name'] for p in page['board'])
    for p in page['picks']: yield p['title']+p['note']+p['who']
