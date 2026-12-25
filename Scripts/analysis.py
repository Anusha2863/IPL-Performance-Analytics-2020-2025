"""All KPIs and rankings used in the report. Run to export them to Results/."""
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/"Dataset"
m=pd.read_csv(D/"matches.csv"); x=pd.read_csv(D/"deliveries.csv",low_memory=False)
b=pd.read_csv(D/"deliveries_extras.csv",low_memory=False)
ab={'Chennai Super Kings':'CSK','Delhi Capitals':'DC','Gujarat Titans':'GT','Kolkata Knight Riders':'KKR','Lucknow Super Giants':'LSG','Mumbai Indians':'MI','Punjab Kings':'PBKS','Rajasthan Royals':'RR','Royal Challengers Bengaluru':'RCB','Sunrisers Hyderabad':'SRH'}
Y=list(range(2020,2026))
final=m.sort_values(['date','match_id']).groupby('y').tail(1).set_index('y')
champ={y:final.winner[y] for y in Y};runner={y:(final.team2[y] if final.team1[y]==champ[y] else final.team1[y]) for y in Y}
x['wk']=((x.wicket==1)&(x.wicket_kind!='retired hurt')).astype(int)
S=pd.DataFrame(index=Y)
S['matches']=m.groupby('y').size();S['runs']=x.groupby('y').runs_total.sum();S['wk']=x.groupby('y').wk.sum()
S['sixes']=x.groupby('y').is_six.sum();S['fours']=x.groupby('y').is_four.sum()
first=x[x.innings==1].groupby(['y','match_id']).runs_total.sum();S['first']=first.groupby('y').mean()
S['rpm']=S.runs/S.matches;S['wpm']=S.wk/S.matches
S['field']=m.assign(_field=m.toss_decision.eq('field')).groupby('y')['_field'].mean()*100
dec=m[m.winner.isin(ab)]
S['tosswin']=dec.assign(_tosswin=dec.toss_winner.eq(dec.winner)).groupby('y')['_tosswin'].mean()*100
T=pd.DataFrame(index=list(ab))
T['P']=pd.concat([m.team1,m.team2]).value_counts();T['W']=m.winner.value_counts();T['pct']=T.W/T.P*100
T['titles']=pd.Series(list(champ.values())).value_counts();T=T.fillna({'titles':0}).sort_values(['W','pct'],ascending=False)
bat=b.groupby('Batter').agg(r=('BatsmanRun','sum'),bf=('faced','sum'));bat['sr']=bat.r/bat.bf*100;bat=bat.sort_values('r',ascending=False)
bw=x[(x.wk==1)&~x.wicket_kind.isin(['run out','retired out','obstructing the field'])].groupby('bowler').size()
bo=b.groupby('Bowler').agg(c=('bowl','sum'),l=('legal','sum'));bo['w']=bw;bo['econ']=bo.c/bo.l*6;bo=bo.sort_values('w',ascending=False)
name={'KL Rahul':'KL Rahul','V Kohli':'Virat Kohli','Shubman Gill':'Shubman Gill','F du Plessis':'Faf du Plessis','RD Gaikwad':'Ruturaj Gaikwad','SA Yadav':'Suryakumar Yadav','SV Samson':'Sanju Samson','JC Buttler':'Jos Buttler','S Dhawan':'Shikhar Dhawan','B Sai Sudharsan':'Sai Sudharsan','YBK Jaiswal':'Yashasvi Jaiswal','HV Patel':'Harshal Patel','YS Chahal':'Yuzvendra Chahal','JJ Bumrah':'Jasprit Bumrah','Arshdeep Singh':'Arshdeep Singh','CV Varun':'Varun Chakravarthy','Rashid Khan':'Rashid Khan','K Rabada':'Kagiso Rabada','Mohammed Shami':'Mohammed Shami','TA Boult':'Trent Boult','RR Pant':'Rishabh Pant','N Pooran':'Nicholas Pooran'}
nm=lambda s:name.get(s,s)
def venue(v,c):
    v=v.split(',')[0]
    for k,n_ in [('Wankhede','Wankhede, Mumbai'),('Chidambaram','Chepauk, Chennai'),('Eden','Eden Gardens, Kolkata'),('Chinnaswamy','Chinnaswamy, Bengaluru'),('Narendra Modi','Narendra Modi, Ahmedabad'),('Sardar Patel','Narendra Modi, Ahmedabad'),('Dubai','Dubai International'),('Sheikh Zayed','Sheikh Zayed, Abu Dhabi'),('Zayed Cricket','Sheikh Zayed, Abu Dhabi'),('Sharjah','Sharjah'),('Arun Jaitley','Arun Jaitley, Delhi'),('Rajiv Gandhi','Rajiv Gandhi, Hyderabad'),('Sawai','Sawai Mansingh, Jaipur'),('DY Patil','DY Patil, Navi Mumbai'),('Brabourne','Brabourne, Mumbai'),('Maharashtra Cricket','MCA, Pune'),('Ekana','Ekana, Lucknow')]:
        if k in v: return n_
    return v
m['v']=[venue(a,c) for a,c in zip(m.venue,m.city)]
fi=first.reset_index().set_index('match_id').runs_total
V=m.assign(f=m.match_id.map(fi)).groupby('v').agg(n=('match_id','size'),f=('f','mean')).sort_values('n',ascending=False).head(6)


def rate(col):   # total runs per six legal balls
    return x.groupby(col).runs_total.sum()/b.groupby(col).legal.sum()*6
T["rr"]=rate("batting_team"); T["er"]=rate("bowling_team")
sb=x.groupby(["y","batter"]).runs_batter.sum()
sw=x[(x.wk==1)&~x.wicket_kind.isin(["run out","retired out","obstructing the field"])].groupby(["y","bowler"]).size()
rows=[]
for y_ in Y:
    g=m[m.y==y_]; cw=champ[y_]; P=((g.team1==cw)|(g.team2==cw)).sum(); w_=(g.winner==cw).sum()
    rows.append((y_,ab[cw],ab[runner[y_]],f"{w_}/{P}",f"{w_/P*100:.0f}%"))
field_pct=(m.toss_decision=="field").mean()*100
toss_win_pct=(dec.toss_winner==dec.winner).mean()*100

def export():
    out=ROOT/"Results"; out.mkdir(exist_ok=True)
    index_labels={"season_summary":"season","team_stats":"team","venues":"venue"}
    for name,df in {"season_summary":S,"team_stats":T,"top_batters":bat.head(20),"top_bowlers":bo.head(20),"venues":V}.items():
        df.to_csv(out/f"{name}.csv", index_label=index_labels.get(name))
    pd.DataFrame(rows,columns=["season","champion","runner_up","wins_played","win_pct"]).to_csv(out/"champions.csv",index=False)
    print(S.round(1).T,T.round(2),bat.head(6),bo.head(6),V,sep="\n\n")
    print(f"\nToss: field {field_pct:.1f}%, toss winner won {toss_win_pct:.1f}%")

if __name__=="__main__": export()
