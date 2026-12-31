import sys
from PIL import Image
import os;S=os.environ.get('LOOKS','.')+'/';im=Image.new('RGB',(1920,1500))
im.paste(Image.open('../ref/ship.png').convert('RGB').resize((960,640)),(0,0));im.paste(Image.open(S+'s1_q.png').convert('RGB').resize((960,640)),(960,0))
im.paste(Image.open('../ref/ship_head.png').convert('RGB').resize((573,860)),(0,640));im.paste(Image.open(S+'s1_head.png').convert('RGB').resize((782,860)),(573,640));im.paste(Image.open(S+'s1_land.png').convert('RGB').resize((565,377)),(1355,640));im.paste(Image.open(S+'s1_side.png').convert('RGB').resize((565,377)),(1355,1020))
if __import__('os').path.exists(S+'s1_seats.png'):im.paste(Image.open(S+'s1_seats.png').convert('RGB').resize((565,377)),(1355,1123))
im.save(S+'s.jpg',quality=88);im.save('../review/ship_compare_%s.jpg'%sys.argv[1],quality=88)
