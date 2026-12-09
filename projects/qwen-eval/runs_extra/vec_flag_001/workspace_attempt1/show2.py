t = open('ascii_fine.txt', encoding='utf-8').read().splitlines()
print(len(t))
for l in t[39:]:
    print(l)
