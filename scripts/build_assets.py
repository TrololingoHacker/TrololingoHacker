from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, random, os
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'assets'; OUT.mkdir(exist_ok=True)
W=1120; BG='#080e12'; WHITE='#eaf5ed'; MUTED='#9caeac'; GREEN='#b9ff55'; CYAN='#63d9cb'; LINE='#25383a'; DIM='#466261'
FONTS='/usr/share/fonts/opentype/inter/'
def font(size,kind='regular'):
    options={'bold':['InterDisplay-Bold.otf','Inter-Bold.otf'],'heavy':['InterDisplay-ExtraBold.otf','Inter-ExtraBold.otf'],'regular':['Inter-Regular.otf'],'medium':['Inter-Medium.otf'],'mono':[]}[kind]
    for p in [*(FONTS+x for x in options), '/usr/share/fonts/truetype/dejavu/'+('DejaVuSansMono.ttf' if kind=='mono' else 'DejaVuSans-Bold.ttf' if kind in ['bold','heavy'] else 'DejaVuSans.ttf')]:
        if os.path.exists(p): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
fonts={}
def txt(d,x,y,s,size=14,color=WHITE,kind='regular',anchor='lt'):
    k=(size,kind); fonts.setdefault(k,font(*k)); d.text((x,y),s,font=fonts[k],fill=color,anchor=anchor)
def line(d,points,fill=LINE,width=1): d.line(points,fill=fill,width=width)
def circle(d,x,y,r,fill=None,outline=None,width=1): d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=width)
def corners(d,x,y,w,h,c=LINE,l=11):
    for xx,yy,dx,dy in [(x,y,1,1),(x+w,y,-1,1),(x,y+h,1,-1),(x+w,y+h,-1,-1)]: line(d,[(xx+dx*l,yy),(xx,yy),(xx,yy+dy*l)],c)
def base(h):
    im=Image.new('RGB',(W,h),BG); d=ImageDraw.Draw(im)
    for y in range(0,h,24): line(d,[(0,y),(W,y)],'#101b20')
    for x in range(0,W,24): line(d,[(x,0),(x,h)],'#101b20')
    d.rectangle((11,11,W-12,h-12),outline='#263437'); corners(d,11,11,W-23,h-23,GREEN,14)
    return im,d
# Orthographic projection of a rotating wireframe sphere.
def project(lat,lon,t,cx,cy,r):
    a=math.radians(lat); b=math.radians(lon)+t
    x=math.cos(a)*math.cos(b); y=math.sin(a); z=math.cos(a)*math.sin(b)
    tilt=.30; yy=y*math.cos(tilt)-z*math.sin(tilt); zz=y*math.sin(tilt)+z*math.cos(tilt)
    return (cx+r*x,cy-r*yy,zz)
