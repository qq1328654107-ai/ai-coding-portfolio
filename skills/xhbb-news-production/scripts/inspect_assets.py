"""Read local templates and export their stored transparent frame; never modifies sources."""
import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--deps', type=Path)
    args = ap.parse_args()
    if args.deps:
        sys.path.insert(0, str(args.deps.resolve()))
    from psd_tools import PSDImage
    args.output.mkdir(parents=True, exist_ok=True)
    report = dict(checked_at=datetime.now().astimezone().isoformat(), source=str(args.source.resolve()), files=[])
    for file in sorted(args.source.iterdir()):
        if not file.is_file():
            continue
        rec = dict(name=file.name, size_bytes=file.stat().st_size,
                   sha256=hashlib.sha256(file.read_bytes()).hexdigest())
        if file.suffix.lower() == '.psd':
            psd = PSDImage.open(file)
            rec.update(width=psd.width, height=psd.height, layers=[])
            for layer in psd.descendants():
                info = dict(name=layer.name, kind=layer.kind, visible=layer.visible,
                            bbox=list(layer.bbox), opacity=layer.opacity)
                if layer.kind == 'type':
                    info.update(text=layer.text,
                                fonts=[str(f.get('Name')) for f in layer.resource_dict.get('FontSet', [])])
                rec['layers'].append(info)
            if file.name == '未标题-2.psd':
                frame = psd.topil()
                if frame is None or frame.mode != 'RGBA' or frame.getpixel((psd.width//2, psd.height//2))[3] != 0:
                    raise ValueError('stored frame must be RGBA with transparent center')
                frame.save(args.output / 'video-frame.png')
                rec['exported_frame'] = 'video-frame.png'
        report['files'].append(rec)
    path = args.output / 'template-inventory.json'
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(path)


if __name__ == '__main__':
    main()
