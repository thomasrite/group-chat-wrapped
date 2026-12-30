"""Group Chat Wrapped. Paper shapes, character animation and typesetting in pixels."""
from PIL import Image, ImageDraw, ImageFont
import math, random, shutil, subprocess, time
from functools import lru_cache
from pathlib import Path
from score import AWARDS

ROOT=Path(__file__).resolve().parent
ART=ROOT/'assets'
W,H,FPS=720,1280,24
INK='#1B1621';MILK='#FFF5DF';ORANGE='#FF522C';LILAC='#BFAAFF'
PINK='#FFA5C4';LIME='#D8FC47';BLUE='#4538D9'; YELLOW='#FFCE37'
C=360
pi=math.pi
sin=math.sin
cos=math.cos
def clamp(x): return max(0,min(1,x))
def out(x):return 1-(1-clamp(x))**4
def pop(x):
    u=clamp(x)-1
    return 1+2.44*u**3+1.44*u*u
def smooth(x):return .5-.5*cos(clamp(x)*pi)
def pair(x,y):return round(x),round(y)
def put(im,obj,x,y,scale=1):
    if scale<=.01:return
    if abs(scale-1)>.004:
        obj=obj.resize((max(1,round(obj.width*scale)),max(1,round(obj.height*scale))),Image.Resampling.BILINEAR)
    im.paste(obj,pair(x-obj.width/2,y-obj.height/2),obj)

@lru_cache(32)
def font(idx,size):
    return ImageFont.truetype(str(ART/['DMSans_700Bold.ttf','Fraunces_700Bold_Italic.ttf','DMMono_400Regular.ttf'][idx]),size,layout_engine=ImageFont.Layout.BASIC)

@lru_cache(64)
def measure(s,n,j):
    f=font(j,n)
    return n*.07*s.count(" ")+sum(f.getlength(c) for c in s)-[.049,.04,-.018][j]*n*(len(s)-1)

