"""Train an isolated local projector or emit scores and provenance for one file."""
import argparse
import json
from pathlib import Path
from vibeweights.vision_media import decode, fit, save, load


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    train = commands.add_parser('train')
    train.add_argument('manifest', type=Path)
    train.add_argument('checkpoint', type=Path)
    apply = commands.add_parser('project')
    apply.add_argument('checkpoint', type=Path)
    apply.add_argument('media', type=Path)
    apply.add_argument('--start-ms', type=int, default=0)
    apply.add_argument('--duration-ms', type=int, default=2000)
    args = parser.parse_args()
    if args.action == 'train':
        items = json.loads(args.manifest.read_text(encoding='utf-8'))
        for item in items:
            item['file'] = args.manifest.parent/item['file']
        model, receipts = fit(items)
        save(args.checkpoint, model, receipts)
        result = dict(examples=len(receipts), dimensions=model.weights.shape[1])
    else:
        model, receipts = load(args.checkpoint)
        frames, info = decode(args.media, args.start_ms, args.duration_ms)
        result = dict(observation=info, scores=model.transform([frames])[0].tolist(),
                      seen_file=any(r['sha256'] == info['sha256'] for r in receipts))
    print(json.dumps(result, allow_nan=False))


if __name__ == '__main__':
    main()
