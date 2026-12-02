"""Select 059 scores plus refined 060 Twelve Days; add lexical stress metadata."""
import argparse,json
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('build059',type=Path);ap.add_argument('build060',type=Path);ap.add_argument('destination',type=Path);a=ap.parse_args();a.destination.mkdir(parents=True,exist_ok=False)
    weak=set('the a an of to and ye your you our my its it with for by at as on in us we their that shall has have is'.split())
    second=set('decay away before arise again report within appear until reboot behold'.split())
    for p in sorted(a.build059.glob('*.json')):
        if p.name=='INDEX.json':continue
        src=a.build060/p.name if p.name.startswith('06_') else p;d=json.loads(src.read_text())
        for ph in d['phrases']:
            if d['kind']!='vocal':continue
            line=[s for s in d['syllables'] if s['line']==ph['line']];i=0
            for w in ph['text'].split():
                acc='';group=[]
                while acc.lower()!=w.lower():sy=line[i];group.append(sy);acc+=sy['syllable'];i+=1
                for j,sy in enumerate(group):
                    sy['lexical_stress']=0 if w.lower() in weak else (1 if j==(1 if w.lower() in second else 0) else 0)
                    if w.lower()=='gentleram' and j==2:sy['lexical_stress']=2
                    if w.lower() in ['eleven','eleventh'] or (len(group)==3 and group[0]['syllable'].lower()=='e' and group[1]['syllable'].lower()=='lev'):sy['lexical_stress']=1 if j==1 else 0
                    sy['stress_review']='editorial lexical mark; 1 primary, 2 secondary, 0 weak; not proof of sung intelligibility'
        # Machine-independent provenance; file name, not a private absolute path.
        d['score_lineage']=('scores/build_060/' if p.name.startswith('06_') else 'scores/build_004/')+p.name
        d['production_role']='Chatling solo lead proposal' if d['kind']=='vocal' else 'Inspa bonus instrumental' if not p.name.startswith('11_') else 'Backing for frozen Chatling Voice017'
        with (a.destination/p.name).open('x') as f:json.dump(d,f,ensure_ascii=False,indent=2)
if __name__=='__main__':main()
