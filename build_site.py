#!/usr/bin/env python3
"""Refresh the static page from content.json without changing the layout."""
from pathlib import Path
from bs4 import BeautifulSoup
import json
import re
root=Path(__file__).parent
info=json.loads((root/'content.json').read_text(encoding='utf-8'))
soup=BeautifulSoup((root/'index.html').read_text(encoding='utf-8'),'html.parser')
for ch in info['chapters']:
    section=soup.select_one('[data-screen="'+ch['id']+'"]')
    if not section: raise ValueError('Missing chapter '+ch['id'])
    section.select_one('.chapter-hero p').string=ch['introduction']
    section.select_one('.story-card > p').string=ch['discovery']
    tasks={t['id']:t for t in ch['tasks']}
    for block in section.select('.challenge'):
        task=tasks[block['data-task']]
        if task['kind']!=block['data-kind']: raise ValueError('Task type mismatch '+task['id'])
        block.select_one('h4').string=task['question']
        block.select_one('.hint').string=task['hint']
        block.select_one('.explanation').string=task['explanation']
        if task['kind'] in ('single','multi'):
            options=block.select('.choice')
            if len(options)!=len(task['options']): raise ValueError('Option count changed '+task['id'])
            for i,(el,item) in enumerate(zip(options,task['options'])):
                caption=el.select_one('.letter')
                for node in list(el.contents):
                    if node is not caption: node.extract()
                el.append(item['label'])
                if task['kind']=='single':el['data-correct']='true' if item['correct'] else 'false'
            if task['kind']=='multi':
                block.select_one('.multi-choices')['data-answer']=','.join(str(i) for i,x in enumerate(task['options']) if x['correct'])
        elif task['kind']=='match':
            pair_dict={str(item['key']):item for item in task['pairs']}
            for el in block.select('.pair-option'):
                el.string=pair_dict[el['data-key']][el['data-side']]
        elif task['kind']=='order':
            steps={str(item['position']):item['label'] for item in task['steps']}
            for el in block.select('.order-item'):
                num=el.select_one('.order-number')
                for node in list(el.contents):
                    if node is not num:node.extract()
                el.append(steps[el['data-step']])
html=re.sub(r'(?is)^(?:\s*<!doctype\s+html\s*>\s*)+', '<!doctype html>\n', str(soup))
(root/'index.html').write_text(html,encoding='utf-8')
print('Updated index.html from content.json: '+str(len(info['chapters']))+' sections')
