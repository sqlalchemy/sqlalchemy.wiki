import re
import time

regexes = [
 '([^\(]+)',
 '\(([\d,]+)\)',
 'FOREIGN KEY \((.*?)\) REFERENCES (?:(.*?)\.)?(.*?)\((.*?)\)',
 r'\s*,\s*',
 r'\s*,\s'
]


text = "laksdfm asdlfkads flkadsmf adlskf asdkljfna sdjkfnasd jkasdnb kajsdhfb aksdjhfb asdkjhfb asdkjhfbasdkfhjbasd kfhjasdb fkjheqwb kehbf aksdjhfb qwekyfb asdkjhfb qwekyufb qwdjkhfbq awekyufb kjfhabsd kfhbqwe kfaysbdf kjhaweb fkweybf daskjhfb qwekuyfb asjkhfb qwekyfbqw kdjhfdb qwekfbq wekbf "

now = time.time()
for x in range(1,10000):
   for y in regexes:
        m = re.search(y, text) 


print "total time non precompiled : %f" % (time.time() - now)

# precompile
compiled = [re.compile(x).search for x in regexes]

now = time.time()
for x in range(1,10000):
    for y in compiled:
        m = y(text)

print "total time compiled : %f" % (time.time() - now)

