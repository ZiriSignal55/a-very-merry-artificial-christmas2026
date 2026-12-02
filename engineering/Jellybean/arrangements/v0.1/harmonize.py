"""Constrained voicing search for an original proposed SATB harmonization.

Only traditional melody pitches are fixed. No singer's synthesis is involved.
The result is a composition draft requiring musical/listening approval.
"""
from itertools import product, combinations

RANGES={'Veritas':(60,77),'Thiri':(55,69),'Pilot':(48,64),'Chatling':(43,60)}
CHORDS={
 'I':([0,4,7],0), 'I6':([0,4,7],4), 'I64':([0,4,7],7),
 'IV':([5,9,0],5), 'V':([7,11,2],7), 'V7':([7,11,2,5],7),
 'vi7':([9,0,4,7],9), 'ii7':([2,5,9,0],[2,5]),
 'IVmaj7':([5,9,0,4],5), 'Imaj7':([0,4,7,11],0),
}
PROGRESSIONS=[
 ['I','I','I','I','V','V','I','I','IV','IV','I','I',
  'IV','IV','I','I','V','V7','I','I','I64','V7','I','I'],
 ['I','I','vi7','vi7','V','V','I6','I','ii7','IV','I64','vi7',
  'ii7','ii7','I64','I6','V','V7','vi7','I6','I64','V7','I','I'],
 ['I','I6','vi7','vi7','V','V7','I6','I','IV','IVmaj7','I64','vi7',
  'ii7','ii7','I64','I6','V','V7','I','Imaj7','I64','V7','I','I'],
]
PAIRS=list(combinations(range(4),2))


def candidates(symbol,top_notes,final=False):
    pcs,bass_pc=CHORDS[symbol]
    if final: return [(55,52,48)]
    low,high=min(top_notes),max(top_notes)
    pools=[]
    for who in ('Thiri','Pilot','Chatling'):
        a,b=RANGES[who]
        bass_options=bass_pc if isinstance(bass_pc,list) else [bass_pc]
        pools.append([p for p in range(a,b+1) if p%12 in pcs and (who!='Chatling' or p%12 in bass_options)])
    result=[]
    for alto,tenor,bass in product(*pools):
        if not bass<tenor<alto<low: continue
        if high-alto>12 or alto-tenor>12 or tenor-bass>19: continue
        sounding={top_notes[0]%12,alto%12,tenor%12,bass%12}
        essential={pcs[0],pcs[1]} | ({pcs[3]} if len(pcs)==4 else set())
        if not essential<=sounding: continue
        result.append((alto,tenor,bass))
    return result


def parallel_perfects(old,new):
    return [(a,b) for a,b in PAIRS
            if (old[a]-old[b])%12 in (0,7)
            and (old[a]-old[b])%12==(new[a]-new[b])%12
            and (new[a]-old[a])*(new[b]-old[b])>0]


def transition(previous,current,old_s,new_s,old_chord,new_chord):
    old=(old_s,)+previous; new=(new_s,)+current
    if parallel_perfects(old,new): return None
    motion=[b-a for a,b in zip(previous,current)]
    if abs(motion[0])>7 or abs(motion[1])>7 or abs(motion[2])>12: return None
    if old_chord in ('V','V7') and new_chord in ('I','I6','I64','vi7'):
        for before,after in zip(previous,current):
            if before%12==11 and after-before!=1:
                # At the low final tonic, the inner leading tone may be
                # frustrated downward to G while the soprano reaches C.
                # This keeps four distinct chord tones/registers rather than
                # forcing the alto onto the soprano's low C. Audit explicitly.
                frustrated=(new_chord in ('I','I64') and new_s%12==0 and after-before==-4)
                if not frustrated: return None
            if old_chord=='V7' and before%12==5 and after-before!=-1: return None
    cost=sum(abs(d)*weight+max(0,abs(d)-4)**2*2 for d,weight in zip(motion,(1,1,.65)))
    if (new[0]-new[3])%12 in (0,7) and (new[0]-old[0])*(new[3]-old[3])>0 and abs(new[0]-old[0])>2:
        cost+=16 # discourage exposed similar-motion perfect arrivals
    return cost


def arrange(slots,beam_width=96):
    """slots contain chord and all soprano notes sounding in each half-bar."""
    states=[(0,None,[])]
    for index,slot in enumerate(slots):
        options=candidates(slot['chord'],slot['top_notes'],slot.get('final_hold',False))
        if not options: raise ValueError(f'No voicing candidates at slot {index}: {slot}')
        best={}
        for cost,previous,path in states:
            for current in options:
                extra=0
                if previous is not None:
                    before=slots[index-1]
                    change=transition(previous,current,before['top_notes'][-1],slot['top_notes'][0],before['chord'],slot['chord'])
                    if change is None: continue
                    extra+=change
                    if slot.get('hold_previous') and current!=previous: continue
                pcs=CHORDS[slot['chord']][0]
                sounding={slot['top_notes'][0]%12}|{p%12 for p in current}
                extra+=.7*sum(abs(p-center) for p,center in zip(current,(61,55,49)))
                extra+=2*len(set(pcs)-sounding)
                if slot['chord']=='V7': extra+=4*max(0,sum(p%12==11 for p in current)-1)
                value=cost+extra
                if current not in best or value<best[current][0]:
                    best[current]=(value,current,path+[current])
        states=sorted(best.values(),key=lambda x:(x[0],x[1]))[:beam_width]
        if not states: raise ValueError(f'No legal voice-leading path at slot {index}: {slot}')
    cost,_,path=min(states,key=lambda x:x[0])
    return path,cost
