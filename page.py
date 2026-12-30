"""The stats page. Same shapes, faces, type and colours as the film, as one still to share beside it."""
from PIL import Image, ImageDraw
import datetime
from film import (W,INK,MILK,ORANGE,LILAC,PINK,LIME,BLUE,YELLOW,font,badge,put,shape,dude,eyes)

S=2            # Drawn at twice the film's width.
M=40           # Side margin.
PICKS=[(LILAC,INK,ORANGE,'burst'),(PINK,INK,BLUE,'splat'),(YELLOW,INK,INK,'flower'),(LIME,INK,ORANGE,'seal')]
ROWS=[ORANGE,BLUE,PINK,LILAC,YELLOW,LIME]

class Sheet:
    def __init__(self,h):
        self.im=Image.new('RGB',(W*S,h*S),INK); self.d=ImageDraw.Draw(self.im)
    def band(self,x,y,w,h,col):self.d.rectangle((x*S,y*S,(x+w)*S-1,(y+h)*S-1),fill=col)
    def width(self,s,n,j):
        f=font(j,round(n*S)); return (sum(f.getlength(c) for c in s)-[.049,.04,-.018][j]*n*S*(len(s)-1)+n*S*.07*s.count(' '))/S
    def fit(self,s,n,j,w):
        while n>10 and self.width(s,n,j)>w:n-=.5
        return n
    def text(self,s,x,y,n,col=INK,j=0,w=640,align='l'):
        """One line on a shared baseline. Returns its width."""
        n=self.fit(s,n,j,w); f=font(j,round(n*S)); wide=self.width(s,n,j)
        px=(x-{'l':0,'c':wide/2,'r':wide}[align])*S
        for c in s:
            self.d.text((px,y*S),c,font=f,fill=col,anchor='ls')
            px+=f.getlength(c)-[.049,.04,-.018][j]*n*S+(n*S*.07 if c==' ' else 0)
        return wide
    def lines(self,s,x,y,n,col,w,most=2,j=0,gap=1.14):
        """Wrapped text from the first baseline down. Returns the last baseline."""
        def split(n):
            out=[]
            for word in s.split():
                if out and self.width(out[-1]+' '+word,n,j)<=w: out[-1]+=' '+word
                else: out.append(word)
            return out
        while len(got:=split(n))>most and n>13:n-=.5
        for i,l in enumerate(got):self.text(l,x,y+i*n*gap,n,col,j,w)
        return y+(len(got)-1)*n*gap
    def stamp(self,s,x,y,n,bg,ink,deg=0,align='c'):
        b=badge(s,n*S//1,bg,ink,deg); put(self.im,b,(x+{'c':0,'l':b.width/S/2,'r':-b.width/S/2}[align])*S,y*S)
    def dude(self,k,x,y,r,col,t=0,tilt=.08,gaze=(0,0,1)):
        dude(self.im,k,x*S,y*S,r*S,col,t,tilt=tilt,gaze=gaze)
    def glint(self,x,y,r,col):shape(self.im,'star',x*S,y*S,r*S,col)
    def heading(self,s,x,y,n,col,ink,w=640):
        """Upright then italic, side by side, as a single phrase."""
        a,_,b=s.partition('|')
        gap=n*.24
        while n>16 and self.width(a,n,0)+(gap+self.width(b,n*1.08,1) if b else 0)>w:n-=1;gap=n*.24
        x+=self.text(a,x,y,n,col,0,w)+gap
        if b:self.text(b,x,y,n*1.08,ink,1,w)

def dates(r):
    a,b=(datetime.date.fromisoformat(x) for x in r)
    return f'{a.day} {a:%b} – {b.day} {b:%b} 2026'.upper()

def header(p,data,y,h):
    p.band(0,y,W,h,LIME)
    p.dude('burst',640,y+22,150,ORANGE,.3,-.2,(-.8,.7,1))
    p.dude('bubble',500,y+278,112,INK,.1,.1,(.7,-.8,1))
    p.dude('flower',668,y+292,104,PINK,.6,-.2,(-.9,-.2,1))
    p.glint(424,y+158,25,INK)
    for i in range(3):p.d.ellipse(((M+i*13)*S,(y+39)*S,(M+9+i*13)*S,(y+48)*S),fill=INK)
    p.text('GROUP CHAT WRAPPED'+('  /  SAMPLE' if data['sample'] else ''),M+48,y+51,18,INK,2,360)
    a,_,b=data['stats']['title'].partition('|')
    p.text(a,M-3,y+132,80,INK,0,370)
    if b:p.text(b,M-3,y+212,92,INK,1,370)
    p.stamp(dates(data['stats']['range']),M,y+262,17,INK,LIME,0,'l')

def board(p,s,y,h):
    p.band(0,y,W,h,MILK)
    p.heading(s['titles']['board'],M,y+66,46,INK,ORANGE)
    n=s['total']
    p.text(f"{n:,} {'message' if n==1 else 'messages'} between {len(s['board']):,} of you",M,y+99,19,INK,2)
    people=s['board']; rows=[(i,x) for i,x in enumerate(people)]
    cut=len(rows)-6
    if cut>0:rows=rows[:4]+[None]+rows[-1:]
    top=people[0]['n']; yy=y+146; left=M+144; room=W-M-98-left
    for row in rows:
        if row is None:
            for i in range(3):p.d.ellipse(((left+20+i*17)*S,(yy-5)*S,(left+29+i*17)*S,(yy+4)*S),fill=INK)
            p.text(f'{len(people)-5} MORE IN THE MIDDLE',left+84,yy+6,17,INK,2,380)
            yy+=52;continue
        i,x=row; last=i==len(people)-1
        wide=max(44,room*x['n']/top); col=INK if last else ROWS[i%6]
        p.text(x['name'],M,yy+10,29,INK,0,132)
        p.d.rounded_rectangle((left*S,(yy-22)*S,(left+wide)*S,(yy+22)*S),22*S,fill=col)
        ex=left+wide-(22 if wide<70 else 30)
        eyes(p.d,ex*S,yy*S,8.4*S,0,gaze=(-.9 if not last else .9,.1,1))
        p.text(f"{x['n']:,}",left+wide+12,yy+8,22,INK,2,90)
        yy+=52
    p.text(s['notes']['board'],M,yy+16,24,INK,0,W-2*M)

def swears(p,s,y,h):
    p.band(0,y,W,h,ORANGE); q=s['swears']
    p.heading(s['titles']['swears'],M,y+66,46,INK,MILK)
    p.text(f"{q['total']:,}",M-4,y+176,112,INK,0,290)
    p.text('SWEAR' if q['total']==1 else 'SWEARS',M,y+213,19,INK,2,300)
    if q['words']:
        word,n=q['words'][0]
        # The winning word gets the biggest speech bubble.
        x0,y0,x1,y1=350,y+88,W-M,y+206
        p.d.rounded_rectangle((x0*S,y0*S,x1*S,y1*S),38*S,fill=INK)
        p.d.polygon([((x0+48)*S,(y1-10)*S),((x0+34)*S,(y1+26)*S),((x0+98)*S,(y1-6)*S)],fill=INK)
        p.text(word,(x0+x1)/2,y0+62,66,MILK,1,x1-x0-40,'c')
        p.text(f'{n:,} OF THEM',(x0+x1)/2,y0+98,19,ORANGE,2,x1-x0-40,'c')
        rest=', '.join(f'{k:,} {w}' for w,k in q['words'][1:4])
        if rest:p.text('Then '+rest,M,y+262,21,INK,2,W-2*M)
        p.duel(y+308,('FOULEST MOUTH',q['most']),('CLEANEST',q['least']),INK,MILK)
    p.text(s['notes']['swears'],M,y+(388 if q['words'] else 256),24,INK,0,W-2*M)

def duel(p,y,a,b,ink,hot):
    for x,(label,who) in ((M,a),(W/2+10,b)):
        p.text(label,x,y,17,ink,2,300)
        w=p.text(who['name'],x,y+37,37,hot,0,225)
        p.text(f"{who['n']:,}",x+w+12,y+36,22,ink,2,90)
Sheet.duel=duel

def giggler(p,x,y,r):
    """Eyes shut, mouth open, streaming."""
    shape(p.im,'flower',x*S,y*S,r*S,YELLOW); R=r*S; X,Y=x*S,y*S; d=p.d
    for side in (-1,1):
        cx=X+side*R*.36; cy=Y-R*.14
        d.arc((cx-R*.21,cy-R*.18,cx+R*.21,cy+R*.24),200,340,fill=INK,width=round(R*.085))
        tx=X+side*R*.7; ty=Y+R*.12
        d.polygon([(tx-side*R*.1,ty-R*.27),(tx-R*.13,ty+R*.03),(tx+R*.13,ty+R*.03)],fill=MILK)
        d.ellipse((tx-R*.135,ty-R*.09,tx+R*.135,ty+R*.18),fill=MILK)
    d.chord((X-R*.38,Y-R*.3,X+R*.38,Y+R*.54),0,180,fill=INK)
    d.chord((X-R*.2,Y+R*.29,X+R*.2,Y+R*.62),180,360,fill=ORANGE)

def laughs(p,s,y,h):
    p.band(0,y,W,h,BLUE); q=s['laughs']
    p.heading(s['titles']['laughs'],M,y+66,46,MILK,LIME)
    if q['total']:giggler(p,578,y+126,100)
    else:p.dude('flower',578,y+126,100,YELLOW,.4)
    p.glint(446,y+134,20,LIME); p.glint(686,y+34,15,PINK)
    p.text(f"{q['total']:,}",M-4,y+176,112,MILK,0,370)
    p.text('LAUGHING EMOJI' if q['total']==1 else 'LAUGHING EMOJIS',M,y+213,19,MILK,2,370)
    if q['total']:p.duel(y+264,('LAUGHS AT ANYTHING',q['most']),('TOUGHEST CROWD',q['least']),MILK,LIME)
    p.text(s['notes']['laughs'],M,y+(344 if q['total'] else 256),24,MILK,0,W-2*M)

def pick(p,x,y,w,h,x0,i):
    bg,ink,body,kind=PICKS[i]
    p.band(x,y,w,h,bg); left=x+(M if x==0 else 26); room=w-(M if x==0 else 26)-(26 if x==0 else M)
    if w==W:room=W-2*M
    p.heading(x0['title'],left,y+52,32,ink,ink,room)
    big=p.text(x0['value'],left-2,y+130,72,ink,0,room-76)
    p.dude(kind,x+w-(M if x+w==W else 26)-34,y+104,38,body,.2*i,.1,(-.8,-.1 if i%2 else .5,1))
    yy=y+166; p.text(x0['unit'].upper(),left,yy,17,ink,2,room)
    if x0['who']:yy+=35;p.text(x0['who'],left,yy,28,ink,1,room)
    p.lines(x0['note'],left,yy+31,21,ink,room,2)

def footer(p,y,h):
    p.band(0,y,W,h,INK)
    p.text('GROUP CHAT WRAPPED 2026',M,y+41,18,MILK,2)
    p.stamp('@thomasdomais',W-M,y+34,16,LIME,INK,0,'r')

def poster(data,target):
    s=data['stats']; n=min(6,len(s['board']))
    size={'board':(146+n*52+38),'swears':424 if s['swears']['words'] else 284,'laughs':380 if s['laughs']['total'] else 284}
    picks=s['picks']; tall=280; deep=-(-len(picks)//2)
    total=300+sum(size[k] for k in s['order'])+deep*tall+68
    p=Sheet(total); header(p,data,0,300); y=300
    for k in s['order']:
        {'board':board,'swears':swears,'laughs':laughs}[k](p,s,y,size[k]); y+=size[k]
    for i,x in enumerate(picks):
        alone=i==len(picks)-1 and i%2==0
        pick(p,i%2*W//2,y+i//2*tall,W if alone else W//2,tall,x,i)
    y+=deep*tall; footer(p,y,68)
    p.im.save(target,optimize=True)
    return p.im
