#!/usr/bin/env python3
"""Generate Rev B KiCad schematic and initial PCB. Requires KiCad pcbnew and numpy."""
import pcbnew as p, uuid, math, os, json, csv
from pathlib import Path
import numpy as np
import heapq
from collections import defaultdict
OUT=Path(__file__).resolve().parent
def uid(key): return str(uuid.uuid5(uuid.NAMESPACE_URL,'opensportsense-balltracker-revb:'+key))
def q(s): return json.dumps(str(s),ensure_ascii=False)
def V(x,y): return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def mm(v): return p.ToMM(v)
def sympin(label,net=None): return (str(label),net)
# Device header order copied from the verified PassRing carrier. Antenna at top.
left=['EN',36,39,34,35,32,33,25,26,27,14,12,13,'GND','5V']
right=[23,22,'TX0','RX0',21,19,18,5,17,16,4,2,15,'GND','3V3']
mapping={34:'VBAT_SENSE',25:'PWM_A',26:'AIN1',27:'AIN2',23:'STBY',32:'ENC_A',33:'ENC_B',18:'LIMIT_L',19:'LIMIT_R',21:'SDA',22:'SCL'}
def devnet(pin):
    return {'3V3':'+3V3','5V':'+5V','GND':'GND'}.get(pin,mapping.get(pin))
def devpins(row): return [sympin('GPIO'+str(x) if isinstance(x,int) else x,devnet(x)) for x in row]
S='Connector_PinSocket_2.54mm:PinSocket_1x{}_P2.54mm_Vertical'
JST='Connector_JST:JST_XH_B{}B-XH-A_1x0{}_P2.50mm_Vertical'
R='Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical'
parts={}
def part(ref,value,fp,pos,rot,pins,sch):
    parts[ref]=dict(value=value,fp=fp,pos=pos,rot=rot,pins=pins,sch=sch)
