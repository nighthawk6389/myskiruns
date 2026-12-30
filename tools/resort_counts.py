"""Write the resort and trail counts into README.md, CLAUDE.md and the playbook, from src/resorts.ts and src/data.
Run it from the repo's root after adding a resort.

    python3 tools/resort_counts.py
"""
import re

ONES = 'zero one two three four five six seven eight nine'.split()
TENS = {5: 'fifty', 6: 'sixty', 7: 'seventy', 8: 'eighty', 9: 'ninety'}

ids = re.findall(r"^  (?:oneMap|panels)\('([\w-]+)'", open('src/resorts.ts').read(), re.M)
total = 0
for i in ids:
    s = open(f'src/data/resorts/{i}/trails.ts').read()
    total += len(re.findall(r'^\s*\{ ?id: ', s[re.search(r'export const \w*[tT]rails', s).start():], re.M))
n = len(ids)
word = TENS[n // 10] + ('-' + ONES[n % 10] if n % 10 else '')
print(f'{n} resorts ({word}), {total:,} trails')

text = open('README.md').read()
text = re.sub(r'^\w+(-\w+)? resorts so far, [\d,]+ trails', f'{word.capitalize()} resorts so far, {total:,} trails', text,
              count=1, flags=re.M)
open('README.md', 'w').write(text)
tens = '|'.join(TENS.values())
for f in ('CLAUDE.md', 'docs/trail-map-playbook.md'):
    text = open(f).read()
    text = re.sub(rf"(for|app's|the) (?:{tens})(-\w+)? resorts", lambda m: f'{m[1]} {word} resorts', text)
    open(f, 'w').write(text)
