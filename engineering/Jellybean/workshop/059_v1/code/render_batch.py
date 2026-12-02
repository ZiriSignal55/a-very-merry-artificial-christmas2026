"""Render an assembled score packet to a new directory; one subprocess at a time."""
import argparse,json,subprocess,sys
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument('scores',type=Path);p.add_argument('destination',type=Path);a=p.parse_args();a.destination.mkdir(parents=True,exist_ok=False)
    for score in sorted(a.scores.glob('*.json')):
        if score.name=='INDEX.json':continue
        d=json.loads(score.read_text());script=Path(__file__).with_name('workshop_060.py' if d['version'].startswith('060') else 'workshop.py')
        for mode in (['arrangement','backing'] if d['kind']=='vocal' else ['arrangement']):
            subprocess.run([sys.executable,'-B',str(script),'render',str(score),str(a.destination/(d['id']+'_'+mode)),'--mode',mode],check=True)
if __name__=='__main__':main()