def pins(*ps):return [sympin(*x) for x in ps]
part('J1','ESP32 LEFT',S.format('15'),(7.62,8.89),0,devpins(left),(25.4,25.4))
part('J2','ESP32 RIGHT',S.format('15'),(33.26,8.89),0,devpins(right),(91.44,25.4))
# TB6612FNG standard 8+8 breakout; top view with VM/PWMA at antenna end.
# Confirm 15.24mm row spacing and pin order BEFORE buying/plugging in a clone.
part('J3','TB6612 POWER',S.format('08'),(42.0,10.16),0,pins(('VM','VMOTOR'),('VCC','+3V3'),('GND','GND'),('AO1','M1'),('AO2','M2'),('BO2',None),('BO1',None),('GND','GND')),(157.48,25.4))
part('J4','TB6612 CONTROL',S.format('08'),(57.24,10.16),0,pins(('PWMA','PWM_A'),('AIN2','AIN2'),('AIN1','AIN1'),('STBY','STBY'),('BIN1','GND'),('BIN2','GND'),('PWMB','GND'),('GND','GND')),(223.52,25.4))
# Harness order follows Pololu reference encoder. Build custom JST-XH adapter, never trust colors from another vendor.
part('J5','MOTOR + ENCODER',JST.format(6,6),(42.0,34.29),0,pins(('GND','GND'),('B','ENC_B'),('A','ENC_A'),('3V3','+3V3'),('M2','M2'),('M1','M1')),(157.48,83.82))
part('J6','6V NOMINAL IN',JST.format(2,2),(41.91,51.0),0,pins(('6V','VBAT_IN'),('GND','GND')),(25.4,83.82))
part('J7','MOTOR CUT-OFF','Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical',(55.88,51.0),0,pins(('6V','VBAT_IN'),('VM','VMOTOR')),(91.44,83.82))
part('J8','NC LIMITS',JST.format(3,3),(42.0,43.18),0,pins(('GND','GND'),('LEFT','LIMIT_L'),('RIGHT','LIMIT_R')),(223.52,83.82))
part('J9','3V3 I2C OPTIONAL',JST.format(4,4),(55.88,43.18),0,pins(('GND','GND'),('3V3','+3V3'),('SDA','SDA'),('SCL','SCL')),(223.52,111.76))
part('C1','220uF / 16V','Capacitor_THT:CP_Radial_D8.0mm_P2.50mm',(65.0,13.0),0,pins(('+','VMOTOR'),('-','GND')),(25.4,111.76))
part('C2','100uF / 10V','Capacitor_THT:CP_Radial_D6.3mm_P2.50mm',(65.0,23.5),0,pins(('+','+5V'),('-','GND')),(91.44,111.76))
part('C3','100nF','Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm',(64.0,30.5),0,pins(('1','+3V3'),('2','GND')),(157.48,111.76))
part('R1','10k STBY pull-down',R,(48.0,4.5),0,pins(('1','STBY'),('2','GND')),(25.4,137.16))
part('R2','10k ENC_A pull-up',R,(62.5,36.8),90,pins(('1','ENC_A'),('2','+3V3')),(91.44,137.16))
part('R3','10k ENC_B pull-up',R,(67.8,36.8),90,pins(('1','ENC_B'),('2','+3V3')),(157.48,137.16))
part('R4','10k LIMIT_L pull-up',R,(37.5,16.0),90,pins(('1','LIMIT_L'),('2','+3V3')),(223.52,137.16))
part('R5','10k LIMIT_R pull-up',R,(37.5,24.0),90,pins(('1','LIMIT_R'),('2','+3V3')),(25.4,157.48))
# Top-side Pololu #2836 regulator, nominal body extends toward the antenna.
# Viewed component-side with header at bottom: VIN, GND, VOUT left to right.
part('J10','5V BUCK-BOOST',S.format('03'),(74.2,18.0),90,pins(('VIN','VBAT_IN'),('GND','GND'),('VOUT','+5V_REG')),(91.44,101.6))
# Remove the shunt and disconnect battery before plugging in USB.
part('J11','5V LOGIC LINK','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',(74.2,32.0),90,pins(('REG','+5V_REG'),('ESP','+5V')),(157.48,101.6))
part('C4','47uF / 16V','Capacitor_THT:CP_Radial_D6.3mm_P2.50mm',(73.5,24.5),0,pins(('+','VBAT_IN'),('-','GND')),(157.48,121.92))
part('C5','100nF ADC filter','Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm',(3.2,19.5),90,pins(('1','VBAT_SENSE'),('2','GND')),(223.52,121.92))
part('R6','100k 1% (VBAT top)',R,(3.2,13.0),90,pins(('1','VBAT_IN'),('2','VBAT_SENSE')),(91.44,162.56))
part('R7','47k 1% (VBAT bottom)',R,(3.2,26.5),90,pins(('1','VBAT_SENSE'),('2','GND')),(157.48,162.56))
# Reorganize the schematic to keep power and sensing blocks on A4.
schematic_positions={
 'J5':(25.4,76.2),'J6':(91.44,76.2),'J7':(157.48,76.2),'J8':(223.52,76.2),
 'J9':(25.4,101.6),'J10':(91.44,101.6),'J11':(157.48,101.6),'C1':(223.52,101.6),
 'C2':(25.4,121.92),'C3':(91.44,121.92),'C4':(157.48,121.92),'C5':(223.52,121.92),
 'R1':(25.4,142.24),'R2':(91.44,142.24),'R3':(157.48,142.24),'R4':(223.52,142.24),
 'R5':(25.4,162.56),'R6':(91.44,162.56),'R7':(157.48,162.56),
}
for ref,pos in schematic_positions.items():parts[ref]['sch']=pos
root=uid('schematic')
def make_symbol(ref,d):
    n=len(d['pins']); h=n*2.54+2.54
    out=[f'(symbol "BallTracker:{ref}" (pin_names (offset 0.75)) (in_bom yes) (on_board yes)',
         f'(property "Reference" "{ref[0]}" (at 0 2.54 0) (effects (font (size 1.27 1.27))))',
         f'(property "Value" {q(d["value"])} (at 0 -{h+2.54:.2f} 0) (effects (font (size 1.0 1.0))))',
         f'(property "Footprint" {q(d["fp"])} (at 0 0 0) (effects (font (size 1 1)) (hide yes)))',
         f'(symbol "{ref}_0_1" (rectangle (start -7.62 1.27) (end 7.62 -{h-2.54:.2f}) (stroke (width 0.254) (type default)) (fill (type background))))',
         f'(symbol "{ref}_1_1"']
    for i,(label,net) in enumerate(d['pins'],1):
        out.append(f'(pin passive line (at 12.7 {-2.54*(i-1):.2f} 180) (length 5.08) (name {q(label)} (effects (font (size 1.0 1.0)))) (number "{i}" (effects (font (size 1.0 1.0)))))')
    return '\n'.join(out)+'))'
