(function (root) {
  const BASE_NAMES = [
    'age_years', 'fee_log', 'fee_free', 'photo_per5', 'photo_ge3', 'photo_zero',
    'video', 'quantity', 'is_cat', 'gender_1', 'gender_2', 'vacc_1', 'deworm_1',
    'ster_1', 'health_1', 'health_2', 'health_3', 'size_1', 'size_2', 'size_3',
    'size_4', 'fur_1', 'fur_2', 'fur_3', 'color_1', 'color_2', 'color_3',
    'color_4', 'color_5', 'color_6', 'color_7', 'desc_words', 'desc_empty'
  ];

  function tokenize(text) {
    const m = (text || '').toLowerCase().match(/[a-z0-9]+/g);
    return m || [];
  }

  function hashToken(t) {
    let h = 0;
    for (let i = 0; i < t.length; i++) {
      h = (h * 31 + t.charCodeAt(i)) % 65521;
    }
    return h;
  }

  function buildFeatures(row, breedList) {
    const age = Number(row.Age || 0);
    const fee = Number(row.Fee || 0);
    const photos = Number(row.PhotoAmt || 0);
    const video = Number(row.VideoAmt || 0);
    const qty = Number(row.Quantity || 0);
    const type = Number(row.Type || 1);
    const gender = Number(row.Gender || 0);
    const vacc = Number(row.Vaccinated || 0);
    const dew = Number(row.Dewormed || 0);
    const ster = Number(row.Sterilized || 0);
    const health = Number(row.Health || 1);
    const size = Number(row.MaturitySize || 0);
    const fur = Number(row.FurLength || 0);
    const color = Number(row.Color1 || 0);
    const breed = Number(row.Breed1 || 0);

    const toks = tokenize(row.Description || '');
    const buckets = new Array(128).fill(0);
    for (const t of toks) {
      const h = hashToken(t);
      const b = h % 128;
      const s = Math.floor(h / 128) % 2 === 0 ? 1 : -1;
      buckets[b] += s;
    }
    let norm = 0;
    for (let i = 0; i < 128; i++) norm += buckets[i] * buckets[i];
    norm = Math.sqrt(norm);
    if (norm < 1) norm = 1;
    for (let i = 0; i < 128; i++) buckets[i] /= norm;

    const x = [
      Math.min(age, 180) / 12,
      Math.log1p(Math.min(fee, 3000)) / 5,
      fee === 0 ? 1 : 0,
      Math.min(photos, 10) / 5,
      photos >= 3 ? 1 : 0,
      photos === 0 ? 1 : 0,
      Math.min(video, 3),
      Math.min(qty, 6) / 2,
      type === 2 ? 1 : 0,
      gender === 1 ? 1 : 0,
      gender === 2 ? 1 : 0,
      vacc === 1 ? 1 : 0,
      dew === 1 ? 1 : 0,
      ster === 1 ? 1 : 0,
      health === 1 ? 1 : 0,
      health === 2 ? 1 : 0,
      health === 3 ? 1 : 0,
      size === 1 ? 1 : 0,
      size === 2 ? 1 : 0,
      size === 3 ? 1 : 0,
      size === 4 ? 1 : 0,
      fur === 1 ? 1 : 0,
      fur === 2 ? 1 : 0,
      fur === 3 ? 1 : 0,
      color === 1 ? 1 : 0,
      color === 2 ? 1 : 0,
      color === 3 ? 1 : 0,
      color === 4 ? 1 : 0,
      color === 5 ? 1 : 0,
      color === 6 ? 1 : 0,
      color === 7 ? 1 : 0,
      Math.min(toks.length, 300) / 100,
      toks.length === 0 ? 1 : 0
    ];

    for (const b of breedList) x.push(breed === b ? 1 : 0);
    return x.concat(buckets);
  }

  function treeValue(t, x) {
    let n = 0;
    while (t.f[n] !== -2) {
      n = x[t.f[n]] <= t.th[n] ? t.l[n] : t.r[n];
    }
    return t.v[n];
  }

  function predictPet(model, row) {
    const x = buildFeatures(row, model.breedList);
    let sReg = model.initReg;
    for (let i = 0; i < model.treesReg.length; i++) sReg += model.lr * treeValue(model.treesReg[i], x);
    let sCls = model.initCls;
    for (let i = 0; i < model.treesCls.length; i++) sCls += model.lr * treeValue(model.treesCls[i], x);
    const expSpeed = Math.min(4, Math.max(0, sReg));
    const slowProb = 1 / (1 + Math.exp(-sCls));
    return { expSpeed, slowProb, x };
  }

  const api = { BASE_NAMES, tokenize, hashToken, buildFeatures, treeValue, predictPet };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.PawFeatures = api;
})(typeof window !== 'undefined' ? window : globalThis);