def banner(i,n):
    t=i/n*2*math.pi; im,d=base(440)
    # asymmetric solid typography field
    d.polygon([(12,12),(622,12),(694,84),(694,428),(12,428)],fill='#0b1317')
    line(d,[(12,12),(622,12),(694,84),(694,428)],'#304442')
    txt(d,37,31,'JMC / FIELD NOTES',15,GREEN,'mono'); txt(d,37,56,'CYBERSECURITY  /  DOMINICAN REPUBLIC',12,MUTED,'mono')
    line(d,[(37,84),(656,84)],LINE)
    txt(d,37,112,'JOHN MARCOS',68,WHITE,'heavy'); txt(d,37,186,'PÉREZ CÁCERES',58,WHITE,'heavy')
    d.rectangle((39,268,43,315),fill=GREEN)
    txt(d,55,268,'Cybersecurity & Network Security',25,GREEN,'medium')
    txt(d,55,302,'Blue Team  /  Ethical Hacking  /  SOC',16,MUTED,'mono')
    line(d,[(37,354),(656,354)],LINE)
    txt(d,37,373,'01  DEFEND',13,WHITE,'mono'); txt(d,219,373,'02  INVESTIGATE',13,WHITE,'mono'); txt(d,445,373,'03  BUILD',13,WHITE,'mono')
    # globe zone
    cx,cy,r=901,216,137
    for rad,c in [(173,'#233735'),(158,'#1b2c2c'),(145,'#293d37')]: circle(d,cx,cy,rad,outline=c)
    for a in range(0,360,6):
        aa=math.radians(a); a0=165 if a%30==0 else 170
        line(d,[(cx+a0*math.cos(aa),cy+a0*math.sin(aa)),(cx+174*math.cos(aa),cy+174*math.sin(aa))],DIM if a%30==0 else LINE)
    # globe sphere wireframe, front and rear separated
    for fixed in range(-60,61,20):
        pts=[project(fixed,b,t,cx,cy,r) for b in range(0,361,4)]
        for p,q in zip(pts,pts[1:]): line(d,[(p[0],p[1]),(q[0],q[1])],'#40685e' if p[2]>0 else '#1a3432')
    for fixed in range(0,360,20):
        pts=[project(a,fixed,t,cx,cy,r) for a in range(-90,91,4)]
        for p,q in zip(pts,pts[1:]): line(d,[(p[0],p[1]),(q[0],q[1])],'#40685e' if p[2]>0 else '#1a3432')
    circle(d,cx,cy,r,outline='#4e7a64')
    rng=random.Random(31); nodes=[(rng.randrange(-60,70,10),rng.randrange(0,360,10)) for _ in range(28)]
    vis=[]
    for j,(a,b) in enumerate(nodes):
        x,y,z=project(a,b,t,cx,cy,r)
        if z>0.06:
            vis.append((x,y)); circle(d,x,y,2 if j%5 else 3,GREEN if j%3==0 else CYAN)
            if j%5==0:
                rr=4+((i+j*2)%12)/12*9; circle(d,x,y,rr,outline='#537c45')
    for p,q in zip(vis[::2],vis[1::2]):
        if math.dist(p,q)<155: line(d,[p,q],'#57834d')
    # rotating sweep and orbital arc
    ang=t*180/math.pi; d.arc((cx-159,cy-159,cx+159,cy+159),ang-45,ang+12,fill=GREEN,width=3)
    sx=cx+159*math.cos(t); sy=cy+159*math.sin(t); circle(d,sx,sy,4,GREEN)
    line(d,[(cx,cy),(cx+r*math.cos(t),cy+r*math.sin(t))],'#6c994b')
    circle(d,cx,cy,5,outline=GREEN); line(d,[(cx-10,cy),(cx+10,cy)],GREEN); line(d,[(cx,cy-10),(cx,cy+10)],GREEN)
    txt(d,721,30,'FIG. 01 / NETWORK SPACE',12,MUTED,'mono'); txt(d,1078,30,'JMC',12,GREEN,'mono',anchor='rt')
    txt(d,720,400,'ILLUSTRATIVE TELEMETRY',12,MUTED,'mono'); txt(d,1081,400,'LAB / 001',12,GREEN,'mono',anchor='rt')
    return im