lib='(kicad_symbol_lib (version 20251024) (generator kicad_symbol_editor)\n'+ '\n'.join(make_symbol(r,d).replace('BallTracker:','') for r,d in parts.items())+')\n'
(OUT/'BallTracker.kicad_sym').write_text(lib)
(OUT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "BallTracker") (type "KiCad") (uri "${KIPRJMOD}/BallTracker.kicad_sym") (options "") (descr "Rev B carrier interface symbols")))\n')
out=[f'(kicad_sch (version 20250114) (generator eeschema) (uuid "{root}") (paper "A4") (title_block (title "OpenSportSense BallTracker Rev B") (rev "B"))','(lib_symbols',* [make_symbol(r,d) for r,d in parts.items()],')']
for r,d in parts.items():
    x,y=d['sch']; u=uid(r); val=d['value']
    out.append(f'(symbol (lib_id "BallTracker:{r}") (at {x} {y} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid "{u}") (property "Reference" "{r}" (at {x} {y-5.08} 0) (effects (font (size 1.27 1.27)))) (property "Value" {q(val)} (at {x} {y-2.54} 0) (effects (font (size 1 1)))) (property "Footprint" {q(d["fp"])} (at {x} {y} 0) (effects (font (size 1 1)) (hide yes)))')
    out.extend(f'(pin "{i}" (uuid "{uid(r+str(i))}"))' for i in range(1,len(d['pins'])+1))
    out.append(f'(instances (project "BallTracker" (path "/{root}" (reference "{r}") (unit 1)))))')
    for i,(label,net) in enumerate(d['pins'],1):
        yy=round(y+2.54*(i-1),2); xx=round(x+12.7,2)
        if net:
            out.append(f'(wire (pts (xy {xx} {yy}) (xy {xx+5.08:.2f} {yy})) (stroke (width 0) (type default)) (uuid "{uid(r+"wire"+str(i))}"))')
            out.append(f'(label {q(net)} (at {xx+5.08:.2f} {yy} 0) (effects (font (size 1 1)) (justify left bottom)) (uuid "{uid(r+"lab"+str(i))}"))')
        else: out.append(f'(no_connect (at {xx} {yy}) (uuid "{uid(r+"nc"+str(i))}"))')

for i,(x,y,t) in enumerate([(15,15,'REMOVABLE 30-PIN ESP32 / 25.64mm CENTERS'),(148,15,'TB6612FNG / CHANNEL A ONLY'),(15,175,'6V nominal input (4.5-6.6V design range). Regulator supplies 5V only to ESP32. External fuse.'),(15,180,'Open J7 for bench checks. Disconnect battery and remove J11 shunt before ESP32 USB programming.'),(15,185,'Encoder supply and logic 3.3V only. Verify harness pin order and motor stall current <=0.8A at 6V.'),(15,190,'NC limits closed to GND before movement. Protected LiPo + external 6V boost only; no onboard charger.')]):
    out.append(f'(text {q(t)} (at {x} {y} 0) (effects (font (size 1.27 1.27)) (justify left)) (uuid "{uid("text"+str(i))}"))')
out.append('(sheet_instances (path "/" (page "1"))) )')
(OUT/'BallTracker.kicad_sch').write_text('\n'.join(out)+'\n')
# Save board, use only standard library footprints.
b=p.BOARD(); b.SetCopperLayerCount(2)
netnames=sorted(set(n for d in parts.values() for _,n in d['pins'] if n))
nets={}
for name in netnames:
    nn=p.NETINFO_ITEM(b,'/'+name);b.Add(nn);nets[name]=nn
pads=defaultdict(list); allpads=[]
for r,d in parts.items():
    l,f=d['fp'].split(':'); fp=p.FootprintLoad('/usr/share/kicad/footprints/'+l+'.pretty',f)
    assert fp, d['fp']
    fp.SetFPID(p.LIB_ID(l,f));fp.SetReference(r);fp.SetValue(d['value']);fp.SetOrientationDegrees(d['rot']);fp.SetPosition(V(*d['pos']))
    fp.SetPath(p.KIID_PATH('/'+root+'/'+uid(r)))
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(V(0.85,0.85));fp.Reference().SetTextThickness(p.FromMM(.13))
    b.Add(fp)
    for pad in fp.Pads():
        index=int(pad.GetNumber())-1; net=d['pins'][index][1]
        if net: pad.SetNet(nets[net]);pads[net].append(pad)
        else:
            name=f"unconnected-({r}-{d['pins'][index][0]}-Pad{index+1})";nn=p.NETINFO_ITEM(b,name);b.Add(nn);pad.SetNet(nn)
        allpads.append((pad,net))
