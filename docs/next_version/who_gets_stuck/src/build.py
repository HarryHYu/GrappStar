"""Builds cases.csv, CASES.md and judges.html from one list. Run: python3 build.py"""
import csv, collections, html, pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent
NS = "not stated"
F = ["no","who","when","mass_kg","mass_group","ground","ground_group","what_happened","cost","how_free","freed_group","told_by","place_in_source","link"]
SAND,MUD,SNOW,SEA,WATER,PLANT,HARD,UNK = "loose soil","mud or soft wet soil","snow or ice","soft sea floor","under water in a field or mine","forest plants and logs","hard things: rubble, rails, pipes, gratings","not stated"
OWN,PEOPLE,ROBOT,SPECIAL,NEVER,QU = "own drive","people at the machine","another robot","special equipment or digging","never, machine lost","source does not say"
A,B = "A: written by the team or owner","B: operator, helper, witness or official quoted by others"
M = {"S":"under 10","M":"10 to 60","L":"over 60 to 100","X":"over 100","N":NS}
C = [
("Polar research robot at a camp on the Greenland ice","July 2011","81 (from another paper, link 2)","L","deep snow",SNOW,
 "Stopped about 500 m from camp and dug itself in","a snowmobile trip with a group of students","a student steered it by laptop while the group followed; tyre pressure was lowered afterwards",PEOPLE,A,"post 'Days 4-5', paragraph Day 5","http://yetibot.blogspot.com/","https://norlab.ulaval.ca/pdf/Baril2022.pdf"),
("German space agency, small Moon test rover on the volcano Etna","June or July 2022","about 40","M","loose volcanic soil, steep crater wall",SAND,
 "On the way up the rope was slack for some seconds; the wheels dug in","the first try at the crater","a person freed the wheels and pushed it onto firmer gravel. Its own 4 kg winch had not been enough (tested to 500 N; how hard it pulled is not said)",PEOPLE,A,"PDF pages 10 to 11 (event), 3 (mass)","https://elib.dlr.de/204330/1/20240517_paper_winch_experiment_ELIB_copyright.pdf"),
("Canadian university, large four wheel research robot","paper of 2025","470","X","mixed sand and dirt, turned loose by its own wheels",SAND,
 "Turning on the spot dug the wheels in until the belly carried part of the weight","one stop in a test of 300 steps","the next straight drive command",OWN,A,"PDF page 16 (event), 1 (mass)","https://arxiv.org/pdf/2506.16593"),
("Ukrainian 33rd Mechanized Brigade, supply robot on tracks","March 2026",NS,"N","mud",MUD,
 "Bogged down; the crew moved it two metres at a time while cleaning it","soldiers must walk several kilometres under drone attack in such cases","soldiers cleaned the mud away",PEOPLE,B,"operator quoted beside the photos of 4 March 2026","https://frontliner.ua/en/supply-shortages-and-drone-threats-how-the-33rd-mechanized-brigades-unmanned-ground-vehicle-crew-operates/"),
("Ukrainian 3rd Assault Brigade, supply robot on tracks","reported December 2025",NS,"N","black mud road; what held it was not clear on the screen",MUD,
 "Tracks spun and threw mud","a short delay","the operators drove it out",OWN,B,"reporter in the control room, paragraph 'gets stuck on something'","https://www.kyivpost.com/post/65742"),
("Ukrainian 71st Airmobile Brigade, ground robot","reported 25 November 2026",NS,"N","muddy puddle",MUD,
 "Stuck near the border","two passing cyclists and one soldier","pulled out by hand with a rope",PEOPLE,B,"first paragraphs, statement and film of the brigade","https://euromaidanpress.com/2026/11/25/ukrainian-combat-robot-gets-stuck-in-mud-near-russian-border-two-locals-on-bikes-stop-grab-rope-and-haul-it-back-to-work/"),
("Ukrainian unit, supply robot with ammunition on tracks","reported August 2026",NS,"N","a trench; soil not said",UNK,
 "Stuck at night; sending people was judged too dangerous","a second robot and its crew","second robot pulled it out with a rope",ROBOT,B,"first five paragraphs, planning officer quoted","https://www.aljazeera.com/news/2026/8/10/like-the-movies-how-ukraines-ground-robots-are-changing-rules-of-war"),
("Archaeologists in Mexico, tunnel robot under a temple","reported April 2013","35 (77 pounds)","M","mud 20 to 30 cm deep",MUD,
 "Tyres got stuck in the mud of the tunnel",NS,NS,QU,B,"paragraph 'exploring the ruins was a tough job'","https://www.huffpost.com/entry/robot-teotihuacan-temple-archaeology_n_3155757"),
("Private owner of a yard robot on tracks (mower)","May to July 2025","104 with mower, 61 without (link 2)","X","loose loamy soil, hills",SAND,
 "Belly touches, then the tracks dig in; 'at least once per day'","the owner runs out each time","lifted out by hand; after an update sometimes driven out",PEOPLE,A,"posts 1, 8 and 20","https://forum.yarbo.com/t/clearance-issues-self-recovery-unstuck-mechanism/1895","https://www.consumerreports.org/home-garden/yarbo-modular-robot-review-a1192484202/"),
("Chinese researchers, small model of an orchard robot","paper of July 2025","1.5","S","orchard soil with about 35 % water",MUD,
 "In some trials the wheels sank into the mud","speed fell to 0.38 m/s",NS,QU,A,"section 3.1.3, group G5","https://www.mdpi.com/2075-1702/13/7/572"),
("Japanese researchers, small weeding robot for rice fields","paper of 2026","3.45","S","flooded rice field, rode up on a ridge under water",WATER,
 "Could not go forward or back; driving on made it worse",NS,NS,QU,A,"section 2.1 and Fig. 1","https://www.fujipress.jp/jrm/rb/robot003800020439/?full=1"),
("British university, four legged robot in a wood","paper of June 2026","about 15 (maker, link 2)","M","vines, logs, some soft and wet soil",PLANT,
 "69 stops in about 1.7 km","an operator beside it all the time","backed out by remote control, or lifted by the operator; some runs ended",PEOPLE,A,"PDF page 1 (number), 4 to 5 (levels of help)","https://arxiv.org/pdf/2606.19675","https://www.unitree.com/go2"),
("Delivery robot in Tallinn, seen by police","December 2021",NS,"N","snow at a street crossing",SNOW,
 "Could not go forward or back","a police patrol stopped the traffic","worked itself free as the officer got out",OWN,B,"police post quoted in paragraph 2","https://estonianworld.com/?p=57148"),
("Delivery robot in Cambridge, England","reported 19 December 2022",NS,"N","icy kerb",SNOW,
 "Wheels were spinning","one passer-by","helped on by the passer-by",PEOPLE,B,"radio text, helper's post quoted","https://www.wlrn.org/2022-12-19/icy-weather-in-cambridge-england-interferes-with-delivery-robots-path"),
("German polar institute, sea floor crawler at 2,435 m","January to August 2017",NS,"N","soft sea floor",SEA,
 "A track broke; it dug itself deeper for weeks","the second half of the mission in one spot; a ship to fetch it","dropped its ballast, floated up, lifted by crane",SPECIAL,A,"press text of the institute, paragraphs 1, 2 and 'Because of the broken tread'","https://phys.org/news/2017-09-awi-underwater-robot-tramper-successfully.html"),
("Mine rescue team, crawler at Crandall Canyon, USA","August 2007",NS,"N","borehole that had shifted",HARD,
 "Could not come back up the hole","the robot, US$35,000","never; a 400 pound chisel did not free it",NEVER,B,"paragraph 'permanently trapped 52 feet below the surface'","https://www.scientificamerican.com/article/robot-assisted-rescuers-s/"),
("Rescue robot team, World Trade Center","17 September 2001",NS,"N","steel bars in rubble",HARD,
 "Caught in a hollow; a fire kept people away","the robot; a new one was built from spare parts","never; the rope broke",NEVER,A,"paragraph 'On September 17'","https://www.fireengineering.com/firefighting/the-use-of-robots-as-a-search-tool/"),
("Japanese universities, reactor robot, Fukushima unit 2","20 October 2011","about 50 as changed for the job","M","pipes in a building",HARD,
 "Its cable caught on pipes and jammed in the reel","the robot; 138 minutes of mission were done","not fetched when the paper was written",NEVER,A,"PDF page 29, section 7.5 and following page","QUINCE"),
("Power company, shape changing robot, Fukushima unit 1","April 2015",NS,"N","gap at a floor grating (thought by the company)",HARD,
 "Stopped after about 5 hours","the robot","never, left inside",NEVER,B,"paragraphs 1 and 4","https://spectrum.ieee.org/robot-stranded-inside-fukushima-nuclear-reactor"),
("Power company, small robot, Fukushima unit 2","16 February 2017","about 5","S","rail with deposits inside the reactor vessel",HARD,
 "One track jammed 3 m before the goal","the robot; the goal was not reached","never, cable cut off and left",NEVER,B,"paragraph 'one of its crawler belts became stuck'","https://world-nuclear-news.org/Articles/Robot-surveys-Fukushima-Daiichi-containment-vessel"),
("County worker's sewer crawler, Colorado","published February 2024",NS,"N","storm water pipe",HARD,
 "Tipped over at the step between two pipes","a second firm with a second crawler","buried manhole found and dug open",SPECIAL,B,"paragraphs 'flipped over' and 'dig down'","https://www.gp-radar.com/article/how-gprs-locates-stranded-sewer-crawler-for-colorado-neighborhood"),
("Czech university team in a robot contest, wheeled robot","February 2020","75 (another paper, link 2)","L","beam on the floor of a power station",HARD,
 "Belly on the beam, wheels free","the helper robot lost its map and got lost","a tracked robot bumped it off",ROBOT,A,"PDF page 36","https://arxiv.org/pdf/2110.05911","https://arxiv.org/pdf/2506.16593"),
("Same Czech team, tracked robot in a mine","August 2019",NS,"N","small water hole it could not sense",WATER,
 "Stuck in the water",NS,NS,QU,A,"PDF page 34; date in link 2","https://arxiv.org/pdf/2110.05911","https://arxiv.org/pdf/2302.13230"),
("Winning team of a robot contest, four legged robot","September 2021","55","M","railway track",HARD,
 "A foot got caught, the motors drew too much current","the robot shut down",NS,QU,A,"PDF page 37","https://arxiv.org/pdf/2207.04914"),
("Australian research agency, tracked robot in the same contest","23 September 2021","90 (light version)","L","rail of a mine track",HARD,
 "Lost its track on an unsafe turn","out for the rest of a 60 minute run, after 28 minutes",NS,QU,A,"PDF page 43","https://arxiv.org/pdf/2302.13230"),
]
QURL = open(pathlib.Path(__file__).with_name("quince_url.txt")).read().strip()
rows=[]
for i,c in enumerate(C,1):
    who,when,mass,mg,gr,gg,wh,cost,free,fg,told,place,*links=c
    links=[QURL if l=="QUINCE" else l for l in links]
    rows.append(dict(zip(F,[i,who,when,mass,M[mg],gr,gg,wh,cost,free,fg,told,place," ; ".join(links)])))