@lru_cache(96)
def letter(s,n,col,j=0,maxw=636,deg=0):
    n=int(n)
    w=measure(s,n,j)
    if w>maxw-10:n=max(9,int(n*(maxw-12)/w))
    f=font(j,n)
    a=Image.new('RGBA',(round(measure(s,n,j)+n*2),n*3))
    d=ImageDraw.Draw(a); x=n
    for c in s:
        d.text((x,n//2),c,font=f,fill=col)
        x+=(n*.07 if c==" " else 0)+f.getlength(c)-[.049,.04,-.018][j]*n
    a=a.crop(a.getbbox())
    if a.width>maxw:a=a.resize((maxw,round(a.height*maxw/a.width)),Image.Resampling.LANCZOS)
    return a.rotate(deg,expand=True,resample=Image.Resampling.BICUBIC) if deg else a

def txt(im,s,y,n,col=INK,j=0,x=C,width=636,deg=0,scale=1):
    put(im,letter(str(s),n,col,j,width,deg),x,y,scale)

def wrap(s,n,w,j=0):
    lines=[]
    for word in s.split():
        if lines and measure(lines[-1]+' '+word,n,j)<=w: lines[-1]+=' '+word
        else: lines.append(word)
    return lines

def para(im,s,y,n,col,w=590,j=0,limit=2,x=C):
    while len(lines:=wrap(s,n,w,j))>limit and n>19:n-=2
    step=n*1.06
    for i,l in enumerate(lines):txt(im,l,y+step*(i-(len(lines)-1)/2),n,col,j,x,width=w)

@lru_cache(12)
def stock(col):
    # Static fine print texture, generated once per stock.
    base=Image.new('RGB',(W,H),col)
    rng=random.Random(174)
    noise=Image.frombytes('L',(W,H),rng.randbytes(W*H))
    return Image.blend(base,noise.convert('RGB'),.024)

@lru_cache(32)
def cut(kind,r,colour):
    # Original silhouette shapes drawn at twice delivery size.
    R=r*2
    a=Image.new('RGBA',(R*2,R*2))
    d=ImageDraw.Draw(a)
    if kind=='bubble':
        d.rounded_rectangle((0,R*.27,2*R,R*1.64),R*.48,colour)
        d.polygon([(R*.41,R*1.3),(R*.29,2*R),(R*1.07,R*1.53)],colour)
    elif kind=='moon':
        d.ellipse((0,0,R*2,R*2),colour)
        d.ellipse((.55*R,-.33*R,2.35*R,1.52*R),fill=(0,0,0,0))
    elif kind=='pill':
        d.rounded_rectangle((0,.32*R,2*R,1.68*R),.68*R,colour)
    else:
        vertices=[]
        for i in range(720):
            t=i*pi/360
            if kind=='burst':z=1-.32*abs((i%48)/24-1)
            elif kind=='flower':z=.89+.11*cos(9*t)
            elif kind=='splat':z=.81+.14*sin(6*t)+.05*cos(3*t)
            elif kind=='star':z=1/(abs(cos(t))**.65+abs(sin(t))**.65)**(1/.65)
            elif kind=='seal':z=.95+.05*cos(24*t)
            else:z=1
            vertices.append((R+R*z*cos(t),R+R*z*sin(t)))
        d.polygon(vertices,colour)
    return a.resize((2*r,2*r),Image.Resampling.LANCZOS)

def shape(im,k,x,y,r,col,s=1):put(im,cut(k,r,col),x,y,s)

def eyes(d,x,y,r,t,look=0,tilt=0,sleep=False,gaze=None):
    # gaze is (across, down, openness) when a scene directs the eyes itself.
    blink=max(.065,min(1,abs((t+.8)%2.7-1.35)*13))
    dx=sin(look+.85*sin(3*t))*.32
    dy=.28*sin(2*t-.2)
    if gaze:
        dx,dy,blink=gaze[0]*.36,gaze[1]*.32,max(.065,gaze[2])
    for side in [-1,1]:
        a=x+side*r*1.10;b=y+side*r*tilt
        def oval(px,py,w,h,c):
            d.ellipse((round(px-w),round(py-h),round(px+w),round(py+h)),c)
        oval(a,b,r*.99,r*1.33*blink,MILK)
        if blink>.33:
            oval(a+r*dx,b+r*dy*blink,r*.54,r*.74*blink,INK)
        if sleep:d.rectangle((a-r,b-1.38*r,a+r,b-r*.09),INK)

def dude(im,k,x,y,r,col,t,look=0,scale=1,tilt=.08,gaze=None):
    x+=sin(t*3)*r*.014
    y+=sin(2*pi*t)*r*.024
    if scale<.04:return
    shape(im,k,x,y,r,col,scale)
    eyes(ImageDraw.Draw(im),x,y-r*.06*scale,r*.252*scale,t,look,tilt,gaze=gaze)
def glint(im,x,y,t,c,r=34):
    shape(im,'star',x,y,r,c,.69+.29*sin(t*6.28+.1*x))
def label(im,s,x,y,n,bg,ink,deg=0):
    put(im,badge(s,n,bg,ink,deg),x,y)
@lru_cache(48)
def badge(s,n,bg,ink,deg):
    l=letter(s,n,ink,2,570)
    h=n+33;w=l.width+56
    a=Image.new('RGBA',(w*2,h*2))
    ImageDraw.Draw(a).rounded_rectangle((0,0,2*w-1,2*h-1),h,bg)
    a=a.resize((w,h),Image.Resampling.LANCZOS)
    put(a,l,w/2,h/2)
    return a.rotate(deg,resample=Image.Resampling.BICUBIC,expand=True) if deg else a

def mast(im,data,col):
    d=ImageDraw.Draw(im)
    for i in range(3):
        x=49+i*15
        d.ellipse((x,67,x+10,77),col)
    txt(im,'GROUP CHAT',72,21,col,2,171)
    txt(im,'SAMPLE  /  2026' if data['sample'] else '2026',72,21,col,2,570 if data['sample'] else 641)

def cover(im,t,data):
    # A crowd peering in from beyond the edges.
    dude(im,'flower',102,88,253,ORANGE,t,-.9)
    dude(im,'bubble',518,90+155*(out(t/.5)-1),211,LIME,t+.25,.4,tilt=-.23)
    glint(im,352,200,t,MILK,38)
    txt(im,'Group',425-55*(1-out((t+.08)/.38)),188,MILK)
    txt(im,'Chat',594,174,MILK,scale=.93+.07*pop(t/.45))
    txt(im,'Wrapped',754+65*(1-out((t-.06)/.48)),156,LILAC,1,deg=4)
    label(im,'2026   /   SAMPLE' if data['sample'] else 'THE 2026 EDITION',370,910,22,MILK,INK,-4)
    dude(im,'burst',585,1194,253,PINK,t+.35,-.7,tilt=-.36)
    dude(im,'pill',127,1177,196,BLUE,t+.1,.9)
    glint(im,662,508,t,YELLOW,38);glint(im,103,603,t,LIME,35)

def count(im,t,data):
    mast(im,data,INK)
    txt(im,'Between the',236,78)
    txt(im,f"{data['people']:,} of you…",330,89,INK,1)
    n=data['total']
    value=round(n*out((t-.1)/1.68))
    txt(im,f'{value:,}',581,205,INK,scale=1+.037*sin(clamp((t-1.45)/.32)*pi))
    txt(im,'messages' if n!=1 else 'message',747,67,INK,1)
    for i,(k,col) in enumerate([('flower',PINK),('bubble',INK),('burst',LILAC),('pill',BLUE)]):
        dude(im,k,46+206*i,1150-50*(i%2),155,col,t+.21*i,i-1,scale=pop((t-.24-i*.16)/.55))
    glint(im,329,970,t,INK);glint(im,593,888,t,INK,51)

# Background, text, protagonist, accent, silhouette
STYLES=[(LILAC,INK,INK,ORANGE,'burst'),(ORANGE,INK,BLUE,MILK,'pill'),(MILK,INK,ORANGE,BLUE,'bubble'),(BLUE,MILK,INK,LIME,'flower'),(PINK,INK,INK,ORANGE,'splat'),(LIME,INK,BLUE,ORANGE,'seal')]

FREEZE=.55
def reveal(key):
    """Seconds into an award before the winner lands. Being aired should take longest."""
    return 3 if key=='aired' else 2
def length(key):return reveal(key)+4
def hush(key):
    """How long the music stays silent before the name."""
    return 1.75 if key=='aired' else 1.1

def glance(t,r):
    """Look one way, look the other, stare down the lens, blink, then react."""
    a,b=.8,r-FREEZE
    if t<a or t>r+.5:return None
    side=lambda x:smooth(x/.16)
    m=a+(b-a)*.5
    x=-side(t-a)+2*side(t-m)-side(t-b)
    shut=1-abs(t-(r-.27))/.085
    wide=1+.13*smooth((t-b)/.2)*(t<r)
    return x,.12*(1-side(t-b)),wide*(1-clamp(shut))

def typing(im,t,r,bg,ink):
    """Three dots where the name is about to be."""
    s=pop((t-.72)/.3)*(1-smooth((t-r+.12)/.12))
    if s<=.04:return
    a=Image.new('RGBA',(368,184))
    d=ImageDraw.Draw(a)
    d.rounded_rectangle((0,0,367,183),92,bg)
    for j in range(3):
        beat=max(0,sin(2*pi*(t-.72)*1.25-j*.85)) if t<r-FREEZE else 0
        x,y=100+j*84,92-24*beat
        d.ellipse((x-20,y-20,x+20,y+20),ink)
    put(im,a.resize((184,92),Image.Resampling.LANCZOS),C,862,s)

def actor(im,t,i,body,accent,kind,r):
    real=t
    # Everything holds its breath just before the name, then picks up where it stopped.
    t=t if t<r-FREEZE else max(r-FREEZE,t-FREEZE)
    gaze=glance(real,r)
    x=C+sin(t*pi)*13
    y=591
    s=pop((t-.15)/.54)
    s*=1-.07*smooth((real-r+FREEZE)/.45)*(real<r)+.09*sin(pi*clamp((real-r)/.34))
    if i==0:
        for j in range(3):
            px,py=[(113,681),(596,578),(153,479)][j]
            a=pop((t-.36-.15*j)/.34)
            shape(im,'bubble',px,py,69,accent,a)
            if a>.4: txt(im,'?'*(j+1),py-6,45,MILK,0,px,scale=a)
        dude(im,kind,x,y,190,body,t,1,scale=s,gaze=gaze,tilt=-.28)
    elif i==1:
        for j in range(3):
            px,py=[(156,529),(546,674),(522,472)][j]
            glint(im,px,py,t,accent,51)
        dude(im,kind,x,y,192,body,t,.9,scale=s,gaze=gaze)
        if t>.72:
            d=ImageDraw.Draw(im)
            yy=y+sin(2*pi*t)*192*.024
            d.line((x-21,yy+77,x+32,yy+77),MILK,8)
    elif i==2:
        for j in range(3):
            q=round(155+((t*59+j*69)%207))
            ImageDraw.Draw(im).ellipse((x-q,y-q*.5,x+q,y+q*.5),outline=accent,width=3)
        dude(im,kind,x,y-12,164,body,t,-.7,scale=s,gaze=gaze,tilt=.38)
    elif i==3:
        shape(im,'moon',220,568,153,accent,s)
        dude(im,kind,404,632,144,body,t,.15,scale=s,gaze=gaze,tilt=.25)
        for j,(x,y) in enumerate([(113,702),(278,407),(537,461),(600,581),(282,733)]):
            glint(im,x,y,t,MILK,28+j*3)
    elif i==4:
        dx=27*sin(t*2)
        for j in range(6):
            xx=170+(j%3)*200-((t*540+72*j)%190)
            yy=477+j*43
            ImageDraw.Draw(im).line((xx,yy,xx+142,yy),accent,6)
        dude(im,kind,416+dx,y,191,body,t,1.47,scale=s,gaze=gaze,tilt=-.25)
        glint(im,601,477,t,MILK,44)
    else:
        dude(im,kind,x,y,170,body,t,0,scale=s,gaze=gaze)
        glint(im,132,472,t,accent,64);glint(im,578,681,t,accent,60)

def award(im,t,index,a,data):
    bg,col,body,accent,k=STYLES[index]
    mast(im,data,col)
    title,one,many,_=AWARDS[a['key']]
    h1,h2=title.split('|')
    txt(im,h1,207,102,col,0,x=C-90*(1-out(t/.37)))
    txt(im,h2,326,117,col,1,x=C+80*(1-out((t-.04)/.41)),deg=2)
    r=reveal(a['key'])
    actor(im,t,index,body,accent,k,r)
    typing(im,t,r,col,bg)
    # Draw the winner and measured result before the punchline.
    if t>=r:
        txt(im,a['name'],862,122,col,scale=pop((t-r+.05)/.34))
    if t>r+.26:
        label(im,f"{a['n']:,} {one if a['n']==1 else many}".upper(),C,984+54*(1-out((t-r-.26)/.28)),24,col,bg)
    if t>r+.69:
        para(im,a['line'],1113+47*(1-out((t-r-.69)/.27)),43,col,595,0,3)

QUOTE=2
def finale(im,t,q,data):
    mast(im,data,MILK)
    txt(im,'Message',220,111,MILK)
    txt(im,'of the year',343,112,LIME,1,deg=3)
    a=pop((t-.29)/.42)
    if a>.04:
        tile=bubble(q['text'])
        put(im,tile,360,637,a)
    if t>=QUOTE:
        txt(im,q['name'],902,78,MILK,scale=pop((t-QUOTE+.05)/.34))
    if t>QUOTE+.49:
        txt(im,f"{q['n']} LAUGHED",997,24,LIME,2)
    for i,col in enumerate([ORANGE,PINK,LILAC]):
        dude(im,['burst','bubble','flower'][i],92+i*269,1224+(i%2)*-12,144,col,t+i*.23,i-1,scale=pop((t-QUOTE-.1*i)/.52))
@lru_cache(2)
def bubble(s):
    p=Image.new('RGBA',(1280,815))
    d=ImageDraw.Draw(p)
    d.rounded_rectangle((0,0,1279,716),130,MILK)
    d.polygon([(200,635),(150,812),(386,685)],MILK)
    a=p.resize((640,408),Image.Resampling.LANCZOS)
    para(a,'“'+s+'”',181,57,INK,555,0,6,320)
    return a

def end(im,t,data):
    glint(im,139,237,t,INK,58);glint(im,573,811,t,INK,54)
    dude(im,'bubble',C,257,135,INK,t,.6)
    txt(im,'Same time',523,128,INK)
    txt(im,'next year?',674,132,INK,1,deg=3,scale=.89+.11*pop(t/.55))
    txt(im,'GROUP CHAT WRAPPED',974,28,INK,2)
    label(im,'@thomasdomais',C,1063,24,INK,LIME,-3)

def script(data):
    acts=[('cover',3,INK,None),('count',3,LIME,None)]
    for i,a in enumerate(data['awards']):
        acts.append(('award',length(a['key']),STYLES[i][0],(i,a)))
    if 'quote' in data:acts.append(('quote',5,INK,data['quote']))
    acts.append(('end',2.5,LIME,None))
    return acts

def frame(data,acts,idx,t):
    role,dur,col,param=acts[idx]
    im=stock(col).copy()
    if role=='cover':cover(im,t,data)
    if role=='count':count(im,t,data)
    if role=='award':award(im,t,*param,data)
    if role=='quote':finale(im,t,param,data)
    if role=='end':end(im,t,data)
    # Directional circular wipes meet the next paper colour exactly on the cut.
    if dur-t<=.34 and idx+1<len(acts):
        u=smooth((t-dur+.34)/.34)
        cx=112 if idx%2 else 608
        cy=942 if idx%3 else 340
        r=1185*u
        ImageDraw.Draw(im).ellipse((cx-r,cy-r,cx+r,cy+r),acts[idx+1][2])
    return im

def preview(data,out):
    acts=script(data)
    board=Image.new('RGB',(1104,((len(acts)+2)//3)*616+24),'#ECEAE5')
    for i,(_,duration,*_) in enumerate(acts):
        still=frame(data,acts,i,duration-.55 if acts[i][0] in ('award','quote') else min(duration-.55,2.22))
        board.paste(still.resize((333,592),Image.Resampling.LANCZOS),(29+i%3*357,24+i//3*616))
    board.save(out)

def cues(acts):
    """(silence starts, name lands) for every reveal, in film seconds."""
    at=0;found=[]
    for role,dur,_,param in acts:
        if role=='award':
            key=param[1]['key']
            found.append((at+reveal(key)-hush(key),at+reveal(key)))
        if role=='quote':found.append((at+QUOTE-.75,at+QUOTE))
        at+=dur
    return found

def soundtrack(acts):
    """Cut the 32 second tune to length on its own bars and drop it out before each name."""
    total=sum(a[1] for a in acts)
    drops=cues(acts)
    # The closing hits finish on the last whole bar. A bar is two seconds.
    shift=2*int(total//2)-32
    lands=[b for _,b in drops]
    if shift>=0:join=max((b for b in lands if b<=29 and b>=shift),default=24)
    else:join=lands[0]
    gate='*'.join(f'max(clip(1-(t-{a:g})/0.15,0,1),gte(t,{b-.012:g}))' for a,b in drops)
    return (f'[1:a]asplit[a][b];[a]atrim=0:{join:g},asetpts=PTS-STARTPTS[head];'
            f'[b]atrim=start={join-shift:g},asetpts=PTS-STARTPTS[tail];[head][tail]concat=n=2:v=0:a=1,'
            f"asetnsamples=n=64,volume='{gate}':eval=frame,afade=t=out:st={total-.66:g}:d=0.6,apad[sound]")

def render(data,target,muted=False):
    ff=shutil.which('ffmpeg')
    if not ff:
        try:
            from imageio_ffmpeg import get_ffmpeg_exe
            ff=get_ffmpeg_exe()
        except ImportError:
            raise SystemExit('Install FFmpeg with libx264 or imageio-ffmpeg to write an MP4.')
    acts=script(data); duration=sum(a[1] for a in acts)
    argv=[ff,'-v','error','-nostdin','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','720x1280',
          '-framerate',str(FPS),'-i','pipe:0']
    if not muted:
        argv+=['-i',str(ART/'groove.m4a'),'-filter_complex',soundtrack(acts),'-map','0:v','-map','[sound]','-c:a','aac','-b:a','128k']
    argv+=['-t',str(duration),'-filter_threads','2','-c:v','libx264','-threads','4','-pix_fmt','yuv420p','-crf','18',
           '-preset','veryfast','-movflags','+faststart','-metadata','title=Group Chat Wrapped 2026','-f','mp4',str(target)]
    start=time.monotonic()
    with subprocess.Popen(argv,stdin=subprocess.PIPE) as proc:
        try:
            for i,(_,dur,*_) in enumerate(acts):
                for f in range(round(FPS*dur)):
                    proc.stdin.write(frame(data,acts,i,f/FPS).tobytes())
        finally: proc.stdin.close()
        if proc.wait(): raise RuntimeError('Video encoding failed.')
    print(f'{duration:g} seconds of video encoded in {time.monotonic()-start:.2f}s.')