def console(i,n):
    im,d=base(380); t=i/n
    txt(d,35,30,'02 / SECURITY OPERATIONS',22,WHITE,'bold'); txt(d,1084,35,'SIMULATED LAB  //  NOT LIVE DATA',12,MUTED,'mono',anchor='rt')
    line(d,[(35,64),(1084,64)],LINE)
    # left: signal waveform on dark grid
    d.rectangle((35,82,448,333),fill='#0b1518',outline=LINE); txt(d,51,98,'SIGNAL / EVENT STREAM',13,GREEN,'mono')
    for x in range(52,434,28): line(d,[(x,132),(x,229)],'#203130')
    for y in range(132,230,24): line(d,[(52,y),(432,y)],'#203130')
    pts=[]
    for x in range(52,433,2):
        u=(x-52)/380; v=math.sin(u*52-t*math.tau*2)*7+math.sin(u*19+t*math.tau)*13
        v+=math.exp(-((u-.55-.12*math.sin(t*math.tau))/.033)**2)*48*math.sin(u*140-t*math.tau)
        pts.append((x,181-v))
    line(d,pts,CYAN,2); pos=52+380*t; line(d,[(pos,132),(pos,229)],GREEN); circle(d,pos,181,3,GREEN)
    events=[('SOURCE','Firewall / endpoints'),('PROCESS','Wazuh / Kibana'),('PURPOSE','Investigate & document')]
    for j,(k,v) in enumerate(events):
        yy=247+j*24; txt(d,52,yy,k,12,MUTED,'mono'); txt(d,166,yy,v,13,WHITE,'medium')
    # right: actual conceptual flow rather than fake stats
    d.rectangle((467,82,1084,333),fill='#0b1518',outline=LINE); txt(d,483,98,'EVENT INVESTIGATION / WORKFLOW',13,GREEN,'mono')
    stages=[('01','COLLECT','Firewall and system logs'),('02','CORRELATE','Review related events'),('03','INVESTIGATE','Validate context and scope'),('04','DOCUMENT','Record findings')]
    for j,(num,name,desc) in enumerate(stages):
        yy=132+j*48; active=int(t*4)==j
        d.rectangle((484,yy,1066,yy+39),fill='#203123' if active else '#101c20',outline='#789d44' if active else LINE)
        txt(d,499,yy+11,num,13,GREEN if active else DIM,'mono'); txt(d,540,yy+9,name,16,WHITE,'bold'); txt(d,704,yy+12,desc,13,MUTED,'regular')
        circle(d,1047,yy+19,4,GREEN if active else '#37514e')
    txt(d,35,351,'LAB FOCUS / NETWORK DEFENSE · LOG ANALYSIS · ETHICAL TESTING',12,MUTED,'mono'); txt(d,1084,351,'JMC / 002',12,GREEN,'mono',anchor='rt')
    return im

def terminal(i,n):
    im,d=base(316); t=i/n
    d.rectangle((12,12,W-13,52),fill='#142024'); line(d,[(12,52),(W-13,52)],LINE)
    for j,c in enumerate(['#51625e','#789348',GREEN]): circle(d,35+j*17,32,4,c)
    txt(d,104,32,'trololingo@lab: ~/field-notes',14,WHITE,'mono',anchor='lm'); txt(d,1082,32,'BASH / DEMO SESSION',12,MUTED,'mono',anchor='rm')
    rows=[('$ whoami','prompt'),('  john-marcos  |  cybersecurity student','out'),('$ cat focus.txt','prompt'),('  network-security / blue-team / ethical-hacking','out'),('$ cat workflow.txt','prompt'),('  configure  ->  observe  ->  investigate  ->  document','out')]
    # keep the first command visible; reveal the remaining lines in sequence.
    units=int(t*110)+22
    for j,(v,typ) in enumerate(rows):
        start=j*18; chars=max(0,min(len(v),int((units-start)*3)))
        if chars: txt(d,37,76+j*31,v[:chars],17,GREEN if typ=='prompt' else WHITE,'mono')
    if units>=112: txt(d,37,266,'$ _' if i%8<4 else '$',17,GREEN,'mono')
    line(d,[(795,70),(795,290)],LINE)
    txt(d,819,80,'FIELD NOTES',12,GREEN,'mono'); txt(d,819,114,'01 / Networks',18,WHITE,'medium'); txt(d,819,147,'02 / Defense',18,WHITE,'medium'); txt(d,819,180,'03 / Systems',18,WHITE,'medium'); txt(d,819,213,'04 / Python',18,WHITE,'medium'); txt(d,819,268,'Illustrative session',12,MUTED,'mono')
    return im

def render(name,func,count,delay):
    frames=[func(i,count) for i in range(count)]
    frames[0].save(OUT/(name+'.png'),optimize=True)
    # Fixed palette from a sample collage, avoids flicker across animation frames.
    thumb=Image.new('RGB',(W,frames[0].height*4))
    for j in range(4): thumb.paste(frames[j*count//4],(0,j*frames[0].height))
    pal=thumb.quantize(colors=96,method=Image.Quantize.MEDIANCUT)
    q=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in frames]
    q[0].save(OUT/(name+'.gif'),save_all=True,append_images=q[1:],duration=delay,loop=0,optimize=True,disposal=1)
if __name__=='__main__':
    render('identity',banner,48,110)
    render('operations',console,40,120)
    render('terminal',terminal,48,150)
