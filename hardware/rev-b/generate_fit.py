#!/usr/bin/env python3
"""Generate a 1:1 drill/fit drawing from the final KiCad board."""
import pcbnew as p
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
OUT=Path(__file__).resolve().parent
board=p.LoadBoard(str(OUT/'BallTracker.kicad_pcb'))
c=canvas.Canvas(str(OUT/'preview/fit.pdf'),pagesize=A4)
W,H=A4
c.setTitle('BallTracker Rev B - 1:1 mechanical fit')
def label(x,y,t,size=10):
    c.setFont('Helvetica',size);c.drawString(x*mm,y*mm,t)
label(18,278,'OPENSPORTSENSE / BALLTRACKER REV B',16)
label(18,269,'1:1 mechanical fit test   |   82 x 58 mm PCB',11)
label(18,260,'Print ACTUAL SIZE / 100%. Verify the 50 mm scale bar with a ruler.',10)
label(18,254,'Place the actual boards and connectors over the hole centers before ordering.',10)
x0,y0=69,230
def xy(pt):return (x0+p.ToMM(pt.x),y0-p.ToMM(pt.y))
c.setLineWidth(.28*mm)
for shape in board.GetDrawings():
    if shape.GetLayer()==p.Edge_Cuts and isinstance(shape,p.PCB_SHAPE):
        a,b=xy(shape.GetStart()),xy(shape.GetEnd());c.line(a[0]*mm,a[1]*mm,b[0]*mm,b[1]*mm)
# Dash nominal module outlines only, not copper geometry.
c.setDash(2,2);c.setStrokeColorRGB(.36,.36,.36)
# Actual ESP board dimensions measured by user: 29 x 51.74.
c.rect((x0+5.94)*mm,(y0-53.5)*mm,29*mm,51.74*mm,stroke=1,fill=0)
# TB6612 breakout approx 18.6 x 20.9 (verify physical part).
c.rect((x0+40.32)*mm,(y0-29.5)*mm,18.6*mm,20.9*mm,stroke=1,fill=0)
# Pololu #2836 module outline with header on the lower edge.
c.rect((x0+72.93)*mm,(y0-19.27)*mm,7.62*mm,11.4*mm,stroke=1,fill=0)
c.setDash();c.setStrokeColorRGB(0,0,0)
c.setLineWidth(.15*mm)
for fp in board.GetFootprints():
    for pad in fp.Pads():
        x,y=xy(pad.GetPosition());drill=pad.GetDrillSize()
        d=p.ToMM(drill.x)
        if d>0:
            c.circle(x*mm,y*mm,d*mm/2,stroke=1,fill=0)
    ref=fp.GetReference()
    if ref in ['J1','J2','J3','J4','J5','J6','J7','J8','J9','J10','J11']:
        # mark pin 1 in the print via small square outside the hole
        pad=next((pad for pad in fp.Pads() if pad.GetNumber()=='1'),None)
        if pad:
            x,y=xy(pad.GetPosition());c.rect((x-.9)*mm,(y-.9)*mm,1.8*mm,1.8*mm,stroke=1,fill=0)
label(x0+10.5,y0-20,'ESP32',8)
label(x0+10.5,y0-24,'25.64 mm rows',6.6)
label(x0+43.5,y0-18,'TB6612',7)
label(x0+43.0,y0-21.5,'15.24 mm rows',6)
label(x0+9.5,y0-49,'USB end',7)
label(x0+41,y0-32,'J5 motor',7)
label(x0+40,y0-40.5,'J8 limits',7)
label(x0+55,y0-40.5,'J9 I2C',7)
label(x0+40,y0-55,'J6 6V',7)
label(x0+73,y0-12,'5V',7)
label(x0+73,y0-15,'REG',7)
label(x0+71.5,y0-29.4,'J11 5V',6)
label(x0+54,y0-55,'J7 switch',7)
# Dimension lines and 50mm reference.
c.setLineWidth(.2*mm)
c.line(x0*mm,(y0-65)*mm,(x0+82)*mm,(y0-65)*mm)
for x in [x0,x0+82]:c.line(x*mm,(y0-63)*mm,x*mm,(y0-67)*mm)
label(x0+35,y0-69,'82 mm',9)
c.line((x0-5)*mm,y0*mm,(x0-5)*mm,(y0-58)*mm)
for y in [y0,y0-58]:c.line((x0-7)*mm,y*mm,(x0-3)*mm,y*mm)
label(x0-22,y0-30,'58 mm',9)
c.setLineWidth(.35*mm);c.line(20*mm,142*mm,70*mm,142*mm)
for x in [20,70]:c.line(x*mm,140*mm,x*mm,144*mm)
label(33,146,'50 mm scale',9)
label(18,129,'Top view: all three modules install on component side.',10)
label(18,122,'ESP32: antenna toward cutout, USB toward lower edge.',10)
label(18,115,'Driver: VM on J3 pin 1; PWMA on J4 pin 1; both toward top.',10)
label(18,108,'Regulator: J10 left VIN / middle GND / right VOUT; body toward top.',10)
label(18,101,'Squares identify pin 1. Confirm breakout pitches, sizes, and actual pin orders.',10)
label(18,94,'Four 3.2 mm mounting holes. Check USB cable and connector clearance.',10)
label(18,77,'This print is a mechanical aid, not a fabrication file.',10)
c.save()
