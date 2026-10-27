"""Animação vetorial procedural com Pillow, eSpeak NG e FFmpeg. Sem APIs."""
import os,sys,json,math,subprocess,wave,shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
W,H=960,540
FPS=15
DURATION=180
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fonts={}
def font(size,bold=False):
 key=(size,bold)
 if key not in fonts: fonts[key]=ImageFont.truetype(BOLD if bold else FONT,size)
 return fonts[key]
CAST={
'Juninho':('#319878','#edbb94',128,166),'Coach':('#eb589c','#e6ac7b',175,185),
'Fome':('#ffc94d','#ffda60',185,151),'Segurança':('#598cd2','#d6a07e',110,178),
'Amor':('#ed768c','#bc815d',180,184),'Estima':('#b59ae8','#e8b58b',188,175),
'Auto-atualização':('#48b9af','#b87552',155,170),'Medo':('#8a64bf','#b28ae5',80,157),
'Amigo':('#ef9b50','#aa795a',145,180),'Narrador':('#eff3ff','#ffffff',112,168)}
lines=json.loads(Path('dialogues.json').read_text())
SR=44100

def make_audio():
 mix=np.zeros(SR*DURATION,dtype=np.float32)
 rng=np.random.default_rng(42)
 # Trilha original: pizzicato sintetizado, sem samples de terceiros.
 for t in np.arange(0,DURATION,.5):
  n=int(.22*SR);tt=np.arange(n)/SR;freq=[130.81,164.81,196,164.81][int(t*2)%4]
  sig=.012*np.sin(2*np.pi*freq*tt)*np.exp(-tt*22)
  start=int(t*SR);mix[start:start+n]+=sig[:len(mix[start:start+n])]
 espeak=shutil.which('espeak-ng') or str(ROOT/'tools/usr/bin/espeak-ng')
 env=os.environ.copy();env['LD_LIBRARY_PATH']=str(ROOT/'tools/usr/lib/x86_64-linux-gnu');env['ESPEAK_DATA_PATH']=str(ROOT/'tools/usr/lib/x86_64-linux-gnu')
 cues=[]
 for i,(start,who,text) in enumerate(lines):
  output=ROOT/f'audio/{i:02d}.wav';pitch,speed=CAST[who][2:]
  next_start=lines[i+1][0] if i+1<len(lines) else 175
  if '--reuse-voices' not in sys.argv or not output.exists():
   subprocess.run([espeak,'--path='+str(ROOT/'tools/usr/lib/x86_64-linux-gnu'),'-v','pt-br','-p',str(pitch//2),'-s',str(speed),'-w',str(output),text],env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
  with wave.open(str(output)) as f:
   samples=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768;rate=f.getframerate()
  length=min(len(samples)/rate,next_start-start-.35)
  arr=np.interp(np.arange(int(length*SR))/SR,np.arange(len(samples))/rate*(length/(len(samples)/rate)),samples)
  mix[int(start*SR):int(start*SR)+len(arr)]+=arr*.72
  cues.append({'start':start,'end':start+length,'who':who,'text':text})
 # Efeitos originais: telefone, papéis, passos, ronco e transições.
 for t,kind in [(9,'phone'),(25,'whoosh'),(35,'paper'),(55,'phone'),(80,'whoosh'),(105,'phone'),(117,'whoosh'),(140,'whoosh'),(161,'step'),(162,'step'),(163,'step'),(165,'growl'),(171,'step')]:
  n=int(SR*(1 if kind=='growl' else .3));tt=np.arange(n)/SR
  if kind=='phone': sig=.13*(np.sin(2*np.pi*880*tt)+np.sin(2*np.pi*1108*tt))*(np.sin(2*np.pi*7*tt)>0)
  elif kind=='growl':sig=.25*np.sin(2*np.pi*(65*tt+10*tt**2))*(.5+.5*np.sin(2*np.pi*8*tt))
  elif kind=='step':sig=.18*rng.normal(size=n)*np.exp(-tt*35)
  else:sig=.10*rng.normal(size=n)*np.sin(np.pi*tt/tt[-1])
  mix[int(t*SR):int(t*SR)+n]+=sig
  write_wav(ROOT/f'audio/sfx_{t}_{kind}.wav',sig)
 write_wav(ROOT/'audio/mix.wav',mix)
 Path('audio/cues.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2))
 return cues

def write_wav(path,a):
 with wave.open(str(path),'w') as f:
  f.setparams((1,2,SR,0,'NONE','not compressed'));f.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())

def text(d,pos,txt,size=20,fill='#24324c',bold=False,anchor=None):d.text(pos,txt,font=font(size,bold),fill=fill,anchor=anchor)
def box(d,xy,fill,outline=None,r=14,width=3):d.rounded_rectangle(xy,r,fill,outline,width)
def wrap(d,txt,size,maxw):
 out=[];line=''
 for word in txt.split():
  new=(line+' '+word).strip()
  if d.textlength(new,font=font(size))>maxw and line:out.append(line);line=word
  else:line=new
 return out+[line]

def background(d,stage=False):
 d.rectangle((0,0,W,H),fill='#dce8f0' if not stage else '#1b2949')
 if stage:
  d.polygon([(130,0),(260,0),(500,448),(40,448)],fill='#354467');d.polygon([(750,0),(830,0),(940,448),(490,448)],fill='#303f62')
  d.rectangle((0,410,960,540),fill='#bd8567');box(d,(300,65,720,150),'#edf5f4');text(d,(510,105),'CONGRESSO • IDEIAS EM MOVIMENTO',17,bold=True,anchor='mm')
  for x in range(0,960,68):d.ellipse((x,485,x+57,555),fill='#101c34')
 else:
  d.rectangle((0,355,960,540),fill='#c99278');d.line((0,355,960,355),fill='#9f6a56',width=5)
  box(d,(38,65,240,245),'#fcf7e8','#9aaabc');d.rectangle((51,78,227,232),fill='#7ab4cf');d.ellipse((150,100,192,142),fill='#ffdf89');d.line((140,78,140,232),fill='white',width=6)
  box(d,(720,60,900,183),'#fbf4df');text(d,(810,87),'CALENDÁRIO',17,bold=True,anchor='mm');text(d,(810,126),'PRAZO: ONTEM',17,fill='#ba4961',bold=True,anchor='mm')
  box(d,(48,345,320,400),'#6b698c');d.rectangle((60,400,73,470),fill='#544655');d.rectangle((292,400,305,470),fill='#544655')
  box(d,(82,280,185,350),'#343e5d');d.polygon([(78,350),(200,350),(215,360),(65,360)],fill='#8e9db4')
  for x,y in [(220,324),(244,337),(264,314)]:box(d,(x,y,x+40,y+27),'#fff5dc',r=2);d.line((x+5,y+9,x+30,y+9),fill='#ba6771',width=2)
  d.rectangle((680,302,928,321),fill='#8d685c')
  for i,c in enumerate(['#66a9b1','#d18087','#e6b35d','#777aaf']):box(d,(700+i*41,240-i%2*12,729+i*41,302),c,r=3)


def character(d,name,x,y,t,s=1,talking=False,mood='normal',prop=True):
 color,skin,_,_=CAST[name]
 # Coordinates around feet; gesture, bob and blink remain deterministic.
 bob=math.sin(t*5+(len(name)))*2*s
 y+=bob
 def p(a,b):return (int(x+a*s),int(y+b*s))
 def ellipse(a,b,c,e,fill,outline='#26334b',width=3):d.ellipse((*p(a,b),*p(c,e)),fill=fill,outline=outline,width=max(1,int(width*s)))
 def line(points,fill,width=5):d.line([p(a,b) for a,b in points],fill=fill,width=max(1,int(width*s)),joint='curve')
 ellipse(-48,-9,48,5,'#866c6955',None)
 stride=math.sin(t*7)*6 if name=='Fome' else math.sin(t*2)*2
 line([(-17,-57),(-21-stride,0)],'#27334b',12);line([(17,-57),(21+stride,0)],'#27334b',12)
 line([(-24-stride,0),(-36-stride,0)],'#f3f1de',9);line([(20+stride,0),(36+stride,0)],'#f3f1de',9)
 box(d,(*p(-39,-144),*p(39,-51)),color,'#26334b',r=int(20*s),width=max(1,int(3*s)))
 gesture=math.sin(t*9)*16 if talking else math.sin(t*2)*5
 line([(-32,-129),(-57,-102-gesture),(-66,-122-gesture)],color,15)
 line([(32,-129),(56,-112+gesture),(67,-133+gesture)],color,15)
 ellipse(-74,-132-gesture,-59,-115-gesture,skin);ellipse(60,-143+gesture,75,-127+gesture,skin)
 ellipse(-43,-228,43,-142,skin)
 if name in ('Juninho','Amigo','Coach'):
  d.polygon([p(-42,-196),p(-48,-224),p(-33,-221),p(-24,-244),p(-10,-231),p(8,-242),p(17,-227),p(37,-231),p(43,-199),p(19,-213),p(-5,-207)],fill='#49352f',outline='#26334b')
 elif name=='Estima':
  d.arc((*p(-49,-236),*p(49,-132)),180,355,fill='#4b3457',width=max(1,int(14*s)))
 elif name=='Medo':
  d.polygon([p(-34,-218),p(-47,-251),p(-12,-231)],fill=color);d.polygon([p(12,-231),p(47,-251),p(34,-218)],fill=color)
 elif name=='Auto-atualização':
  d.arc((*p(-48,-237),*p(48,-142)),160,355,fill='#343149',width=max(1,int(12*s)))
 blink=(t+len(name)*.13)%4.1<.12
 for ex in (-17,17):
  if blink:line([(ex-9,-189),(ex+9,-189)],'#26334b',3)
  else:
   ellipse(ex-10,-202,ex+10,-181,'white',width=2);ellipse(ex-3,-196,ex+4,-185,'#24324c',width=1)
  brow=-211+(4 if mood=='worried' else 0)
  line([(ex-10,brow),(ex+9,brow+(-5 if mood=='worried' else 1))],'#49352f',3)
 if name=='Juninho':
  d.arc((*p(-28,-195),*p(-5,-174)),10,150,fill='#b47e78',width=2);d.arc((*p(5,-195),*p(28,-174)),10,150,fill='#b47e78',width=2)
 if talking:
  opening=4+abs(math.sin(t*23))*14
  ellipse(-13,-170,13,-166+opening,'#632e43',width=2);line([(-8,-166),(8,-166)],'white',3)
 else:d.arc((*p(-13,-178),*p(13,-158)),10,165,fill='#693743',width=max(1,int(2*s)))
 if name=='Coach':d.polygon([p(-6,-144),p(6,-144),p(10,-94),p(0,-84),p(-10,-94)],fill='#ffdf73')
 if prop:
  if name=='Fome':ellipse(-37,-104,40,-83,'#fffaf0');ellipse(-25,-99,28,-89,'#d8dfe5',width=2)
  if name=='Segurança':
   for i in range(3):
    box(d,(*p(28+i*7,-117-i*8),*p(65+i*7,-70-i*8)),'#fff7dc',r=2,width=1)
    text(d,p(32+i*7,-110-i*8),'R$',max(8,int(11*s)),fill='#ba4961',bold=True)
  if name in ('Amor','Coach','Amigo'):
   box(d,(*p(52,-155),*p(77,-112)),'#26334b',r=4);box(d,(*p(55,-150),*p(74,-121)),'#b4e3e9',r=2)
  if name=='Estima':
   ellipse(48,-168,87,-119,'#d7ecf4',outline='#d6a34d');line([(68,-119),(68,-98)],'#d6a34d',5)
 # Character name badge
 tw=d.textlength(name,font=font(max(10,int(13*s)),True));bx=x-tw/2-9
 box(d,(bx,y+10,bx+tw+18,y+32*s),'#fff8eb',r=7,width=1)
 text(d,(x,y+20*s),name,max(10,int(13*s)),bold=True,anchor='mm')

SCENES=[(0,25,'01 / MODO SOBREVIVÊNCIA'),(25,55,'02 / NECESSIDADES NA PORTA'),(55,80,'03 / VÁCUO & AUTOESTIMA'),(80,105,'04 / MASLOW NO QUARTO'),(105,140,'05 / O COMPLEXO DE JONAS'),(140,180,'06 / E SE EU CONSEGUIR?')]

def frame(t,cues):
 im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
 sc=next(i for i,(a,b,n) in enumerate(SCENES) if a<=t<b)
 cue=next((c for c in cues if c['start']<=t<c['end']),None)
 active=cue['who'] if cue else None
 stage=t>=161
 background(d,stage)
 text(d,(28,20),'JUNINHO E A PIRÂMIDE DO CAOS',19,bold=True,fill='#24324c' if not stage else '#eef4ff')
 text(d,(932,24),SCENES[sc][2],12,bold=True,fill='#526681' if not stage else '#bcd3f1',anchor='ra')
 if sc==0:
  character(d,'Juninho',510,427,t,1.2,active=='Juninho','worried')
  if t>=9:
   box(d,(705,190,893,442),'#25324e');box(d,(716,202,882,428),'#ffe4b9')
   character(d,'Coach',800,398,t,.68,active=='Coach')
   text(d,(800,215),'AO VIVO • 05:00',11,bold=True,anchor='mm')
  if 19<t<23:
   # Comedic close-up cut, with actual character redraw rather than text card.
   d.rectangle((0,60,960,460),fill='#c7dce6');character(d,'Juninho',480,690,t,2.45,active=='Juninho','worried')
 elif sc==1:
  character(d,'Juninho',480,420,t,1.08,active=='Juninho','worried')
  for who,target,enter in [('Fome',230,25),('Segurança',748,33)]:
   u=min(1,max(0,(t-enter)/1.0));xx=target+(-400 if who=='Fome' else 400)*(1-u)**2
   character(d,who,xx,425,t,1,active==who,'worried' if who=='Segurança' else 'normal')
  if t>34:
   for i in range(7):
    yy=210+((t*55+i*49)%200);xx=665+math.sin(t*2+i)*95
    box(d,(xx,yy,xx+29,yy+38),'#fff6dd',r=2,width=1);text(d,(xx+4,yy+7),'R$',10,fill='#a65c67')
 elif sc==2:
  character(d,'Juninho',480,420,t,1.04,active=='Juninho','worried')
  character(d,'Amor',228,425,t,1,active=='Amor','worried');character(d,'Estima',755,425,t,1,active=='Estima')
  if t>75:
   box(d,(353,90,608,145),'#fff7e6');text(d,(480,117),'♥ 3  •  SOFÁS CONFORTO curtiu',14,bold=True,anchor='mm')
 elif sc==3:
  character(d,'Juninho',238,430,t,1.05,active=='Juninho');character(d,'Auto-atualização',735,430,t,1.05,active=='Auto-atualização')
  if t>=94:
   # Five animated ribbons with porous edges and overlap instead of rigid gates.
   labels=['Auto-atualização','Estima','Amor e pertencimento','Segurança','Fisiológicas']
   colors=['#65c6ad','#b09cdb','#ef9aab','#79aad8','#ecc666']
   for j,label in enumerate(labels):
    yy=110+j*50;half=65+j*22;shift=math.sin(t*2+j)*4
    d.polygon([(480-half+shift,yy),(480+half+shift,yy),(499+half+shift,yy+42),(461-half+shift,yy+42)],fill=colors[j])
    text(d,(480+shift,yy+21),label,13,bold=True,anchor='mm')
   text(d,(480,382),'Prioridades podem coexistir e variar.',15,bold=True,anchor='mm')
 elif sc==4:
  character(d,'Juninho',480,425,t,1.05,active=='Juninho','worried')
  character(d,'Amigo',220,425,t,1,active=='Amigo')
  if t>=116:character(d,'Medo',754+math.sin(t*4)*10,410+math.sin(t*3)*10,t,1.1,active=='Medo','worried')
  if 105<t<115:
   box(d,(325,80,658,144),'#f5fff7');text(d,(490,101),'PROJETO APROVADO!',19,bold=True,anchor='mm');text(d,(490,126),'Você vai apresentar no congresso.',14,anchor='mm')
  if 124<t<139:
   box(d,(314,69,648,193),'#f4e9ff','#9d74c6');text(d,(480,90),'NA CABEÇA DO JUNINHO...',12,bold=True,anchor='mm')
   text(d,(480,131),['ERRO 404: FALA NÃO ENCONTRADA','GRUPO DA TURMA: 200 MENSAGENS','MICROFONE: TOC TOC... SOCORRO'][int((t-124)/2)%3],12,bold=True,anchor='mm')
   text(d,(480,163),'Plateia imaginária: ha ha ha!',12,anchor='mm')
 else:
  if t<161:
   character(d,'Medo',220,424,t,1.0,active=='Medo','worried');character(d,'Juninho',480,424,t,1.08,active=='Juninho');character(d,'Auto-atualização',755,424,t,1,active=='Auto-atualização')
   if 153<t<161:
    box(d,(320,70,645,130),'#e9fff5');text(d,(482,91),'✓ ACEITAR O CONVITE',18,bold=True,anchor='mm');text(d,(482,115),'Um passo possível de cada vez.',13,anchor='mm')
  else:
   x=360+min(1,(t-161)/3)*120;character(d,'Juninho',x,433,t,1.15,active=='Juninho')
   if t>=170:character(d,'Fome',max(170,1100-(t-170)*390),438,t,1,active=='Fome')
   if t>=175:
    d.rectangle((0,58,960,455),fill='#dceae8')
    for i,who in enumerate(list(CAST)[:-1]):character(d,who,82+i*99,322,175,.65,False)
    text(d,(480,72),'ABRAHAM MASLOW',23,bold=True,anchor='mm')
    text(d,(480,374),'A AUTO-ATUALIZAÇÃO É UM PROCESSO,',23,bold=True,anchor='mm')
    text(d,(480,407),'NÃO UM DESTINO.',23,bold=True,anchor='mm')
    text(d,(480,443),'Síntese didática • Fadiman e Frager, cap. 9, pp. 267–274',12,anchor='mm')
 # Continuous subtitles, not replacements for staging.
 if cue:
  box(d,(58,467,902,533),'#18253f',r=12)
  text(d,(78,475),cue['who'].upper(),11,fill='#ffdb82',bold=True)
  for j,ln in enumerate(wrap(d,cue['text'],16,800)[:2]):text(d,(78,491+j*20),ln,16,fill='white')
 else:
  text(d,(932,516),f'{int(t)//60}:{int(t)%60:02d}',12,fill='#fef7e7',anchor='ra')
 return im

def srt(cues):
 def tc(s):
  ms=round(s*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
 Path('output/legendas.srt').write_text('\n\n'.join(f"{i+1}\n{tc(c['start'])} --> {tc(c['end'])}\n{c['who']}: {c['text']}" for i,c in enumerate(cues)))

def main():
 cues=make_audio() if not Path('audio/cues.json').exists() or '--audio' in sys.argv else json.loads(Path('audio/cues.json').read_text())
 srt(cues)
 # Assets are also exported individually for editing and reuse.
 for who in CAST:
  if who=='Narrador':continue
  im=Image.new('RGB',(360,400),'#dce8f0');character(ImageDraw.Draw(im),who,180,340,0,1.25);im.save(ROOT/'assets'/f'{who}.png')
 for stage,name in [(False,'quarto'),(True,'auditorio')]:
  im=Image.new('RGB',(W,H));background(ImageDraw.Draw(im),stage);im.save(ROOT/f'assets/{name}.png')
 for t in [5,30,61,98,119,151,168,177]:frame(t,cues).save(ROOT/f'output/cena_{t:03}.jpg')
 if '--stills' in sys.argv:return
 target='output/Juninho_e_a_Piramide_do_Caos.mp4'
 cmd=['ffmpeg','-y','-loglevel','warning','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i','audio/mix.wav','-vf','scale=1920:1080:flags=lanczos,fps=30','-c:v','libx264','-preset','fast','-crf','20','-threads','4','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(DURATION),'-movflags','+faststart',target]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(DURATION*FPS):
  proc.stdin.write(frame(i/FPS,cues).tobytes())
  if i%(FPS*10)==0:print(f'Render {i/FPS:.0f}/{DURATION}s',flush=True)
 proc.stdin.close()
 if proc.wait():raise RuntimeError('FFmpeg falhou')
 subprocess.run(['ffmpeg','-y','-loglevel','error','-ss','55','-i',target,'-t','18','-vf','scale=960:540','-c:v','libx264','-preset','fast','-c:a','aac','-movflags','+faststart','output/previa.mp4'],check=True)
 print('Render concluído.',flush=True)
if __name__=='__main__':main()
