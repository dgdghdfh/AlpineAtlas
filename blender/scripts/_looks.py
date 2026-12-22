import ast, re, sys
p = r'D:\新建文件夹 (2)\AlpineAtlas-Blender\scripts\voxlib.py'
s = open(p, encoding='utf-8').read()
m = re.search(r'^LOOKS\s*=\s*\{', s, re.M)
start = m.start()
i = s.index('{', start)
depth = 0
for j in range(i, len(s)):
    if s[j] == '{':
        depth += 1
    elif s[j] == '}':
        depth -= 1
        if depth == 0:
            break
blob = s[i:j+1]
ns = {}
try:
    val = eval(compile(ast.parse(blob, mode='eval'), '<looks>', 'eval'), {'__builtins__': __builtins__}, ns)
except Exception as e:
    print('eval failed', e)
    # fallback regex
    keys = re.findall(r'["\']([a-z0-9_]+)["\']\s*:\s*dict', blob)
    val = None
if val is not None:
    keys = list(val.keys())
    print(len(keys))
    print(' '.join(sorted(keys)))
else:
    print(len(set(keys)))
    print(' '.join(sorted(set(keys))))
