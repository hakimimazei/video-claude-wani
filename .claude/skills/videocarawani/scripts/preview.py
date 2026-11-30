import sys,cv2,numpy as np
sys.path.insert(0,sys.argv[1]); import grade
D=sys.argv[2]; O=sys.argv[3]
F=cv2.FONT_HERSHEY_DUPLEX
def lab(im,t):
    im=im.copy(); cv2.rectangle(im,(0,0),(im.shape[1],70),(0,0,0),-1); cv2.putText(im,t,(18,50),F,1.4,(255,255,255),2,cv2.LINE_AA); return im
rows=[];crops=[]
for t in ['3.5','11.0','45.0']:
    raw=cv2.imread(f'{D}/raw_{t}.png'); old=cv2.imread(f'{D}/g_{t}.png')
    tonly,_=grade.process(raw,do_beauty=False); new,fc=grade.process(raw)
    print(t,'faces',fc)
    s=lambda im:cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA)
    rows.append(np.hstack([lab(s(raw),'RAW'),lab(s(old),'GRADE DRAFT'),lab(s(new),'SETTING BARU')]))
    if fc:
        fx,fy,fw,fh=max(fc,key=lambda r:r[2]); cx,cy=fx+fw//2,fy+fh//2; h=int(fh*1.5); w=int(h*0.8)
        y0,x0=max(cy-h//2,0),max(cx-w//2,0); c=lambda im:cv2.resize(im[y0:y0+h,x0:x0+w],(480,600),interpolation=cv2.INTER_CUBIC)
        crops.append(np.hstack([lab(c(raw),'RAW'),lab(c(tonly),'TONE SAHAJA'),lab(c(new),'TONE + BEAUTY')]))
cv2.imwrite(f'{O}/grade_compare.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])
cv2.imwrite(f'{O}/beauty_closeup.jpg',np.vstack(crops),[cv2.IMWRITE_JPEG_QUALITY,90])
