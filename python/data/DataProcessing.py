import gzip
import json
from collections import defaultdict


def parse(path):
    # 'rt' reads the file as text, avoiding byte-string errors with json.loads
    g = gzip.open(path, 'rt', encoding='utf-8')
    for l in g:
        yield json.loads(l)


countU = defaultdict(lambda: 0)
countP = defaultdict(lambda: 0)
line = 0

dataset_name = 'Video_Games_5'

# First Pass: Count reviews per user and per item
f = open('reviews_' + dataset_name + '.txt', 'w')
for l in parse(dataset_name + '.json.gz'):
    line += 1
    f.write(" ".join([l['reviewerID'], l['asin'], str(l['overall']), str(l['unixReviewTime'])]) + ' \n')
    asin = l['asin']
    rev = l['reviewerID']
    countU[rev] += 1
    countP[asin] += 1
f.close()

usermap = dict()
usernum = 0
itemmap = dict()
itemnum = 0
User = dict()

# Second Pass: Filter out users and items with less than 5 reviews
for l in parse(dataset_name + '.json.gz'):
    line += 1
    asin = l['asin']
    rev = l['reviewerID']
    time = l['unixReviewTime']

    if countU[rev] < 5 or countP[asin] < 5:
        continue

    if rev in usermap:
        userid = usermap[rev]
    else:
        usernum += 1
        userid = usernum
        usermap[rev] = userid
        User[userid] = []

    if asin in itemmap:
        itemid = itemmap[asin]
    else:
        itemnum += 1
        itemid = itemnum
        itemmap[asin] = itemid

    User[userid].append([time, itemid])

# Sort reviews in User according to time
for userid in User.keys():
    User[userid].sort(key=lambda x: x[0])

# Final Output: Write the sequential data (Fixed from 'Beauty.txt')
f = open(dataset_name + '.txt', 'w')
for user in User.keys():
    for i in User[user]:
        f.write('%d %d\n' % (user, i[1]))
f.close()