"""Create a resumable news job. Does not generate video or overwrite existing jobs."""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--topic', required=True)
    ap.add_argument('--root', type=Path, required=True)
    args = ap.parse_args()
    topic = args.topic.strip()
    if not topic:
        ap.error('topic must not be empty')
    slug = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', topic)[:70].strip(' .')
    if not slug:
        ap.error('topic must contain usable filename characters')
    now = datetime.now().astimezone()
    target = args.root.resolve() / (now.strftime('%Y%m%d-%H%M%S') + '-' + slug)
    target.mkdir(parents=True, exist_ok=False)
    for name in ['source', 'media', 'audio', 'edit', 'covers']:
        (target / name).mkdir()
    job = dict(schema_version=1, topic=topic, created_at=now.isoformat(),
               status='collecting', article=None, fps=25, width=1080, height=1920,
               duration_frames=None, titles=[], explanations=[], sources=[],
               speech=[], subtitles=[], cover=None, deliverables={},
               verification={}, blockers=[], notes=[])
    (target / 'job.json').write_text(json.dumps(job, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(target / 'job.json')


if __name__ == '__main__':
    main()
