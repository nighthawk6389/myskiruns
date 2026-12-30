"""Move a resort's hand-read points onto a new edition of its map whose image is shifted, scaled or cropped otherwise:
rewrites the points in its resort.py, decisions.py or names.py by an affine (docs/trail-map-playbook.md, "A new
season's map").

    python3 tools/trailmap/convert_points.py tools/trailmap/resorts/<id>/names.py --affine a,b,c,d,e,f
        [--scale s] [--box x0,y0,x1,y1] [--only VAR,...] [--skip VAR,...] [--write]

The affine is old map px -> new map px, x' = ax + by + c, y' = dx + ey + f, as editions_diff.py prints it; --scale is
what the new file's pixels are multiplied by to give the new map's (editions_diff.py renders a PDF at 200 dpi, a map
is often at another scale). --box keeps to the points in that box of the old map, where one panel of it moved
and another did not (Snowbird's front side). Converted: every pair of numbers in brackets, (x, y) or [x, y], and the
two numbers after a leading name, ('Name', x, y, ...). A variable that holds other pairs (sizes, colours, PDF points) goes in --skip;
without --write it only prints what each top-level variable would get, to check that first. A point keeps its number
of decimals. Names and comments are left as they are: read the result's comments for positions they mention.
"""
import argparse
import ast
import re

NUM = r'-?\d+(?:\.\d+)?'
PAIR = re.compile(rf'(?P<open>[(\[])(?P<lead>(?:\'(?:[^\'\\]|\\.)*\'|"(?:[^"\\]|\\.)*"), )?(?P<x>{NUM}), ?(?P<y>{NUM})'
                  rf'(?P<end>[)\]]|(?=, ))')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('file')
    ap.add_argument('--affine', required=True)
    ap.add_argument('--scale', type=float, default=1)
    ap.add_argument('--box')
    ap.add_argument('--only', default='')
    ap.add_argument('--skip', default='')
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    A = [float(v) * a.scale for v in a.affine.split(',')]
    box = [float(v) for v in a.box.split(',')] if a.box else None
    only, skip = set(filter(None, a.only.split(','))), set(filter(None, a.skip.split(',')))
    src = open(a.file, encoding='utf-8').read()
    lines = src.split('\n')
    seen = set()

    def move(m):
        # a pair followed by more numbers is a box or a colour, not a point (a leading name makes it a row)
        if m['end'] == '' and not m['lead']:
            return m[0]
        x, y = float(m['x']), float(m['y'])
        if box and not (box[0] <= x <= box[2] and box[1] <= y <= box[3]):
            return m[0]
        out = (A[0] * x + A[1] * y + A[2], A[3] * x + A[4] * y + A[5])
        s = [f'{v:.{len(t.split(".")[1]) if "." in t else 0}f}' for v, t in zip(out, (m['x'], m['y']))]
        move.n += 1
        return f'{m["open"]}{m["lead"] or ""}{s[0]}, {s[1]}{m["end"]}'

    for node in ast.parse(src).body:
        if not isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            continue
        t = node.targets[0] if isinstance(node, ast.Assign) else node.target
        name = ast.unparse(t)
        base = re.match(r'\W*(\w+)', name)[1]
        move.n = 0
        new = []
        for ln in lines[node.lineno - 1:node.end_lineno]:
            code, sep, comment = ('', '', ln) if ln.lstrip().startswith('#') else ln.partition('  #')
            new.append(PAIR.sub(move, code) + sep + comment)
        take = (not only or base in only) and base not in skip
        if move.n:
            first = PAIR.search('\n'.join(lines[node.lineno - 1:node.end_lineno]))
            print(f'{"converted" if take else "left     "} {move.n:5d}  {name}   {first[0][:60]}')
        if take:
            lines[node.lineno - 1:node.end_lineno] = new
            seen.add(base)
    if only - seen:
        raise SystemExit(f'no such variable: {", ".join(sorted(only - seen))}')
    if a.write:
        open(a.file, 'w', encoding='utf-8').write('\n'.join(lines))


if __name__ == '__main__':
    main()
