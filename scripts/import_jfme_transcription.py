#!/usr/bin/env python3
"""Extract the unchanged JFME article body, typography, four figures and four tables.
Requires PyMuPDF only for this optional import; normal catalogue builds do not need it.
"""
import fitz
import html
import re
import hashlib
from collections import Counter
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
PDF=ROOT/'sources/jfme/vol14i1p126-147.pdf'
TARGET=ROOT/'corpus/text/open-finance.html'
FIGURES=ROOT/'figures/open-finance'
EXPECTED='95d63863bafeca6eb731366c723b80e42cf32b5b1a8510b6f8713d8dac78358b'

def line_text(line):
    return ''.join(s['text'] for s in line['spans'])
def glyphs(s):
    return Counter(c for c in s if not c.isspace())
def inline(line):
    spans=line['spans']
    size=max((s['size'] for s in spans if s['text'].strip()),default=11)
    base=max((s for s in spans if s['text'].strip()),key=lambda s:s['size'],default={'origin':(0,0)})['origin'][1]
    chunks=[]
    nonempty=[i for i,s in enumerate(spans) if s['text'].strip()]
    if not nonempty:return ''
    for i,s in enumerate(spans):
        if i<nonempty[0] or i>nonempty[-1]:continue
        v=s['text']
        if i==nonempty[0]:v=v.lstrip()
        if i==nonempty[-1]:v=v.rstrip()
        if not v: continue
        t=html.escape(v,quote=False)
        if v.strip():
            if s['flags']&2: t='<em>'+t+'</em>'
            if s['flags']&16: t='<strong>'+t+'</strong>'
            if s['flags']&1: t='<sup>'+t+'</sup>'
            elif s['size']<size*.8 and s['origin'][1]>base+.45: t='<sub>'+t+'</sub>'
        chunks.append(t)
    return ''.join(chunks).strip()
def join_lines(lines):
    out=''
    prev=''
    for line in lines:
        txt=line_text(line).strip()
        if not txt: continue
        x=inline(line)
        if out: out+=('' if prev.endswith('-') else ' ')
        out+=x
        prev=txt
    return out.strip()
def block_text(lines):
    return ' '.join(line_text(l).strip() for l in lines).strip()
def within(line,rect):
    r=fitz.Rect(line['bbox'])
    return rect.contains((r.x0+r.width/2,r.y0+r.height/2))
def lines_from_clip(page,rect):
    d=page.get_text('dict',clip=fitz.Rect(rect))
    return [l for b in d['blocks'] if b['type']==0 for l in b['lines'] if line_text(l).strip()]
def table_html(page,t,n):
    out=[f'<div class="table-wrap"><table id="jfme-table-{n}"><thead>']
    for idx,row in enumerate(t.rows):
        if idx==1:out.extend(['</thead>','<tbody>'])
        tag='th' if idx==0 else 'td'
        out.append('<tr>')
        for cell in row.cells:
            assert cell is not None
            lines=lines_from_clip(page,cell)
            # Source mathematical subscripts are in the same line at a different baseline.
            out.append(f'<{tag}>'+join_lines(lines)+f'</{tag}>')
        out.append('</tr>')
    out.extend(['</tbody></table></div>'])
    return '\n'.join(out)
