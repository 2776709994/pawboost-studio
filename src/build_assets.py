import json, os
import pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, 'web')
model = json.load(open(os.path.join(WEB, 'model.json'), encoding='utf-8'))
breeds = pd.read_csv(os.path.join(ROOT, 'data', 'breed_labels.csv'))
# breed_names: breed1 id -> BreedName (note BreedLabels breed IDs are per species or shared? check)
bmap = {}
for _, r in breeds.iterrows():
    bid = int(r['BreedID'])
    # top breeds in adoption_train Breed1: prefer matching Type? keep first or join with type; simple mapping by BreedID works if ids unique
    bmap[bid] = str(r['BreedName'])
sizes = {}
tot = 0
for fn in ['index.html', 'styles.css', 'features.js', 'app.js', 'model.json']:
    sz = os.path.getsize(os.path.join(WEB, fn))
    sizes[fn] = sz
    tot += sz
sizes['totalBytes'] = tot
out = (
    'window.PAW_MODEL = ' + json.dumps(model, separators=(',', ':')) + ';\n'
    'window.PAW_BREED_NAMES = ' + json.dumps(bmap) + ';\n'
    'window.PAW_BUILD_SIZES = ' + json.dumps(sizes) + ';\n'
)
with open(os.path.join(WEB, 'model-data.js'), 'w', encoding='utf-8') as f:
    f.write(out)
print('model-data.js bytes:', os.path.getsize(os.path.join(WEB, 'model-data.js')))
print('sizes:', sizes)
print('breed 266 name:', bmap.get(266), 'breed 307:', bmap.get(307), 'breed 225:', bmap.get(225))
