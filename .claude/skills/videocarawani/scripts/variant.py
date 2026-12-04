import sys,cv2,numpy as np
sys.path.insert(0,sys.argv[1]); import grade
D=sys.argv[2];O=sys.argv[3];F=cv2.FONT_HERSHEY_DUPLEX
def lab(im,t):
    im=im.copy();cv2.rectangle(im,(0,0),(im.shape[1],70),(0,0,0),-1);cv2.putText(im,t,(18,50),F,1.3,(255,255,255),2,cv2.LINE_AA);return im
B=dict(grade.P); T=dict(grade.P,contrast=-5,fade=2,saturation=10)
rows=[]
for t in ['11.0','45.0']:
    raw=cv2.imread(f'{D}/raw_{t}.png'); a,_=grade.process(raw,B); b,_=grade.process(raw,T)
    s=lambda im:cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA)
    rows.append(np.hstack([lab(s(raw),'RAW'),lab(s(a),'SETTING AWAK'),lab(s(b),'CADANGAN')]))
cv2.imwrite(f'{O}/grade_variant.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])
