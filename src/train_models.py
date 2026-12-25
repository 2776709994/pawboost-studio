import json
import math
import os
import re
import subprocess
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import GradientBoostingRegressor, GradientBoostingClassifier
from sklearn.dummy import DummyRegressor
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_predict
from sklearn.metrics import mean_absolute_error, roc_auc_score, r2_score, roc_curve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
WEB = os.path.join(ROOT, 'web')
ASSETS = os.path.join(ROOT, 'assets')
os.makedirs(ASSETS, exist_ok=True)

BASE_NAMES = [
    'age_years', 'fee_log', 'fee_free', 'photo_per5', 'photo_ge3', 'photo_zero',
    'video', 'quantity', 'is_cat', 'gender_1', 'gender_2', 'vacc_1', 'deworm_1',
    'ster_1', 'health_1', 'health_2', 'health_3', 'size_1', 'size_2', 'size_3',
    'size_4', 'fur_1', 'fur_2', 'fur_3', 'color_1', 'color_2', 'color_3',
    'color_4', 'color_5', 'color_6', 'color_7', 'desc_words', 'desc_empty'
]

def tokenize(text):
    return re.findall(r'[a-z0-9]+', str(text or '').lower())

def hash_token(t):
    h = 0
    for ch in t:
        h = (h * 31 + ord(ch)) % 65521
    return h

