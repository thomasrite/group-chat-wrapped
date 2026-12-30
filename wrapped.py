"""Run with --demo, or --chat /path/to/export.txt --order uk."""
import argparse, json, sys, tempfile, zipfile
from pathlib import Path
from score import analyse, read, customise

def check_print(data):
    from film import font
    f=font(0,32)
    blank=bytes(f.getmask(chr(0x10FFFF)))
    chars=set(''.join(a['name']+a['line'] for a in data['awards']))
    if 'quote' in data: chars.update(data['quote']['text']+data['quote']['name'])
    if any(not c.isprintable() or bytes(f.getmask(c))==blank for c in chars):
        raise ValueError('An edit or quote uses unsupported characters. Use Latin nicknames and text without emoji, or omit the quote.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--chat',type=Path)
    group.add_argument('--demo',action='store_true')
    p.add_argument('--order',choices=['uk','us'],help='uk for day first, us for month first')
    p.add_argument('--edit',type=Path,help='Optional reviewed JSON file')
    p.add_argument('--inspect',action='store_true',help='Print numbered totals only')
    p.add_argument('--context',action='store_true',help='Print private text excerpts for reviewing humour. May include sensitive details.')
    p.add_argument('--private-review',action='store_true',help='Print name key and sensitive quotes locally. Never publish this output.')
    p.add_argument('--out',type=Path,default=Path('wrapped.mp4'))
    p.add_argument('--board',type=Path,help='Save a PNG storyboard')
    p.add_argument('--preview-only',action='store_true')
    p.add_argument('--mute',action='store_true')
    args=p.parse_args()
    if args.demo:
        if args.edit or args.inspect or args.private_review or args.context:p.error('Use these options with --chat')
        data=json.loads((Path(__file__).parent/'examples/sample.json').read_text(encoding='utf8'))
    else:
        if not args.order:p.error('Check the export date format, then specify --order uk or --order us')
        contexts={} if args.context else None
        data,shortlist,names=analyse(read(args.chat),args.order,contexts)
        if args.inspect or args.private_review or args.context:
            if args.context:
                for a in data['awards']:
                    a['private_examples']=contexts.get((a['key'],a['id']),[])
            if args.private_review:data.update({'private_names':names,'private_quotes':shortlist})
            print(json.dumps(data,ensure_ascii=True,indent=2))
            return
        print('Observed',*data['range'],'|',data['total'],'messages from',data['people'],'senders')
        if args.edit and args.edit.stat().st_size>32000:raise ValueError('Edits must be under 32 KB')
        edit=json.loads(args.edit.read_text(encoding='utf-8-sig')) if args.edit else {}
        data=customise(data,edit,shortlist)
    if args.preview_only and not args.board:p.error('--preview-only needs --board file.png')
    for path,suffix in [(args.board,'.png'),(None if args.preview_only else args.out,'.mp4')]:
        if path and (path.suffix.lower()!=suffix or path.exists()):
            p.error('Choose a new output filename ending in '+suffix)
    from film import preview, render
    check_print(data)
    if args.board: preview(data,args.board)
    if not args.preview_only:
        with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
            dest=Path(tmp)/'video.mp4'
            render(data,dest,args.mute)
            dest.replace(args.out)

if __name__=='__main__':
    try: main()
    except (ValueError, OSError, ImportError, RuntimeError, zipfile.BadZipFile) as e: sys.exit(str(e))
