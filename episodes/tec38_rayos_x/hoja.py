import sys, glob
from PIL import Image
d = sys.argv[1]
order = ['hook','historia','linterna','rayo','duda','freno','calculo','detector','sombra','dosis','cierre']
fs = sorted(glob.glob(d + '/*.png'), key=lambda f: (order.index(f.split('/')[-1].rsplit('_', 1)[0]), f))
ims = [Image.open(f).resize((270, 480)) for f in fs]
W = 6; H = (len(ims) + W - 1) // W
s = Image.new('RGB', (270 * W, 480 * H))
for i, im in enumerate(ims): s.paste(im, ((i % W) * 270, (i // W) * 480))
s.save(sys.argv[2])