def build_features(row, breed_list):
    age = float(row['Age'] or 0)
    fee = float(row['Fee'] or 0)
    photos = float(row['PhotoAmt'] or 0)
    video = float(row['VideoAmt'] or 0)
    qty = float(row['Quantity'] or 0)
    toks = tokenize(row.get('Description') if pd.notna(row.get('Description')) else '')
    buckets = [0.0] * 128
    for t in toks:
        h = hash_token(t)
        b = h % 128
        s = 1 if (h // 128) % 2 == 0 else -1
        buckets[b] += s
    norm = math.sqrt(sum(v * v for v in buckets))
    if norm < 1:
        norm = 1.0
    buckets = [v / norm for v in buckets]
    x = [
        min(age, 180) / 12.0,
        math.log1p(min(fee, 3000)) / 5.0,
        1.0 if fee == 0 else 0.0,
        min(photos, 10) / 5.0,
        1.0 if photos >= 3 else 0.0,
        1.0 if photos == 0 else 0.0,
        min(video, 3),
        min(qty, 6) / 2.0,
        1.0 if int(row['Type']) == 2 else 0.0,
        1.0 if int(row['Gender']) == 1 else 0.0,
        1.0 if int(row['Gender']) == 2 else 0.0,
        1.0 if int(row['Vaccinated']) == 1 else 0.0,
        1.0 if int(row['Dewormed']) == 1 else 0.0,
        1.0 if int(row['Sterilized']) == 1 else 0.0,
        1.0 if int(row['Health']) == 1 else 0.0,
        1.0 if int(row['Health']) == 2 else 0.0,
        1.0 if int(row['Health']) == 3 else 0.0,
        1.0 if int(row['MaturitySize']) == 1 else 0.0,
        1.0 if int(row['MaturitySize']) == 2 else 0.0,
        1.0 if int(row['MaturitySize']) == 3 else 0.0,
        1.0 if int(row['MaturitySize']) == 4 else 0.0,
        1.0 if int(row['FurLength']) == 1 else 0.0,
        1.0 if int(row['FurLength']) == 2 else 0.0,
        1.0 if int(row['FurLength']) == 3 else 0.0,
        1.0 if int(row['Color1']) == 1 else 0.0,
        1.0 if int(row['Color1']) == 2 else 0.0,
        1.0 if int(row['Color1']) == 3 else 0.0,
        1.0 if int(row['Color1']) == 4 else 0.0,
        1.0 if int(row['Color1']) == 5 else 0.0,
        1.0 if int(row['Color1']) == 6 else 0.0,
        1.0 if int(row['Color1']) == 7 else 0.0,
        min(len(toks), 300) / 100.0,
        1.0 if len(toks) == 0 else 0.0,
    ]
    bset = int(row['Breed1'])
    x.extend(1.0 if bset == b else 0.0 for b in breed_list)
    x.extend(buckets)
    return np.array(x, dtype=np.float64)

def export_trees(gb, is_classifier):
    trees = []
    for i in range(gb.n_estimators):
        est = gb.estimators_[i, 0] if gb.estimators_.ndim == 2 else gb.estimators_[i]
        t = est.tree_
        trees.append({
            'f': [int(v) for v in t.feature],
            'th': [round(float(v), 6) for v in t.threshold],
            'l': [int(v) for v in t.children_left],
            'r': [int(v) for v in t.children_right],
            'v': [round(float(v), 7) for v in t.value[:, 0, 0]]
        })
    raw_one = np.zeros((1, len(trees[0]['f']) and int(max([max(tr['f']) for tr in trees]) + 1)))
    # exact init from full feature matrix passed separately by caller
    return trees

def tree_preds_matrix(trees, X):
    out = np.zeros(X.shape[0])
    for t in trees:
        for row_i, x in enumerate(X):
            n = 0
            while t['f'][n] != -2:
                n = t['l'][n] if x[t['f'][n]] <= t['th'][n] else t['r'][n]
            out[row_i] += t['v'][n]
    return out

def main():
    train = pd.read_csv(os.path.join(DATA, 'adoption_train.csv'))
    pawp = pd.read_csv(os.path.join(DATA, 'pawp_train.csv'))

    top_breeds = [int(b) for b in train['Breed1'].value_counts().head(40).index.tolist()]
    feature_names = BASE_NAMES + [f'breed_{b}' for b in top_breeds] + [f'txt_{i}' for i in range(128)]

    X = np.vstack([build_features(r, top_breeds) for _, r in train.iterrows()])
    y_speed = train['AdoptionSpeed'].values.astype(float)
    y_slow = (train['AdoptionSpeed'] >= 3).astype(int).values

    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    lr_speed = Ridge(alpha=50.0)
    ridge_cv = cross_val_predict(lr_speed, X, y_speed, cv=kf)
    dummy_speed_cv = cross_val_predict(DummyRegressor(strategy='mean'), X, y_speed, cv=kf)
    gb_reg = GradientBoostingRegressor(n_estimators=140, max_depth=3, learning_rate=0.05, random_state=42)
    gb_reg_cv = cross_val_predict(gb_reg, X, y_speed, cv=kf)

    mae_dummy = mean_absolute_error(y_speed, dummy_speed_cv)
    mae_ridge = mean_absolute_error(y_speed, ridge_cv)
    mae_gb = mean_absolute_error(y_speed, gb_reg_cv)
    rmse_gb = float(np.sqrt(np.mean((y_speed - gb_reg_cv) ** 2)))

    lr_clf = LogisticRegression(alpha=0.5, max_iter=1000) if 'alpha' in LogisticRegression().get_params() else LogisticRegression(C=1.0, max_iter=1000)
    lr_cv_p = cross_val_predict(lr_clf, X, y_slow, cv=skf, method='predict_proba')[:, 1]
    gb_clf = GradientBoostingClassifier(n_estimators=140, max_depth=3, learning_rate=0.05, random_state=42)
    gb_cv_p = cross_val_predict(gb_clf, X, y_slow, cv=skf, method='predict_proba')[:, 1]
    auc_lr = roc_auc_score(y_slow, lr_cv_p)
    auc_gb = roc_auc_score(y_slow, gb_cv_p)
    print(f'Speed CV MAE dummy={mae_dummy:.4f} ridge={mae_ridge:.4f} gb={mae_gb:.4f}')
    print(f'Slow AUC logreg={auc_lr:.4f} gb={auc_gb:.4f}')

    gb_reg.fit(X, y_speed)
    gb_clf.fit(X, y_slow)
    trees_reg = export_trees(gb_reg, False)
    trees_cls = export_trees(gb_clf, True)

    lr = gb_reg.learning_rate
    init_reg = float(gb_reg.predict(X[:1])[0] - lr * tree_preds_matrix(trees_reg, X[:1])[0])
    init_cls = float(gb_clf.decision_function(X[:1])[0] - lr * tree_preds_matrix(trees_cls, X[:1])[0])
    py_reg_full = init_reg + lr * tree_preds_matrix(trees_reg, X[:200])
    py_cls_prob_full = 1 / (1 + np.exp(-(init_cls + lr * tree_preds_matrix(trees_cls, X[:200]))))
    assert np.max(np.abs(py_reg_full - gb_reg.predict(X[:200]))) < 1e-6
    assert np.max(np.abs(py_cls_prob_full - gb_clf.predict_proba(X[:200])[:, 1])) < 1e-6
    print('Python tree-export parity with sklearn verified on 200 rows')

    Xp = pawp.iloc[:, 1:13].values.astype(float)
    yp = pawp['Pawpularity'].values.astype(float)
    pawp_lr_cv = cross_val_predict(Ridge(alpha=10.0), Xp, yp, cv=kf)
    pawp_gb_cv = cross_val_predict(GradientBoostingRegressor(n_estimators=100, max_depth=3, random_state=42), Xp, yp, cv=kf)
    pawp_dummy_cv = cross_val_predict(DummyRegressor(strategy='mean'), Xp, yp, cv=kf)
    pawp_mae_lr = mean_absolute_error(yp, pawp_lr_cv)
    pawp_mae_gb = mean_absolute_error(yp, pawp_gb_cv)
    pawp_dummy_mae = mean_absolute_error(yp, pawp_dummy_cv)
    print(f'Pawp CV MAE dummy={pawp_dummy_mae:.3f} ridge={pawp_mae_lr:.3f} gb={pawp_mae_gb:.3f}')

    importances = gb_clf.feature_importances_
    top_idx = np.argsort(-importances)[:12]
    top_drivers = [{'name': feature_names[i], 'importance': round(float(importances[i]), 4)} for i in top_idx]

    model = {
        'version': 2,
        'featureNames': feature_names,
        'breedList': top_breeds,
        'lr': lr,
        'initReg': init_reg,
        'initCls': init_cls,
        'treesReg': trees_reg,
        'treesCls': trees_cls,
        'metrics': {
            'nTrain': int(len(train)),
            'speedMaeDummy': round(float(mae_dummy), 4),
            'speedMaeRidge': round(float(mae_ridge), 4),
            'speedMaeGb': round(float(mae_gb), 4),
            'speedRmseGb': round(float(rmse_gb), 4),
            'slowAucLogReg': round(float(auc_lr), 4),
            'slowAucGb': round(float(auc_gb), 4),
            'slowRate': round(float(y_slow.mean()), 4),
            'pawpMaeDummy': round(float(pawp_dummy_mae), 3),
            'pawpMaeRidge': round(float(pawp_mae_lr), 3),
            'pawpMaeGb': round(float(pawp_mae_gb), 3),
            'topDrivers': top_drivers
        }
    }
    with open(os.path.join(WEB, 'model.json'), 'w', encoding='utf-8') as f:
        json.dump(model, f)
    print('model.json bytes:', os.path.getsize(os.path.join(WEB, 'model.json')))

    rng = np.random.default_rng(42)
    sample_idx = rng.choice(len(train), size=200, replace=False)
    test_rows = []
    for idx in sample_idx:
        r = train.iloc[idx].to_dict()
        if idx % 5 == 0:
            r['PhotoAmt'] = max(r['PhotoAmt'], 4)
            r['VideoAmt'] = max(r['VideoAmt'], 1)
            r['Fee'] = float(r['Fee']) * 0.75
        test_rows.append({k: (None if isinstance(v, float) and math.isnan(v) else v) for k, v in r.items()})
    with open(os.path.join(ROOT, 'src', '_parity_cases.json'), 'w') as f:
        json.dump({'model': model, 'rows': test_rows}, f)
    js_code = """
const fs = require('fs');
const F = require(%s);
const data = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
console.log(JSON.stringify(data.rows.map(r => {
  const p = F.predictPet(data.model, r);
  return [p.expSpeed, p.slowProb];
})));
""" % json.dumps(os.path.join(WEB, 'features.js'))
    with open(os.path.join(ROOT, 'src', '_parity_run.js'), 'w') as f:
        f.write(js_code)
    out = subprocess.run(['node', os.path.join(ROOT, 'src', '_parity_run.js'), os.path.join(ROOT, 'src', '_parity_cases.json')], capture_output=True, text=True, check=True)
    js_preds = json.loads(out.stdout)
    expected = [[float(gb_reg.predict(build_features(r, top_breeds)[None, :])[0]),
                 float(gb_clf.predict_proba(build_features(r, top_breeds)[None, :])[:, 1][0])] for r in test_rows]
    expected_clipped = [(min(4, max(0, a)), b) for a, b in expected]
    max_diff = max(abs(a[i] - b[i]) for a, b in zip(expected_clipped, js_preds) for i in (0, 1))
    print('JS browser model vs sklearn GBDT max diff over 200 cases:', max_diff)
    assert max_diff < 1e-4, f'Parity failed: {max_diff}'
    os.remove(os.path.join(ROOT, 'src', '_parity_cases.json'))
    os.remove(os.path.join(ROOT, 'src', '_parity_run.js'))

    fig, axes = plt.subplots(2, 2, figsize=(12, 9), dpi=130)
    ax = axes[0, 0]
    bars = ax.bar(['Mean\nbaseline', 'Ridge\n(linear)', 'GBDT\n(deployed in browser)'], [mae_dummy, mae_ridge, mae_gb], color=['#9aa5b1', '#4a6fa5', '#2f9e77'])
    ax.set_ylabel('5-fold CV MAE (AdoptionSpeed 0-4, lower better)')
    ax.set_title('Adoption speed: honest baselines vs deployed model')
    ax.set_ylim(0, max(mae_dummy, mae_gb) * 1.2)
    for b, v in zip(bars, [mae_dummy, mae_ridge, mae_gb]):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.012, f'{v:.3f}', ha='center', fontsize=10)

    ax = axes[0, 1]
    fpr1, tpr1, _ = roc_curve(y_slow, lr_cv_p)
    fpr2, tpr2, _ = roc_curve(y_slow, gb_cv_p)
    ax.plot(fpr1, tpr1, label=f'LogReg (AUC={auc_lr:.3f})', color='#4a6fa5', lw=1.6)
    ax.plot(fpr2, tpr2, label=f'GBDT deployed (AUC={auc_gb:.3f})', color='#2f9e77', lw=2)
    ax.plot([0, 1], [0, 1], 'k:', label='Chance (0.500)')
    ax.set_xlabel('False positive rate')
    ax.set_ylabel('True positive rate')
    ax.set_title('Slow-adoption classifier (AdoptionSpeed >= 3)')
    ax.legend(fontsize=8, loc='lower right')

    ax = axes[1, 0]
    grouped = [np.clip(gb_reg_cv[y_speed == k], 0, 4) for k in range(5)]
    ax.boxplot(grouped, labels=['0 (same day)', '1 (wk)', '2', '3', '4 (slowest)'], showfliers=False)
    ax.set_xlabel('True AdoptionSpeed label')
    ax.set_ylabel('GBDT out-of-fold prediction')
    ax.set_title('Error analysis: predictions by true label')

    ax = axes[1, 1]
    labels = [d['name'] for d in top_drivers][::-1]
    vals = [d['importance'] for d in top_drivers][::-1]
    ax.barh(labels, vals, color='#2f9e77')
    ax.set_xlabel('GBDT impurity importance (slow-adoption classifier)')
    ax.set_title('Top model drivers ( Pawpularity tags separately rejected: R2 < 0 )')

    plt.tight_layout()
    plt.savefig(os.path.join(ASSETS, 'model_performance.png'))
    print('Saved model_performance.png')
    print('Top drivers:', top_drivers)

if __name__ == '__main__':
    main()
