items=[('station',(0,0,768),0),('platform',(0,0,768),0),
       ('stairs_ground',(464,384,0),-1)]
for z in (0,256,512,768):
    items.append(('stair_landing',(464,384,z),-1))
for z in (0,256,512):
    items.append(('stairs_u',(464,384,z),-1))
    if z<512:items.append(('deck_rail',(336,384,z+256),-1))
for x in (102,314):
    for y in (10,502):
        z=768-26
        for length in (512,256,128):
            items.append((f'platform_post_{length}',(x,y,z),0))
            z-=length
for y in (64,448):
    items.append(('support',(0,y,739),0))
    items.append(('post_ext_512',(-.0859375,y+.1328125,341.25),0))

