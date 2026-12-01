import sys; sys.path.insert(0,'rigs'); sys.path.insert(0,'animation_engine')
from characters import *
import time
t0=time.time()
for who in ('lea','thomas'):
    pen=Pen(W,H,SS,bg=(246,236,216))
    names=['neutral','blink','anger','joy','shock','grief','fatigue','fear']
    for i,n in enumerate(names):
        x=150+(i%3)*390; y=260+(i//3)*560
        pen.push(M_t(x,y),M_s(1.25))
        draw_head(pen,who,expr(n),'A' if n=='anger' else 'O' if n=='shock' else 'rest',yaw=0.25 if i%2 else 0,L='day',blink=(n=='blink'),seed=100)
        pen.pop()
    pen.push(M_t(930,1600),M_s(0.42)); person(pen,who,dict(x=0,y=0,expr=expr('neutral'),armL=dict(a1=-15,a2=-30,hand='open'),armR=dict(a1=20,a2=60,hand='point')),0,'day'); pen.pop()
    pen.out().convert('RGB').save(f'characters/{who}_sheet.png')
print(time.time()-t0)
