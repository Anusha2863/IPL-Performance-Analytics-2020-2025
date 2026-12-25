from pathlib import Path
from analysis import *
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as H, white
def font(n,f): pdfmetrics.registerFont(TTFont(n,str(Path(__file__).parent/"fonts"/f)))
font('R','Carlito-Regular.ttf');font('B','Carlito-Bold.ttf')
NAVY,ROYAL,BLUE,CYAN,ORANGE,RED=map(H,['#0C1F63','#1C3A8F','#0A2A9E','#19B5E8','#F76B1C','#C8373F'])
PANEL,GREY,INK,MUTE,LINE=map(H,['#F1F1F6','#FFFFFF','#141A2E','#666D80','#E2E4EC'])

W,Ht=1280,720
(ROOT/'Report').mkdir(parents=True,exist_ok=True)
c=canvas.Canvas(str(ROOT/'Report'/'IPL_Analytics_Report.pdf'),pagesize=(W,Ht))
c.setTitle('IPL Performance Analysis 2020-2025')
def R(x_,y,w,h,col,r=0,stroke=None):   # y measured from top
    c.setFillColor(col)
    if stroke: c.setStrokeColor(stroke);c.setLineWidth(1)
    c.roundRect(x_,Ht-y-h,w,h,r,fill=1,stroke=1 if stroke else 0)
