from PIL import Image
import sys
i=[Image.open(f'p{k}.jpg') for k in sys.argv[1:]];m=Image.new('RGB',(sum(x.width for x in i),i[0].height));x=0
for z in i:m.paste(z,(x,0));x+=z.width
m.save('m.jpg')
