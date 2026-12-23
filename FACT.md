# Fact sheet (excluded from DataHub sync)
All workers: 20.1% members in 1983 (17.717 million of 88.290 million employees), 10.0% in 2025 (14.665 of 146.661 million). Lowest year 2024, 9.9%.
Private sector: 16.8% (11.933 of 71.225 million, farm workers left out) to 5.9% (7.384 of 124.561 million, about 1 in 17). Private employees up 75% as published, 71% with farm workers in both years.
Government: 36.7% (5.735 of 15.618 million) to 32.9% (7.280 of 22.100 million); 2025: local 37.8%, state 29.6%, federal 27.2%. Government's share of union members 32.5% in 1983, 49.6% in 2025; of employees in 2025 15.1%.
Covered by a union contract in 2025: 16.486 million, 11.2%; 1.821 million of them not members.
Private rate for 1983 with farm workers, 16.5%: calculated here as (all minus public) members over (all minus public) employees, which treats every farm worker as private.
States 2025: Hawaii 24.8%, New York 21.3%, Alaska 18.1%; lowest South Dakota 2.3%, North Carolina 2.5%, South Carolina 2.7%, Arkansas 2.8%, then Utah 3.8%. Hawaii or New York is first in every year 2006-2025.
Change 2006 to 2025: Wisconsin -8.5 points (14.9% to 6.4%), Michigan -6.6 (19.6% to 13.0%), West Virginia -5.7; largest rise Vermont +2.1. Lower in 39 of the 50 states, unchanged in Maine, Massachusetts and Texas, higher in 8. District of Columbia also lower.
Hawaii 2022-2025: 21.9, 24.1, 26.5, 24.8.

From the footnotes in the API replies: "1983-99 estimates exclude agricultural workers; as a result, 1983-99 private and government estimates will not sum to total." and "Annual estimates for 2025 are 11-month averages that exclude October. Data for October 2025 were not collected due to the federal government shutdown."
Read only as search-engine excerpts, not on the page itself (bls.gov answers scripts with 403): the copyright sentence, the API terms, the 1994 comparability sentence (BLS release of 9 February 1995, FRASER copy), the exclusion of all self-employed people, incorporated or not. A 2008-9 BLS technical note also calls 2008 "not strictly comparable" with earlier years; not in the README.
API calls: 9 on 23 December 2026. Not fetched: states 2000-2005 (2 calls, `python3 scripts/fetch.py` asks for them when next run), and members by state as a number.
Overlap: datahub.io/core/trade-union-density has a yearly US figure among other countries, no sectors or states; us-major-strikes is about strikes.

```
python3 -c "
import csv
N={(r['sector'],int(r['year'])):r for r in csv.DictReader(open('data/union-membership.csv'))}
S={(r['state'],int(r['year'])):float(r['members_percent']) for r in csv.DictReader(open('data/union-membership-by-state.csv'))}
g=lambda s,y,k='members_percent':float(N[s,y][k]); M='members_thousands'; E='employed_thousands'
for s in ('all','private','public'): print(s,[(y,g(s,y),g(s,y,M),g(s,y,E)) for y in (1983,2025)])
print('levels of government 2025',{s:g(s,2025) for s in ('federal government','state government','local government')})
print('lowest three years, all',sorted((g('all',y),y) for y in range(1983,2026))[:3],'private workforce growth',round(g('private',2025,E)/g('private',1983,E),3))
print('government share of members',[round(100*g('public',y,M)/(g('public',y,M)+g('private',y,M)),1) for y in (1983,2025)],'of employees 2025',round(100*g('public',2025,E)/g('all',2025,E),1))
print('covered 2025',g('all',2025,'represented_thousands'),g('all',2025,'represented_percent'),'not members',g('all',2025,'represented_thousands')-g('all',2025,M))
farm=g('all',1983,E)-g('private',1983,E)-g('public',1983,E); fm=g('all',1983,M)-g('private',1983,M)-g('public',1983,M)
print('private 1983 with farm workers',round(100*(g('private',1983,M)+fm)/(g('private',1983,E)+farm),2),'growth',round(g('private',2025,E)/(g('private',1983,E)+farm),3))
st=sorted({s for s,_ in S}); r=sorted((S[s,2025],s) for s in st); print('states 2025, lowest',r[:5],'highest',r[-3:])
c=sorted((round(S[s,2025]-S[s,2006],1),s,S[s,2006],S[s,2025]) for s in st); print('change since 2006',c[:3],c[-1]); print('lower than 2006:',sum(x[0]<0 for x in c if x[1]!='District of Columbia'),'of 50 states; same:',[x[1] for x in c if x[0]==0])
print('Hawaii',[S['Hawaii',y] for y in range(2022,2026)])
"
```
