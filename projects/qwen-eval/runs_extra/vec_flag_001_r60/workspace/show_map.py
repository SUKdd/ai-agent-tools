lines = open('map.txt').read().split('\n')
for l in lines[50:101]:
    print(l[:160])
