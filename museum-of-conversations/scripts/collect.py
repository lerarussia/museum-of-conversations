#!/usr/bin/env python3
"""Collect explicitly scoped ChatGPT export, current branch, user/assistant text only."""
import argparse, json, zipfile
from collections import Counter
from datetime import datetime, date
from pathlib import Path
from zoneinfo import ZoneInfo

def load(p):
    if zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:
            names=[n for n in z.namelist() if n.rsplit('/',1)[-1]=='conversations.json']
            if len(names)!=1: raise ValueError('Expected exactly one conversations.json in ZIP')
            return json.loads(z.read(names[0]))
    return json.loads(Path(p).read_text(encoding='utf-8'))

def current_branch(c):
    mapping=c.get('mapping') or {}; node=c.get('current_node'); chain=[]; seen=set()
    if not node or node not in mapping: return None
    while node:
        if node in seen or node not in mapping: return None
        seen.add(node); entry=mapping[node]; chain.append(entry.get('message')); node=entry.get('parent')
    return list(reversed(chain))

def text_content(m):
    content=m.get('content') or {}; parts=content.get('parts') or []
    return '\n'.join(p for p in parts if isinstance(p,str) and p.strip())

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('export'); p.add_argument('--start',required=True,type=date.fromisoformat); p.add_argument('--end',required=True,type=date.fromisoformat); p.add_argument('--timezone',required=True); p.add_argument('-o','--output',required=True)
    g=p.add_mutually_exclusive_group(required=True); g.add_argument('--ids-file'); g.add_argument('--project-id'); g.add_argument('--all-confirmed-scope',action='store_true'); a=p.parse_args()
    if a.start>a.end: p.error('start must precede end')
    tz=ZoneInfo(a.timezone); data=load(a.export)
    if not isinstance(data,list): p.error('Expected list of conversations')
    ids=set(Path(a.ids_file).read_text(encoding='utf-8').split()) if a.ids_file else set()
    if a.ids_file and not ids: p.error('Empty ID list')
    output=[]; counts=Counter(); months=Counter(); hours=Counter(); days=set(); skipped=0; undated=0; seen=set(); selected=set()
    for c in data:
        if not isinstance(c,dict): continue
        cid=c.get('conversation_id') or c.get('id'); metadata=c.get('metadata') or {}; project=c.get('project_id') or (metadata.get('project_id') if isinstance(metadata,dict) else None)
        if not (a.all_confirmed_scope or (a.ids_file and cid in ids) or (a.project_id and project==a.project_id)): continue
        if not cid or cid in seen: continue
        seen.add(cid); selected.add(cid); branch=current_branch(c)
        if branch is None: skipped+=1; continue
        messages=[]
        for m in branch:
            if not isinstance(m,dict): continue
            role=(m.get('author') or {}).get('role'); t=text_content(m)
            if role not in ('user','assistant') or not t: continue
            ts=m.get('create_time')
            if not isinstance(ts,(float,int)): undated+=1; continue
            try: dt=datetime.fromtimestamp(ts,tz)
            except (ValueError,OverflowError,OSError): undated+=1; continue
            if not a.start<=dt.date()<=a.end: continue
            messages.append({'id':m.get('id'),'role':role,'date':dt.isoformat(),'text':t}); counts[role]+=1
            if role=='user': months[dt.strftime('%Y-%m')]+=1; hours[str(dt.hour)]+=1; days.add(dt.date().isoformat())
        if messages: output.append({'id':cid,'title':c.get('title'),'messages':messages})
    if not selected: p.error('No conversations matched the explicit scope; check project metadata or ID manifest')
    result={'method':'Current branch, dated nonempty string parts only, inclusive local dates; counts limited to matched export','start':a.start.isoformat(),'end':a.end.isoformat(),'timezone':a.timezone,'matched_conversations':len(selected),'conversations_with_in_range_text':len(output),'skipped_unresolved_branch':skipped,'undated_text_messages_excluded':undated,'unmatched_requested_ids':sorted(ids-selected),'message_counts':dict(counts),'user_active_days':len(days),'user_messages_by_month':dict(sorted(months.items())),'user_messages_by_hour':dict(sorted(hours.items(),key=lambda x:int(x[0]))),'conversations':output}
    Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f"Matched {len(selected)} conversations; {len(output)} with in-range text. Unresolved branches: {skipped}. Output contains private text; keep local.")
if __name__=='__main__': main()
