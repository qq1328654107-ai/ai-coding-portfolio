"""Validate editorial timing records; this cannot validate a native editor project."""
import argparse
import json
import sys
from pathlib import Path


def validate(job, base, final=False):
    errors = []
    def check(ok, text):
        if not ok:
            errors.append(text)
    check(job.get('fps') == 25, 'fps must be 25')
    check((job.get('width'), job.get('height')) == (1080, 1920), 'video must be 1080x1920')
    n = job.get('duration_frames')
    if type(n) is not int or not 250 <= n <= 1000:
        errors.append('duration_frames must be an integer in [250, 1000]')
        return errors
    def path_exists(value):
        if not isinstance(value, str) or not value.strip():
            return False
        path = Path(value)
        return (path if path.is_absolute() else base / path).exists()
    def intervals(key):
        valid = []
        for i, item in enumerate(job.get(key, [])):
            a, b = item.get('start_frame'), item.get('end_frame')
            ok = type(a) is int and type(b) is int and 0 <= a < b <= n
            check(ok, f'{key}[{i}]: invalid frame range')
            check(bool(item.get('text', '').strip()), f'{key}[{i}]: missing text')
            if ok:
                valid.append((a, b))
        return valid
    speech = intervals('speech')
    subs = intervals('subtitles')
    check(bool(speech), 'at least one speech segment is required')
    for key, ranges in [('speech', speech), ('subtitles', subs)]:
        check(all(a[1] <= b[0] for a, b in zip(ranges, ranges[1:])), f'{key}: overlapping or unsorted intervals')
    # Permit up to 3 frames at speech edges; report long uncovered holes.
    for i, (a, b) in enumerate(speech):
        cursor = a
        for x, y in sorted(subs):
            if y <= a or x >= b:
                continue
            if x > cursor + 3:
                errors.append(f'speech[{i}]: subtitle gap at frame {cursor}')
            cursor = max(cursor, min(y, b))
        check(cursor >= b - 3, f'speech[{i}]: subtitles do not cover its end')
    for i, item in enumerate(job.get('speech', [])):
        check(item.get('kind') in ['sync', 'narration'], f'speech[{i}]: invalid kind')
        check(path_exists(item.get('audio_file')), f'speech[{i}]: missing audio file')
    exps = job.get('explanations', [])
    if exps or final:
        check(4 <= len(exps) <= 6, '4–6 explanation paragraphs required')
        if exps:
            for i, item in enumerate(exps):
                check((item.get('start_frame'), item.get('end_frame')) ==
                      (round(i*n/len(exps)), round((i+1)*n/len(exps))),
                      f'explanations[{i}]: must use equal-duration frame boundaries')
                check(bool(item.get('text', '').strip()), f'explanations[{i}]: missing text')
    if final:
        check(job.get('status') in ['finalizing', 'delivered'], 'final status must be finalizing or delivered')
        article = job.get('article') or {}
        check(all(article.get(k) for k in ['url', 'title', 'published_at']), 'matched published article required')
        check(path_exists(article.get('local_text')), 'local article text missing')
        check(len(job.get('titles', [])) == 3 and all(isinstance(t,str) and t.strip() for t in job.get('titles', [])), 'three video title groups required')
        cover = job.get('cover') or {}
        check(bool(cover.get('white_text')) and bool(cover.get('yellow_text')), 'white/yellow cover groups required')
        lines = sum(len(cover.get(k, '').splitlines()) for k in ['white_text', 'yellow_text'])
        check(2 <= lines <= 4, 'cover must have 2–4 physical lines')
        check(path_exists(cover.get('background_file')), 'cover background missing')
        for key in ['jianying_project', 'portrait_psd', 'landscape_psd']:
            check(path_exists(job.get('deliverables', {}).get(key)), f'deliverable {key} missing')
        for key in ['jianying_reopened', 'psd_editable_checked', 'visual_checked', 'audio_checked']:
            check(job.get('verification', {}).get(key) is True, f'actual verification record required: {key}')
        check(bool(job.get('sources')), 'media source records required')
        for i, source in enumerate(job.get('sources', [])):
            check(bool(source.get('url')) and bool(source.get('publisher')), f'sources[{i}]: origin and publisher required')
            check(path_exists(source.get('local_file')), f'sources[{i}]: local media missing')
        check(not job.get('blockers'), 'unresolved blockers prevent final delivery')
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('job', type=Path)
    ap.add_argument('--final', action='store_true')
    args = ap.parse_args()
    try:
        job = json.loads(args.job.read_text(encoding='utf-8-sig'))
        errors = validate(job, args.job.resolve().parent, args.final)
    except (ValueError, OSError, TypeError, AttributeError) as exc:
        print(f'Invalid job: {exc}', file=sys.stderr)
        sys.exit(2)
    print(json.dumps({'valid': not errors, 'scope': 'plan_only', 'errors': errors}, ensure_ascii=False, indent=2))
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
