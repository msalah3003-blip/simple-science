import re, glob, sys
FP = re.compile(r'nap5k|bauval|atOptions|highperformanceformat|effectivegatecpm|monetag', re.I)
DIV = re.compile(r'<div[^>]*class="[^"]*ad-slot[^"]*"[^>]*>(?:(?!</div>).)*?(?:nap5k|bauval|atOptions|monetag|highperformanceformat|effectivegatecpm)(?:(?!</div>).)*?</div>\s*', re.S | re.I)
SCR = re.compile(r'<script[^>]*>(?:(?!</script>).)*(?:nap5k|bauval|atOptions|monetag|highperformanceformat|effectivegatecpm)(?:(?!</script>).)*</script>\s*', re.S | re.I)

n = 0
left = []
for f in glob.glob('**/*.html', recursive=True):
    s = open(f, encoding='utf-8', errors='ignore').read()
    if not FP.search(s):
        continue
    t = SCR.sub('', DIV.sub('', s))
    open(f, 'w', encoding='utf-8').write(t)
    n += 1
    if FP.search(t):
        left.append(f)
print(f'stripped {n} files')
if left:
    print('SURVIVED:', ' '.join(left[:20]))
    sys.exit(1)