# 82 x 58mm carrier: top notch under antenna, socket rows 25.64mm apart.
outline=[(0,0),(9.6,0),(9.6,12.5),(31.28,12.5),(31.28,0),(82,0),(82,58),(0,58)]
for a,z in zip(outline,outline[1:]+outline[:1]):
    s=p.PCB_SHAPE(b);s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(V(*a));s.SetEnd(V(*z));s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));b.Add(s)
for i,(x,y) in enumerate([(3.5,3.5),(78.5,3.5),(3.5,54.5),(78.5,54.5)],1):
    l='MountingHole';f='MountingHole_3.2mm_M3';fp=p.FootprintLoad('/usr/share/kicad/footprints/'+l+'.pretty',f)
    fp.SetFPID(p.LIB_ID(l,f));fp.SetReference('H'+str(i));fp.SetValue('M3');fp.SetPosition(V(x,y));fp.SetAttributes(fp.GetAttributes() | p.FP_BOARD_ONLY);fp.Reference().SetVisible(False);fp.Value().SetVisible(False);b.Add(fp)
    for pad in fp.Pads():allpads.append((pad,None))
def silk(t,x,y,size=1,angle=0,layer=p.F_SilkS):
    s=p.PCB_TEXT(b);s.SetText(t);s.SetPosition(V(x,y));s.SetTextSize(V(size,size));s.SetTextThickness(p.FromMM(.15));s.SetTextAngle(p.EDA_ANGLE(angle,p.DEGREES_T));s.SetLayer(layer)
    if layer==p.B_SilkS:s.SetMirrored(True)
    b.Add(s)
silk('OPENSPORTSENSE',20.5,20,1.3);silk('BALLTRACKER REV B',20.5,23,1.1)
silk('ANTENNA',20.5,15,1);silk('USB END',20.5,48.7,1)
silk('TB6612FNG',49.6,17.5,1);silk('VM',45.0,8.2,.8);silk('PWM',53.8,7.8,.8)
silk('MOTOR / ENC',48,30.6,.9);silk('LIMITS',44.5,39.6,.8)
silk('I2C',59.6,39.6,.8);silk('6V IN',43.2,55.2,.9);silk('MOTOR SW',57.1,55.2,.9)
silk('6V NOMINAL',20.5,53,1)
silk('5V REG',76.74,10.0,.9);silk('5V LINK',76.7,29.8,.8)
silk('VIN',74.2,20.2,.8,layer=p.B_SilkS);silk('G',76.74,20.2,.8,layer=p.B_SilkS);silk('5V',79.28,20.2,.8,layer=p.B_SilkS)
silk('BAT ADC',20.5,30.5,.8)
# Pin order printed on solder side. B-side labels are mirrored for a correct view from below.
for ref in ['J1','J2','J3','J4']:
    d=parts[ref];x,y=d['pos']
    for i,(name,net) in enumerate(d['pins']):
        # put labels inside the rows in their own column, avoiding pad annuli.
        dx=4.5 if ref in ['J1','J3'] else -4.5
        if ref in ['J1','J2'] and i<2:continue
        silk(name,x+dx,y+i*2.54,.8,layer=p.B_SilkS)
# Adjust long default references, keeping them away from through holes.
for fp in b.GetFootprints():
    ref=fp.GetReference()
    if ref.startswith('H'):continue
    x,y=parts[ref]['pos']
    if ref in ['J1','J2','J3','J4']:
        fp.Reference().SetPosition(V(x,y-2.3))
    elif ref in ['J5','J6','J7','J8','J9']:
        fp.Reference().SetPosition(V(x-4.1,y))
    elif ref in ['R1','R2','R3','R4','R5','R6','R7']:
        fp.Reference().SetPosition(V(x,y+2.4 if ref!='R1' else y-2.1))
    elif ref in ['C1','C2','C3','C4','C5']:
        fp.Reference().SetPosition(V(x-4.9,y))
    if ref=='J10':fp.Reference().SetPosition(V(x-2.6,y))
    if ref=='J11':fp.Reference().SetPosition(V(x-3,y))
    if ref=='C4':fp.Reference().SetPosition(V(x+1.25,y+4.2))
    if ref=='C5':fp.Reference().SetPosition(V(x,y+2.7))
    if ref=='R6':fp.Reference().SetPosition(V(x,8.4))
    fp.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
