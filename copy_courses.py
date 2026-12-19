import sys,re
s=open(sys.argv[1],encoding='utf-8').read()
def grab(name):
    i=s.index('const '+name+'='); j=i+len('const '+name+'='); op=s[j]; cl={'[':']','{':'}'}[op]; d=0
    for k in range(j,len(s)):
        c=s[k]
        if c==op: d+=1
        elif c==cl:
            d-=1
            if d==0: return s[i:k+1]+';'
a=grab('COURSES'); b=grab('COURSE_MAP')
hdr='/* Course data copied from the Hub (tracker-app/index.html): hole lines (tee to green, lat/lon) and map shapes\n   (local metres from each course origin; kinds: f fairway, g green, b bunker, w water, t tee, r rough...).\n   Course maps (c) OpenStreetMap contributors, ODbL. Re-copy with: python copy_courses.py */\n'
open(sys.argv[2],'w',encoding='utf-8',newline='\n').write(hdr+a+'\n'+b+'\n')
kinds=sorted(set(re.findall(r"\['([a-z]+)',\[",b)))
print('courses', a.count("{id:'"), 'kinds', kinds, 'bytes', len(hdr+a+b))