t = open('analysis_density.txt', encoding='utf-8').read().splitlines()
print('lines:', len(t))
for l in t[46:]:
    print(l)