# A* router on 0.254mm grid. 2 layers, use through-hole pads as transitions.
GRID=.254; NX=int(82/GRID)+1; NY=int(58/GRID)+1
X,Y=np.meshgrid(np.arange(NX)*GRID,np.arange(NY)*GRID,indexing='ij')
# obstacle for all edge clearances including cutout and mount holes
outside=(X<.9)|(X>81.1)|(Y<.9)|(Y>57.1)|((X>8.7)&(X<32.18)&(Y<13.4))
drawn=[]; via_drawn=[]
def xy(pad):
    pt=pad.GetPosition();return (mm(pt.x),mm(pt.y))
def grid(pt):return tuple(int(round(v/GRID)) for v in pt)
def point(g):return (g[0]*GRID,g[1]*GRID)
def dist(a,c):return math.hypot(a[0]-c[0],a[1]-c[1])
def disk(arr,c,r):
    x,y=c;i0=max(0,int((x-r)/GRID));i1=min(NX,int((x+r)/GRID)+2);j0=max(0,int((y-r)/GRID));j1=min(NY,int((y+r)/GRID)+2)
    arr[i0:i1,j0:j1]|=(X[i0:i1,j0:j1]-x)**2+(Y[i0:i1,j0:j1]-y)**2<=r*r
def line_mask(arr,a,c,r):
    i0=max(0,int((min(a[0],c[0])-r)/GRID));i1=min(NX,int((max(a[0],c[0])+r)/GRID)+2)
    j0=max(0,int((min(a[1],c[1])-r)/GRID));j1=min(NY,int((max(a[1],c[1])+r)/GRID)+2)
    xx=X[i0:i1,j0:j1]-a[0];yy=Y[i0:i1,j0:j1]-a[1];dx=c[0]-a[0];dy=c[1]-a[1];den=dx*dx+dy*dy
    t=np.clip((xx*dx+yy*dy)/den,0,1) if den else 0
    arr[i0:i1,j0:j1]|=(xx-t*dx)**2+(yy-t*dy)**2<=r*r
def masks(net,width):
    obs=np.stack([outside.copy(),outside.copy()]); vm=outside.copy()
    for pad,n in allpads:
        if n==net: continue
        sz=pad.GetSize();rad=(math.hypot(mm(sz.x),mm(sz.y)) if pad.GetShape() in (p.PAD_SHAPE_RECT,p.PAD_SHAPE_ROUNDRECT) else max(mm(sz.x),mm(sz.y)))/2
        for a in obs:disk(a,xy(pad),rad+width/2+.295)
        disk(vm,xy(pad),rad+.4+.37)
    for n,l,a,c,w in drawn:
        if n==net:continue
        line_mask(obs[l],a,c,w/2+width/2+.295)
        line_mask(vm,a,c,w/2+.4+.27)
    for n,c in via_drawn:
        if n==net:continue
        for a in obs: disk(a,c,.4+width/2+.295)
        disk(vm,c,.8+.27)
    return obs,vm