class Plain(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.data=[]
    def handle_data(self,d):self.data.append(d)
    def handle_starttag(self,tag,attrs):
        if tag=='li':
            v=dict(attrs).get('value')
            if v:self.data.append(v+'.')
def plain(s):
    p=Plain();p.feed(s);return ''.join(p.data)
def link_urls(s):
    # The URL is the final printed element of each reference; retain its
    # typography, while joining typesetting whitespace in the destination.
    from urllib.parse import quote
    m=re.search(r'https?://[^<>]+$',s)
    if not m:return s
    displayed=m.group(0)
    target=quote(re.sub(r'\s+','',html.unescape(displayed)),safe=":/?#[]@!$&'()*+,;=%")
    return s[:m.start()]+'<a href="'+html.escape(target,quote=True)+'">'+displayed+'</a>'

def run():
    assert hashlib.sha256(PDF.read_bytes()).hexdigest()==EXPECTED
    doc=fitz.open(PDF)
    assert len(doc)==22
    FIGURES.mkdir(parents=True,exist_ok=True)
    out=['<div class="jfme-fulltext">']
    expected=Counter()
    ref_lines=[]; references=False; ref_number=0
    table_count=fig_count=0; formula_labels=[]
    table_pages={6,9,14,16}
    def finish_ref():
        nonlocal ref_lines,ref_number
        if not ref_lines:return
        s=join_lines(ref_lines)
        match=re.match(r'(\d+)\.\s*',s)
        assert match,(ref_number,s[:100])
        num=int(match.group(1)); assert num==ref_number+1,(num,ref_number)
        ref_number=num
        out.append(f'<li id="jfme-ref-{num}" value="{num}">'+link_urls(s[match.end():])+'</li>')
        ref_lines=[]
    for n in range(1,len(doc)):
        p=doc[n]; page_num=n+126
        blocks=p.get_text('dict')['blocks']
        ts=p.find_tables().tables if n in table_pages else []
        assert len(ts)==(1 if n in table_pages else 0)
        tr=fitz.Rect(ts[0].bbox) if ts else None
        events=[]
        for b in blocks:
            if b['type']==1:
                if b['bbox'][1]>740:continue
                events.append((b['bbox'][1],1,b));continue
            lines=[l for l in b['lines'] if line_text(l).strip() and l['bbox'][1]<740]
            for l in lines:expected.update(glyphs(line_text(l)))
            if tr:
                lines=[l for l in lines if not within(l,tr)]
            if lines:events.append((min(l['bbox'][1] for l in lines),0,lines))
        if ts:events.append((tr.y0,2,ts[0]))
        events.sort(key=lambda e:(e[0], e[1]))
        if not references:out.append(f'<span id="jfme-page-{page_num}"></span>')
        for y,kind,obj in events:
            if kind==2:
                table_count+=1;out.append(table_html(p,obj,table_count));continue
            if kind==1:
                fig_count+=1
                ext=obj['ext']; name=f'figure-{fig_count}.{ext}'
                (FIGURES/name).write_bytes(obj['image'])
                out.append(f'<figure class="figure-box"><img class="paper-figure-image" src="figures/open-finance/{name}" alt="Figure {fig_count}"></figure>')
                continue
            lines=obj
            txt=block_text(lines)
            if txt=='References':
                out.append('<h2 id="jfme-references">References</h2>\n<ol class="ref-list">')
                references=True
                continue
            if references:
                if txt.startswith('©'):
                    finish_ref();out.append('</ol>');references=False
                    out.append('<p>'+join_lines(lines)+'</p>')
                    continue
                for l in lines:
                    m=re.match(r'^\s*(\d+)\.\s+',line_text(l))
                    if m and int(m.group(1))==ref_number+(2 if ref_lines else 1):
                        finish_ref()
                    ref_lines.append(l)
                continue
            spans=[s for l in lines for s in l['spans'] if s['text'].strip()]
            bold=bool(spans) and all(s['flags']&16 for s in spans)
            contents=join_lines(lines)
            if re.match(r'^(Table|Figure) \d+:',txt):
                out.append('<p class="table-caption">'+contents+'</p>')
            elif txt.startswith('Source:'):
                out.append('<p class="table-caption">'+contents+'</p>')
            elif bold and len(txt)<150:
                tag='h2' if max(s['size'] for s in spans)>11.5 else 'h3'
                out.append(f'<{tag}>'+html.escape(txt,quote=False)+f'</{tag}>')
            elif min(l['bbox'][0] for l in lines)>145 and (re.search(r'\([1-6]\)\s*$',txt) or (n==8 and y>685)):
                labels=re.findall(r'\(([1-6])\)\s*$',txt)
                formula_labels.extend(labels)
                out.append('<div class="formula">'+contents+'</div>')
            else:
                out.append('<p>'+contents+'</p>')
    if references:
        finish_ref();out.append('</ol>')
    out.append('</div>')
    rendered='\n'.join(out)+'\n'
    rendered=re.sub(
        r'<div class="formula">([^\n]*)</div>\n<div class="formula">\(3\)</div>\n<div class="formula">([^\n]*)</div>',
        r'<div class="formula">\1<br>\2 (3)</div>',
        rendered,count=1)
    # Rejoin only known continuation paragraphs where the PDF page split
    # interrupts a sentence. Preserve page anchors without a paragraph break.
    rendered=re.sub(r'</p>\n(<span id="jfme-page-\d+"></span>)\n<p>([a-z])',r' \1\2',rendered)

    actual=glyphs(plain(rendered))
    missing=expected-actual;extra=actual-expected
    print('Figures:',fig_count,'tables:',table_count,'reference entries:',ref_number,'formula labels:',formula_labels)
    print('Missing glyphs:',sum(missing.values()),missing,'extra:',sum(extra.values()),extra)
    assert fig_count==4 and table_count==4 and ref_number==75 and formula_labels==list('123456')
    assert not missing and not extra
    TARGET.write_text(rendered,encoding='utf-8')
    print('Verified retained glyphs:',sum(expected.values()),'output SHA-256:',hashlib.sha256(rendered.encode()).hexdigest())
if __name__=='__main__':run()