def t(x_,y,s,sz=12,col=INK,f='R',a='l'):
    c.setFillColor(col);c.setFont(f,sz)
    {'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[a](x_,Ht-y,str(s))
def para(x_,y,s,w,sz=13,col=INK,lead=None):
    line=''
    for wd in s.split():
        if pdfmetrics.stringWidth((line+' '+wd).strip(),'R',sz)>w: t(x_,y,line,sz,col);y+=lead or sz*1.45;line=wd
        else: line=(line+' '+wd).strip()
    t(x_,y,line,sz,col);return y
def L(a,b_,d_,e,col,w=1):
    c.setStrokeColor(col);c.setLineWidth(w);c.line(a,Ht-b_,d_,Ht-e)
def circ(a,b_,r,col):
    c.setFillColor(col);c.circle(a,Ht-b_,r,fill=1,stroke=0)
# original icons
def ball(a,b_,r,col=RED):
    circ(a,b_,r,col);c.setStrokeColor(white);c.setLineWidth(max(1,r*.07))
    for s in(-1,1):
        p=c.beginPath();p.moveTo(a+s*r*.18,Ht-b_+r*.96);p.curveTo(a+s*r*.5,Ht-b_+r*.35,a+s*r*.5,Ht-b_-r*.35,a+s*r*.18,Ht-b_-r*.96);c.drawPath(p)
def bat_(a,b_,s,ang=35):
    c.saveState();c.translate(a,Ht-b_);c.rotate(-ang);c.setFillColor(H('#E8B874'));c.roundRect(-s*.11,-s*.5,s*.22,s*.68,s*.05,fill=1,stroke=0)
    c.setFillColor(ORANGE);c.roundRect(-s*.04,s*.17,s*.08,s*.33,s*.03,fill=1,stroke=0);c.restoreState()
def stumps(a,b_,s,col=white):
    for i in(-1,0,1): R(a+i*s*.25-s*.05,b_-s*.4,s*.1,s*.9,col,s*.03)
    for i in(-1,0): R(a+i*s*.25,b_-s*.5,s*.25,s*.08,ORANGE,2)
def trophy(a,b_,s,col=H('#F5B82E')):
    c.setStrokeColor(col);c.setLineWidth(s*.07)
    for k in(-1,1): c.circle(a+k*s*.3,Ht-b_+s*.22,s*.15,fill=0,stroke=1)
    p=c.beginPath();p.moveTo(a-s*.3,Ht-b_+s*.45);p.lineTo(a+s*.3,Ht-b_+s*.45);p.curveTo(a+s*.28,Ht-b_-s*.12,a-s*.28,Ht-b_-s*.12,a-s*.3,Ht-b_+s*.45);c.setFillColor(col);c.drawPath(p,fill=1,stroke=0)
    R(a-s*.05,b_,s*.1,s*.3,col);R(a-s*.25,b_+s*.28,s*.5,s*.13,col,3)
def bars_icon(a,b_,s,col=white):
    for i,h_ in enumerate([.4,.65,.5,.9]): R(a-s*.45+i*s*.25,b_+s*.45-s*h_,s*.16,s*h_,col,1)
def badge(a,b_,r,team):
    circ(a,b_,r,ROYAL);circ(a,b_,r-2,white);t(a,b_+r*.22,ab[team],r*(.62 if len(ab[team])>3 else .72),ROYAL,'B','c')
def bg():
    c.linearGradient(0,Ht,W,0,[H('#1C3A8F'),NAVY,H('#101A55'),H('#5A1634')],[0,.45,.75,1])
def header(title,page):
    bg();R(14,10,W-28,700,PANEL,18);R(14,10,W-28,62,ROYAL,18);R(14,50,W-28,22,ROYAL)
    for i,col in enumerate([ORANGE,H('#F5C518'),H('#7ED957'),CYAN]):
        L(300,60,370+i*12,20+i*10,col,2.5)
    ball(48,41,17);bat_(58,40,38)
    t(84,37,'IPL ANALYTICS',17,white,'B');t(84,55,'2020 – 2025',12,CYAN,'B')
    t(460,49,title,24,white,'B')
    for i,(n_,k) in enumerate([('Home','p1'),('Overview','p2'),('Team & Player','p3'),('Trends','p4')]):
        cx=800+i*125;on=(k=='p%d'%page)
        t(cx,46,n_,13,white if on else H('#C7D2F5'),'B' if on else 'R','c')
        if on: R(cx-35,56,70,4,ORANGE,2)
        c.linkRect('',k,(cx-55,Ht-64,cx+55,Ht-20),relative=0,thickness=0)
    c.bookmarkPage('p%d'%page)
    for i,(ic,k) in enumerate([(None,'p1'),(bars_icon,'p2'),(trophy,'p3'),(None,'p4')]):
        yy=130+i*92;on=(k=='p%d'%page)
        R(26,yy-28,52,56,BLUE if on else GREY,10)
        col=white if on else ROYAL
        if i==0:
            p=c.beginPath();p.moveTo(36,Ht-yy+3);p.lineTo(52,Ht-yy+17);p.lineTo(68,Ht-yy+3);p.close();c.setFillColor(col);c.drawPath(p,fill=1,stroke=0);R(42,yy-4,20,18,col,1)
        elif i==1: bars_icon(52,yy,30,col)
        elif i==2: trophy(52,yy-3,30,col)
        else:
            pts=[(36,yy+12),(46,yy),(55,yy+5),(68,yy-13)]
            for p_,q in zip(pts,pts[1:]): L(*p_,*q,col,3.5)
        c.linkRect('',k,(26,Ht-yy-28,78,Ht-yy+28),relative=0,thickness=0)
def foot(s): t(92,700,s,9.5,MUTE)
def panel(x_,y,w,h,title,note=None):
    R(x_,y,w,h,GREY,12);t(x_+14,y+25,title,15,INK,'B')
    if note: t(x_+14,y+h-11,note,10.5,MUTE)
def vbars(x_,y,w,h,vals,labs,col=BLUE,fmt='{:,.0f}',hi=ORANGE):
    mx=max(vals);sl=w/len(vals)
    for i,v in enumerate(vals):
        bh=(h-30)*v/mx;R(x_+i*sl+sl*.18,y+h-16-bh,sl*.64,bh,hi if v==mx else col,3)
        t(x_+i*sl+sl/2,y+h-21-bh,fmt.format(v),10.5,INK,'B','c');t(x_+i*sl+sl/2,y+h-2,labs[i],10.5,MUTE,'R','c')
def line(x_,y,w,h,vals,labs,col=BLUE,fmt='{:.0f}',lo=None,hi=None):
    lo=min(vals)*.9 if lo is None else lo;hi=max(vals)*1.04 if hi is None else hi
    pts=[(x_+20+i*(w-40)/(len(vals)-1),y+h-16-(v-lo)/(hi-lo)*(h-34)) for i,v in enumerate(vals)]
    for p_,q in zip(pts,pts[1:]): L(*p_,*q,col,2.5)
    for (a,b_),v,l in zip(pts,vals,labs):
        circ(a,b_,3.8,col);t(a,b_-8,fmt.format(v),10.5,INK,'B','c');t(a,y+h-2,l,10.5,MUTE,'R','c')
def donut(a,b_,r,parts):
    s=sum(v for v,_ in parts);ang=90
    for v,col in parts:
        e=-360*v/s;c.setFillColor(col);c.wedge(a-r,Ht-b_-r,a+r,Ht-b_+r,ang,e,fill=1,stroke=0);ang+=e
    circ(a,b_,r*.64,white)
def kpi(x_,y,w,lab,val,sub,icon):
    R(x_,y,w,80,GREY,12);R(x_+12,y+14,52,52,BLUE,12);icon(x_+38,y+40)
    t(x_+w-14,y+22,lab,12,MUTE,'B','r');t(x_+w-14,y+52,val,29,ROYAL,'B','r');t(x_+w-14,y+70,sub,10,ORANGE,'B','r')
ic=[lambda a,b_:stumps(a,b_,34),lambda a,b_:trophy(a,b_-3,34),lambda a,b_:bat_(a,b_,40),lambda a,b_:ball(a,b_,15)]
SRC='Source: ritesh-ojha/IPL-DATASET (MIT-licensed). Super Over deliveries excluded from regular-innings totals.'
top=T.index[0];tb=bat.index[0];tw=bo.index[0]

# PAGE 1
bg();c.bookmarkPage('p1')
R(0,0,W,120,ROYAL)
for i,col in enumerate([ORANGE,H('#F5C518'),H('#7ED957'),CYAN]):
    L(1040,100,1150+i*30,15+i*22,col,4)
ball(95,60,36);bat_(120,58,82)
t(180,62,'IPL PERFORMANCE ANALYSIS',42,white,'B');t(182,94,'Seasons 2020 – 2025  |  A sports analytics dashboard project',17,CYAN,'B')
R(55,142,885,82,GREY,12);t(75,168,'Project Overview',17,RED,'B')
para(75,190,f'This report studies {int(S.matches.sum())} Indian Premier League matches and {int(S.runs.sum()):,} runs from six seasons. It turns ball-by-ball records into dashboards on teams, players and season trends, so readers can compare performance quickly.',850,13)
secs=[('Team Analysis',f'Compares all ten franchises on matches played, wins, win percentage and championship titles, along with batting run rate and bowling economy. It shows which sides stayed consistent and which peaked in a single season. GT and LSG joined in 2022, so their totals cover four seasons.',lambda a,b_:trophy(a,b_-5,58)),
('Player Analysis','Ranks the leading run scorers and wicket takers of 2020–2025. Strike rate and economy rate sit beside the totals, so volume and efficiency can be judged together. Season leaders are listed to show who dominated each year.',lambda a,b_:bat_(a,b_,68)),
('Trend Analysis','Tracks how the league changed from season to season: match count, scoring, wickets, sixes, toss decisions, venues and champions. These patterns show the game becoming higher scoring and help frame match strategy.',lambda a,b_:bars_icon(a,b_,58))]
for i,(h_,s,icf) in enumerate(secs):
    y=244+i*146
    R(55,y,100,100,BLUE,16);icf(105,y+50)
    R(175,y,765,130,GREY,12);t(195,y+28,h_,19,ROYAL,'B');para(195,y+54,s,725,13.5,INK,21)
# illustrations
for i,(lab,f) in enumerate([('Bat & Ball',lambda:(bat_(1085,205,150),ball(1155,235,30))),('Stumps',lambda:stumps(1115,377,120)),('Champions',lambda:trophy(1115,520,130))]):
    y=142+i*154;R(980,y,270,140,H('#1C3A8F'),16);c.saveState()
    if i==0: bat_(1095,y+68,130);ball(1155,y+92,25)
    elif i==1: stumps(1115,y+70,105);ball(1180,y+108,15)
    else: trophy(1115,y+58,108)
    c.restoreState()
t(640,704,'Home  •  IPL Overview  •  Team & Player Analysis  •  Trend Analysis',11,H('#C7D2F5'),'R','c')
c.showPage()

# PAGE 2
header('IPL Overview Dashboard',2)
kx=92;kw=284.5
for i,(a,v,s) in enumerate([('Total Matches',f'{int(S.matches.sum())}','6 seasons, 2020–2025'),('Total Teams','10','8 in 2020–21, 10 from 2022'),('Total Runs',f'{int(S.runs.sum()):,}','includes extras'),('Total Wickets',f'{int(S.wk.sum()):,}','all dismissals, incl. run outs')]):
    kpi(kx+i*(kw+8),82,kw,a,v,s,ic[i])
panel(92,172,390,256,'Season-wise Performance: Runs',f'2025 produced the most runs: {int(S.runs[2025]):,}.')
vbars(104,208,366,194,S.runs.tolist(),Y)
panel(490,172,390,256,'Team Wins & Titles',f'{ab[top]} won the most matches ({int(T.W[top])}).')
mx=T.W.max()
for i,(n_,r_) in enumerate(T.iterrows()):
    y=207+i*19.4;t(540,y+10,ab[n_],11,INK,'B','r');R(548,y,250*r_.W/mx,13,ORANGE if r_.titles else BLUE,3)
    t(554+250*r_.W/mx,y+11,int(r_.W),10.5,INK,'B');
    if r_.titles: 
        for k in range(int(r_.titles)): trophy(845+k*17,y+4,13)
panel(888,172,366,256,'Season Champions','The winner of each season’s last match (the final).')
for i,y_ in enumerate(Y):
    y=208+i*32;R(900,y,342,28,PANEL,7);t(912,y+19,y_,12,ROYAL,'B');badge(975,y+14,13,champ[y_]);t(996,y+19,champ[y_],11.5,INK,'B')
def table(x_,y,cols,rows,xs,al,step=24,sz=11.5):
    for h_,dx,a in zip(cols,xs,al): t(x_+dx,y,h_,10.5,MUTE,'B',a)
    for i,row in enumerate(rows):
        yy=y+step*(i+1);L(x_,yy-step+7,x_+xs[-1],yy-step+7,LINE)
        for v,dx,a in zip(row,xs,al): t(x_+dx,yy,v,sz,INK,'R',a)
panel(92,436,390,248,'Top Run Scorers',f'{nm(tb)} leads with {int(bat.r[tb]):,} runs.')
table(108,483,['#','Batter','Strike rate','Runs'],[(i+1,nm(n_),f'{r_.sr:.1f}',f'{int(r_.r):,}') for i,(n_,r_) in enumerate(bat.head(6).iterrows())],[0,28,285,358],'llrr')
panel(490,436,390,248,'Top Wicket Takers',f'{nm(tw)} leads with {int(bo.w[tw])} wickets.')
table(506,483,['#','Bowler','Economy','Wickets'],[(i+1,nm(n_),f'{r_.econ:.2f}',int(r_.w)) for i,(n_,r_) in enumerate(bo.head(6).iterrows())],[0,28,285,358],'llrr')
fp=(m.toss_decision=='field').mean()*100;tw_=(dec.toss_winner==dec.winner).mean()*100
panel(888,436,366,248,'Toss Decision Analysis',f'Toss winners went on to win {tw_:.1f}% of decided matches.')
donut(975,560,72,[(fp,BLUE),(100-fp,ORANGE)]);t(975,566,f'{fp:.0f}%',22,ROYAL,'B','c')
for i,(l,v,col) in enumerate([('Chose to field',fp,BLUE),('Chose to bat',100-fp,ORANGE)]):
    y=535+i*46;circ(1078,y,6,col);t(1092,y+5,l,13,INK,'B');t(1092,y+22,f'{v:.1f}% of tosses',11,MUTE)
foot(SRC);c.showPage()

# PAGE 3
header('Team & Player Analysis',3)
panel(92,82,104,602,'Teams')
for i,n_ in enumerate(T.index): badge(144,138+i*55,23,n_)
panel(204,82,520,322,'Team Performance Comparison',f'{ab[T.pct.idxmax()]} has the best win rate ({T.pct.max():.1f}%). Win % uses all matches played.')
table(220,130,['Team','Played','Wins','Win %','Titles'],[(n_,int(r_.P),int(r_.W),f'{r_.pct:.1f}%',int(r_.titles)) for n_,r_ in T.iterrows()],[0,290,354,424,488],'lrrrr',24,12)
panel(204,412,520,272,'Batting vs Bowling by Team (runs per over)',f'Best batting: {ab[T.rr.idxmax()]} {T.rr.max():.2f}. Tightest bowling: {ab[T.er.idxmin()]} {T.er.min():.2f}.')
for i,(l,col) in enumerate([('Batting run rate',BLUE),('Bowling economy (lower is better)',ORANGE)]):
    R(220+i*150,448,10,10,col,2);t(235+i*150,457,l,10.5,MUTE)
for i,(n_,r_) in enumerate(T.iterrows()):
    a=224+i*49
    for k,(v,col) in enumerate([(r_.rr,BLUE),(r_.er,ORANGE)]):
        h_=(v-6)/4*150;R(a+k*19,645-h_,17,h_,col,2);t(a+k*19+8.5,641-h_,f'{v:.1f}',9,INK,'B','c')
    t(a+18,659,ab[n_],10.5,INK,'B','c')
t(712,457,'axis starts at 6.0',9,MUTE,'R','r')
def hb(x_,y,w,items,col,fmt):
    mx=max(v for _,v in items)
    for i,(n_,v) in enumerate(items):
        yy=y+i*31;t(x_+112,yy+12,n_,11.5,INK,'R','r');R(x_+122,yy,(w-170)*v/mx,17,ORANGE if i==0 else col,3);t(x_+128+(w-170)*v/mx,yy+13,fmt.format(v),11,INK,'B')
panel(732,82,522,240,'Top Batsmen: Total Runs','Bars show runs scored, 2020–2025.')
hb(740,121,500,[(nm(n_),r_.r) for n_,r_ in bat.head(6).iterrows()],BLUE,'{:,.0f}')
panel(732,330,522,240,'Top Bowlers: Total Wickets','Run outs are not credited to bowlers.')
hb(740,369,500,[(nm(n_),r_.w) for n_,r_ in bo.head(6).iterrows()],BLUE,'{:.0f}')
R(732,578,522,106,ROYAL,12);t(748,601,'Season leaders: Orange Cap (runs) and Purple Cap (wickets)',12.5,white,'B')
for i,y_ in enumerate(Y):
    a=748+(i%2)*255;yy=625+(i//2)*22;n1=sb[y_].idxmax();n2=sw[y_].idxmax()
    last=lambda s:nm(s).split()[-1] if s!='KL Rahul' else 'Rahul'
    t(a,yy,f'{y_}',11,CYAN,'B');t(a+36,yy,f'{last(n1)} {sb[y_].max()}  |  {last(n2)} {sw[y_].max()}',11,white)
foot(SRC+' Strike rate excludes wides.');c.showPage()

# PAGE 4
header('Trend Analysis',4)
def ch(k,f='{:+.1f}%'): return f.format((S[k][2025]/S[k][2020]-1)*100)+' vs 2020'
for i,(a,v,s) in enumerate([('Matches in 2025',int(S.matches[2025]),ch('matches')),('Runs per match, 2025',f'{S.rpm[2025]:.1f}',ch('rpm')),('Sixes in 2025',f'{int(S.sixes[2025]):,}',ch('sixes')),('Wickets per match, 2025',f'{S.wpm[2025]:.1f}',ch('wpm'))]):
    kpi(92+i*292.5,82,284.5,a,v,s,ic[[0,2,1,3][i]])
panel(92,172,383,256,'Season-wise Match Trend','The league grew from 60 to 74 scheduled matches in 2022.')
vbars(104,208,359,194,S.matches.tolist(),Y)
panel(483,172,383,256,'Run-scoring Trend',f'Average first-innings score: {S["first"][2020]:.0f} to {S["first"][2025]:.0f}.')
t(497,215,'Average first-innings score',10.5,MUTE);line(495,220,359,182,S['first'].tolist(),Y)
panel(874,172,380,256,'Wicket Trend',f'Most wickets: {S.wk.idxmax()} ({int(S.wk.max())}).')
vbars(886,208,356,194,S.wk.tolist(),Y)
panel(92,436,383,248,'Toss Decision Trend (%)','Blue: chose to field. Orange: toss winner also won.')
for v,col,off in [(S.field,BLUE,0),(S.tosswin,ORANGE,0)]:
    line(104,474,359,184,v.tolist(),Y,col,'{:.0f}',30,100)
panel(483,436,383,248,'Venue Analysis (most used)','Bar: matches hosted. Right: average first-innings score.')
t(850,480,'Avg score',10,MUTE,'B','r')
for i,(n_,r_) in enumerate(V.iterrows()):
    y=488+i*28;t(497,y+11,n_,10.5,INK);R(652,y,135*r_.n/V.n.max(),13,BLUE,3);t(657+135*r_.n/V.n.max(),y+11,int(r_.n),10.5,INK,'B');t(850,y+11,f'{r_.f:.0f}',11,ROYAL,'B','r')
panel(874,436,380,248,'Year-wise Champions Comparison','W/P includes playoffs.')
table(890,485,['Year','Champion','Runner-up','W/P','Win %'],rows,[0,62,165,285,345],'lllrr',27,12)
foot(SRC+' Matches = those with recorded data; some washouts may be absent.');c.showPage();c.save()