DIR=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)]
def route(net,a,c,width=.25):
    start=grid(a); goal=grid(c); obs,vm=masks(net,width)
    # allow exact pad center, but no crossing obstacle
    for k in (0,1): obs[k,start[0],start[1]]=False;obs[k,goal[0],goal[1]]=False
    def heur(x,y):return math.hypot(x-goal[0],y-goal[1])
    queue=[];cost={};previous={}
    for l in [0,1]:
        s=(*start,l);cost[s]=0;heapq.heappush(queue,(heur(*start),0,s))
    end=None
    while queue:
        _,g,s=heapq.heappop(queue)
        if g!=cost[s]:continue
        x,y,l=s
        if (x,y)==goal:end=s;break
        for dx,dy,w in DIR:
            i,j=x+dx,y+dy
            if not(0<=i<NX and 0<=j<NY) or obs[l,i,j]:continue
            if dx and dy and (obs[l,i,y] or obs[l,x,j]):continue
            ns=(i,j,l);ng=g+w
            if ng<cost.get(ns,float('inf')):
                cost[ns]=ng;previous[ns]=s;heapq.heappush(queue,(ng+heur(i,j),ng,ns))
        if not vm[x,y] and not obs[1-l,x,y]:
            ns=(x,y,1-l);ng=g+12
            if ng<cost.get(ns,float('inf')):
                cost[ns]=ng;previous[ns]=s;heapq.heappush(queue,(ng+heur(x,y),ng,ns))
    if not end: print('UNROUTED',net,a,c,flush=True);return False
    path=[end]
    while path[-1] in previous:path.append(previous[path[-1]])
    path.reverse()
    def seg(l,aa,cc):
        if dist(aa,cc)<.0001:return
        tr=p.PCB_TRACK(b);tr.SetStart(V(*aa));tr.SetEnd(V(*cc));tr.SetWidth(p.FromMM(width));tr.SetLayer([p.F_Cu,p.B_Cu][l]);tr.SetNet(nets[net]);b.Add(tr);drawn.append((net,l,aa,cc,width))
    seg(path[0][2],a,point(path[0]))
    j=0
    while j<len(path)-1:
        z=path[j];k=j+1;n=path[k]
        if z[2]!=n[2]:
            via=p.PCB_VIA(b);via.SetPosition(V(*point(z)));via.SetWidth(p.FromMM(.8));via.SetDrill(p.FromMM(.4));via.SetViaType(p.VIATYPE_THROUGH);via.SetLayerPair(p.F_Cu,p.B_Cu);via.SetNet(nets[net]);b.Add(via);via_drawn.append((net,point(z)));j=k;continue
        dv=(n[0]-z[0],n[1]-z[1])
        while k+1<len(path) and path[k+1][2]==z[2] and (path[k+1][0]-path[k][0],path[k+1][1]-path[k][1])==dv:k+=1
        seg(z[2],point(z),point(path[k]));j=k
    seg(path[-1][2],point(path[-1]),c)
    print('routed',net,round(cost[end]*GRID,1),'mm weighted',flush=True);return True
# Route motor current before the signal wiring. Keep motor and power 0.8mm.
order=['VBAT_IN','+5V_REG','+5V','VMOTOR','M1','M2','GND','+3V3','PWM_A','AIN1','AIN2','STBY','ENC_A','ENC_B','LIMIT_L','LIMIT_R','SDA','SCL','VBAT_SENSE']
for net in order:
    ps=pads[net]
    if len(ps)<2:continue
    vs=[xy(pad) for pad in ps]
    connected=[vs.pop(0)]
    while vs:
        a,c=min(((a,c) for a in connected for c in vs),key=lambda z:dist(*z))
        w=.8 if net in ('VBAT_IN','+5V_REG','+5V','VMOTOR','M1','M2') else .5 if net in ('+3V3','GND') else .25
        ok=route(net,a,c,w)
        if not ok:raise RuntimeError('Failed to route '+net)
        vs.remove(c);connected.append(c)
# Ground planes on both sides. Polygon tracks outline, not the antenna cut-out.
for layer in [p.F_Cu,p.B_Cu]:
    zone=p.ZONE(b);zone.SetLayer(layer);zone.SetNet(nets['GND']);zone.SetLocalClearance(p.FromMM(.25));zone.SetThermalReliefGap(p.FromMM(.3));zone.SetThermalReliefSpokeWidth(p.FromMM(.35));zone.SetMinThickness(p.FromMM(.2));zone.SetPadConnection(p.ZONE_CONNECTION_FULL)
    poly=zone.Outline();poly.NewOutline()
    for x,y in outline:poly.Append(int(p.FromMM(x)),int(p.FromMM(y)))
    b.Add(zone)
p.SaveBoard(str(OUT/'BallTracker.kicad_pcb'),b)
with (OUT/'pinmap.csv').open('w') as f:
    writer=csv.writer(f);writer.writerow(['Reference','Pin','Name','Net','X_mm','Y_mm'])
    for ref,d in parts.items():
        fp=next(fp for fp in b.GetFootprints() if fp.GetReference()==ref)
        for pad in sorted(fp.Pads(),key=lambda p:int(p.GetNumber())):
            i=int(pad.GetNumber());name,net=d['pins'][i-1];writer.writerow([ref,i,name,net or 'NC',*xy(pad)])
print("done",flush=True)