assert len(rows)==25
with open(OUT/"cases.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,F); w.writeheader(); w.writerows(rows)
def count(k): return collections.Counter(r[k] for r in rows)
def table(k,order,head):
    n=count(k); assert set(n)<=set(order),set(n)-set(order)
    return f"| {head} | Cases of 25 |\n|---|---|\n"+"".join(f"| {o} | {n[o]} |\n" for o in order if n[o])
G=table("ground_group",[HARD,MUD,SAND,SNOW,WATER,SEA,PLANT,UNK],"Ground")
W=table("mass_group",[M[k] for k in "SMLXN"],"Mass in kg")
H=table("freed_group",[PEOPLE,OWN,ROBOT,SPECIAL,NEVER,QU],"How it got free")
T=table("told_by",[A,B],"Who tells it")
cases="| | Who | When | Mass, kg | Ground | What happened | What it cost | How it got free | Told by | Place in the source |\n|---|---|---|---|---|---|---|---|---|---|\n"
for r in rows:
    l=r["link"].split(" ; "); L=f"[{r['place_in_source']}]({l[0]})"+(f", [link 2]({l[1]})" if len(l)>1 else "")
    cases+=f"| {r['no']} | {r['who']} | {r['when']} | {r['mass_kg']} | {r['ground']} | {r['what_happened']} | {r['cost']} | {r['how_free']} | {r['told_by'][0]} | {L} |\n"
t=(pathlib.Path(__file__).with_name("CASES.tpl.md")).read_text()
for k,v in dict(GROUND=G,MASS=W,FREED=H,TOLD=T,CASES=cases).items(): t=t.replace("{{"+k+"}}",v)
assert "{{" not in t
(OUT/"CASES.md").write_text(t)
for k in ("ground_group","mass_group","freed_group","told_by"): print(k,dict(count(k)))

short={HARD:"Rails, pipes, rubble, gratings",MUD:"Mud or soft wet soil",SAND:"Loose soil (our ground)",SNOW:"Snow or ice",WATER:"Under water in a field or mine",SEA:"Soft sea floor",PLANT:"Forest plants and logs",UNK:"Ground not told"}
n=count("ground_group"); bars="".join(f'<div class="r{" o" if k==SAND else ""}"><span>{v}</span><i style="width:{n[k]*10}mm"></i>{n[k]}</div>' for k,v in short.items())
assert sum(n[k] for k in short)==25
page_html=pathlib.Path(__file__).with_name("judges.html").read_text().replace("<!--BARS-->",bars)
(OUT/"src"/"judges_full.tmp.html").write_text(page_html)
# then: node print.js
