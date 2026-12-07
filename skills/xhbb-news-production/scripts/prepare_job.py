"""Create one dated production folder with all media and deliverables together."""
import argparse,json,re
from datetime import datetime,timezone,timedelta,date
from pathlib import Path

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--topic',required=True)
 ap.add_argument('--root',type=Path,required=True)
 ap.add_argument('--date',help='Production date YYYY-MM-DD; defaults to Asia/Shanghai today')
 args=ap.parse_args()
 if not args.topic.strip():ap.error('topic must not be empty')
 now=datetime.now(timezone(timedelta(hours=8)))
 day=date.fromisoformat(args.date) if args.date else now.date()
 stem=day.strftime('%y%m%d');args.root.mkdir(parents=True,exist_ok=True)
 index=1
 while True:
  target=args.root/(stem if index==1 else f'{stem}-{index}')
  try:target.mkdir(exist_ok=False);break
  except FileExistsError:index+=1
 # Media, generated audio, final MP4 and PSD are directly in target. These
 # subfolders hold only supporting records and the native editor structure.
 for name in ['source','edit']:(target/name).mkdir()
 job=dict(schema_version=2,topic=args.topic.strip(),created_at=now.isoformat(),
  production_date=day.isoformat(),delivery_directory=str(target.resolve()),media_directory='.',
  status='collecting',article=None,fps=25,width=1080,height=1920,duration_frames=None,
  narration=dict(script_file=None,character_count=None,status='not_drafted',approved=False,approved_script_sha256=None,approval_source=None),
  titles=[],explanations=[],sources=[],speech=[],subtitles=[],cover=None,deliverables={},verification={},blockers=[],notes=[])
 (target/'job.json').write_text(json.dumps(job,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(target/'job.json')

if __name__=='__main__':main()
