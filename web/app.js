(function () {
  const model = window.PAW_MODEL;
  const breedNames = window.PAW_BREED_NAMES || {};
  const buildSizes = window.PAW_BUILD_SIZES || { totalBytes: 150000 };
  if (!model) {
    document.body.insertAdjacentHTML('afterbegin', '<div style="padding:12px;background:#fee;color:#900">model-data.js missing.</div>');
    return;
  }

  const COAT_HEX = {
    1: ['#3a3f45', '#26292e'],
    2: ['#8d5b3c', '#6e4429'],
    3: ['#d9a13b', '#b88226'],
    4: ['#c9a36a', '#a9834d'],
    5: ['#f4f1ea', '#d8d2c4'],
    6: ['#8d969c', '#6f787e'],
    7: ['#e7d7b5', '#cbb98f']
  };

  const PRESETS = [
    { name: 'Mochi', Type: 2, Breed1: 266, Age: 4, Fee: 0, PhotoAmt: 2, VideoAmt: 0, Gender: 1, Color1: 5, MaturitySize: 1, FurLength: 1, Vaccinated: 1, Dewormed: 1, Sterilized: 0, Health: 1, Quantity: 1, Description: 'Mochi is a shy little boy who hides under the chair when visitors come by. Please give him time.' },
    { name: 'Biscuit', Type: 1, Breed1: 307, Age: 9, Fee: 120, PhotoAmt: 1, VideoAmt: 0, Gender: 1, Color1: 3, MaturitySize: 2, FurLength: 1, Vaccinated: 1, Dewormed: 1, Sterilized: 1, Health: 1, Quantity: 1, Description: 'Biscuit is a senior boy.' },
    { name: 'Luna', Type: 2, Breed1: 266, Age: 14, Fee: 50, PhotoAmt: 5, VideoAmt: 1, Gender: 2, Color1: 6, MaturitySize: 2, FurLength: 1, Vaccinated: 1, Dewormed: 1, Sterilized: 1, Health: 1, Quantity: 1, Description: 'Luna is a bright, affectionate tabby who greets every volunteer at the door. She loves chin scratches, window perches, and quiet evenings. Litter trained and used to other calm cats, Luna would suit an apartment or landed home alike. She has been sterilized, vaccinated and dewormed by our vet partner.' },
    { name: 'Kopi', Type: 1, Breed1: 141, Age: 3, Fee: 0, PhotoAmt: 6, VideoAmt: 2, Gender: 1, Color1: 2, MaturitySize: 2, FurLength: 1, Vaccinated: 1, Dewormed: 1, Sterilized: 0, Health: 1, Quantity: 2, Description: 'Kopi and his sister are playful rescue puppies raised around children and friendly dogs. They are learning basic commands, enjoy puzzle toys, and sleep through the night. Vaccinations started and deworming complete. Adoption includes a starter pack of food and vet record booklet from our shelter team.' },
    { name: 'Nala', Type: 2, Breed1: 266, Age: 48, Fee: 80, PhotoAmt: 3, VideoAmt: 0, Gender: 2, Color1: 1, MaturitySize: 2, FurLength: 2, Vaccinated: 1, Dewormed: 1, Sterilized: 1, Health: 2, Quantity: 1, Description: 'Nala had a small ear injury treated fully. Calm adult cat looking for a quiet home with gentle adopters who appreciate independent companions.' },
    { name: 'Tofu', Type: 1, Breed1: 307, Age: 60, Fee: 300, PhotoAmt: 2, VideoAmt: 0, Gender: 2, Color1: 4, MaturitySize: 3, FurLength: 1, Vaccinated: 0, Dewormed: 1, Sterilized: 0, Health: 3, Quantity: 1, Description: 'Tofu is a big gentle soul recovering from a leg injury. Needs patient adopter.' }
  ];

  let current = JSON.parse(JSON.stringify(PRESETS[1]));
  let breedSelectFilled = false;

  function breedLabel(bid) {
    return (breedNames[bid] ? breedNames[bid] : 'Breed ' + bid) + ' (#' + bid + ')';
  }

  function petSvg(p) {
    const pair = COAT_HEX[p.Color1] || COAT_HEX[2];
    const fur = pair[0], shade = pair[1];
    const isDog = Number(p.Type) === 1;
    const ears = isDog
      ? `<ellipse cx="22" cy="34" rx="10" ry="20" fill="${shade}" transform="rotate(18 22 34)"/><ellipse cx="66" cy="34" rx="10" ry="20" fill="${shade}" transform="rotate(-18 66 34)"/>`
      : `<polygon points="16,36 20,10 36,24" fill="${fur}"/><polygon points="72,36 68,10 52,24" fill="${fur}"/><polygon points="19,31 22,16 32,25" fill="#e7a79c"/><polygon points="69,31 66,16 56,25" fill="#e7a79c"/>`;
    return `<svg viewBox="0 0 88 88" class="pet-svg" aria-label="${p.name || 'Pet'} illustration">
      ${ears}
      <ellipse cx="44" cy="50" rx="28" ry="26" fill="${fur}"/>
      <ellipse cx="36" cy="45" rx="4" ry="5" fill="#1c2422"/><ellipse cx="52" cy="45" rx="4" ry="5" fill="#1c2422"/>
      <circle cx="37" cy="43" r="1.3" fill="#fff"/><circle cx="53" cy="43" r="1.3" fill="#fff"/>
      <ellipse cx="44" cy="54" rx="3.6" ry="2.6" fill="#2b2b2b"/>
      <path d="M40 60 Q44 63 48 60" stroke="#2b2b2b" stroke-width="2" fill="none" stroke-linecap="round"/>
      <path d="M26 71 Q44 80 62 71" stroke="#2f9e77" stroke-width="5" fill="none" stroke-linecap="round"/>
      <circle cx="44" cy="77" r="4.5" fill="#f2c94c"/>
    </svg>`;
  }

  function tagsHtml(p) {
    const typeName = Number(p.Type) === 1 ? 'Dog' : 'Cat';
    const ageStr = Number(p.Age) < 24 ? `${p.Age} mo` : `${(p.Age / 12).toFixed(1)} yr`;
    return `<div class="pet-tags">
      <span class="tag">${typeName}</span>
      <span class="tag">Age ${ageStr}</span>
      <span class="tag">Fee RM ${p.Fee}</span>
      <span class="tag">${p.PhotoAmt} photos</span>
      <span class="tag">${p.VideoAmt} videos</span>
      <span class="tag">${p.Health === 1 ? 'Healthy' : p.Health === 2 ? 'Minor injury' : 'Serious injury'}</span>
    </div>`;
  }

  function initBreedSelect() {
    const sel = document.getElementById('fBreed');
    const ids = Array.from(new Set([...(model.breedList || []), ...PRESETS.map(p => p.Breed1)])).sort((a, b) => a - b);
    sel.innerHTML = ids.map(id => `<option value="${id}">${breedLabel(id)}</option>`).join('');
    breedSelectFilled = true;
  }

  function renderPresetBar() {
    const bar = document.getElementById('presetBar');
    bar.innerHTML = '';
    PRESETS.forEach((p, i) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'chip' + (current.name === p.name ? ' selected' : '');
      btn.textContent = `${p.name} (${p.Type === 1 ? 'Dog' : 'Cat'})`;
      btn.addEventListener('click', () => {
        current = JSON.parse(JSON.stringify(p));
        renderAll();
      });
      bar.appendChild(btn);
    });
  }

  function formToPet() {
    current.Type = Number(document.getElementById('fType').value);
    current.Breed1 = Number(document.getElementById('fBreed').value);
    current.Age = Number(document.getElementById('fAge').value);
    current.Fee = Number(document.getElementById('fFee').value);
    current.PhotoAmt = Number(document.getElementById('fPhoto').value);
    current.VideoAmt = Number(document.getElementById('fVideo').value);
    current.Health = Number(document.getElementById('fHealth').value);
    current.MaturitySize = Number(document.getElementById('fSize').value);
    current.Color1 = Number(document.getElementById('fColor').value);
    current.Vaccinated = document.getElementById('fVacc').checked ? 1 : 0;
    current.Dewormed = document.getElementById('fDew').checked ? 1 : 0;
    current.Sterilized = document.getElementById('fSter').checked ? 1 : 0;
    current.Description = document.getElementById('fDesc').value;
    return current;
  }

  function petToForm() {
    if (!breedSelectFilled) initBreedSelect();
    document.getElementById('fType').value = current.Type;
    if (![...document.getElementById('fBreed').options].some(o => Number(o.value) === Number(current.Breed1))) {
      const opt = document.createElement('option');
      opt.value = current.Breed1;
      opt.textContent = breedLabel(current.Breed1);
      document.getElementById('fBreed').appendChild(opt);
    }
    document.getElementById('fBreed').value = current.Breed1;
    document.getElementById('fAge').value = current.Age;
    document.getElementById('fFee').value = current.Fee;
    document.getElementById('fPhoto').value = current.PhotoAmt;
    document.getElementById('fVideo').value = current.VideoAmt;
    document.getElementById('fHealth').value = current.Health;
    document.getElementById('fSize').value = current.MaturitySize;
    document.getElementById('fColor').value = current.Color1;
    document.getElementById('fVacc').checked = current.Vaccinated === 1;
    document.getElementById('fDew').checked = current.Dewormed === 1;
    document.getElementById('fSter').checked = current.Sterilized === 1;
    document.getElementById('fDesc').value = current.Description || '';
  }

  const DRIVER_LABELS = {
    age_years: 'Age (months)', photo_per5: 'Photo count', photo_ge3: 'Has 3+ photos', photo_zero: 'No photos',
    fee_log: 'Fee amount', fee_free: 'Zero fee', video: 'Video count', quantity: 'Pets per listing', is_cat: 'Species: cat',
    desc_words: 'Story length', desc_empty: 'Empty story', health_1: 'Healthy label', health_2: 'Minor injury', health_3: 'Serious injury',
    ster_1: 'Sterilized', vacc_1: 'Vaccinated', deworm_1: 'Dewormed', gender_1: 'Male gender', gender_2: 'Female gender'
  };

  function renderCoach() {
    const p = current;
    document.getElementById('vAge').textContent = p.Age;
    document.getElementById('vFee').textContent = p.Fee;
    document.getElementById('vPhoto').textContent = p.PhotoAmt;
    document.getElementById('vVideo').textContent = p.VideoAmt;
    document.getElementById('vWords').textContent = (window.PawFeatures.tokenize(p.Description || '')).length;

    document.getElementById('petHero').innerHTML = `
      <div class="pet-avatar">${petSvg(p)}</div>
      <div><div class="pet-name">${p.name || 'Custom pet'}</div>
      <div class="muted small">Synthetic demo profile (generated for testing)</div>${tagsHtml(p)}</div>`;

    const pred = window.PawFeatures.predictPet(model, p);
    document.getElementById('expSpeed').textContent = pred.expSpeed.toFixed(2);
    document.getElementById('slowProb').textContent = (pred.slowProb * 100).toFixed(1) + '%';
    const offset = 157 * (1 - pred.slowProb);
    document.getElementById('gaugeArc').setAttribute('stroke-dashoffset', offset.toFixed(1));
    document.getElementById('gaugeArc').setAttribute('stroke', pred.slowProb > 0.55 ? '#d9684c' : '#2f9e77');

    const br = (model.metrics.slowRate || 0.497) * 100;
    const brPct = br.toFixed(1) + '%';
    const verdict = pred.slowProb >= br / 100 + 0.08
      ? `<strong>Above-average slow-tier risk (${(pred.slowProb*100).toFixed(1)}% vs cohort ${brPct}):</strong> ${p.name}'s profile sits in the higher slow-adoption group. Try the model-tested edits below.`
      : pred.slowProb >= br / 100 - 0.03
        ? `<strong>Near cohort-average risk (${(pred.slowProb*100).toFixed(1)}% vs cohort ${brPct}):</strong> compare listing levers below to find edits the model scores better.`
        : `<strong>Below-average slow-tier risk (${(pred.slowProb*100).toFixed(1)}% vs cohort ${brPct}):</strong> listing signals look favorable; matching support can turn attention into funding.`;
    document.getElementById('coachVerdict').innerHTML = verdict;

    const baseProb = pred.slowProb;
    const levers = [];
    if (Number(p.PhotoAmt) < 4) {
      const r = Object.assign({}, p, { PhotoAmt: 4 });
      const d = window.PawFeatures.predictPet(model, r).slowProb - baseProb;
      levers.push({ label: 'Increase photos to 4+', sub: `From ${p.PhotoAmt} to 4 images`, delta: d, apply: () => { current.PhotoAmt = 4; } });
    }
    if (Number(p.VideoAmt) < 1) {
      const r = Object.assign({}, p, { VideoAmt: 1 });
      const d = window.PawFeatures.predictPet(model, r).slowProb - baseProb;
      levers.push({ label: 'Add 1 short video', sub: 'Show movement and temperament', delta: d, apply: () => { current.VideoAmt = 1; } });
    }
    if (Number(p.Fee) > 0) {
      const nf = Math.round(p.Fee * 0.75);
      const r = Object.assign({}, p, { Fee: nf });
      const d = window.PawFeatures.predictPet(model, r).slowProb - baseProb;
      levers.push({ label: 'Test a sponsored fee waiver', sub: `Lower listed fee RM ${p.Fee} → RM ${nf} (funded by sponsor, not shelter loss)`, delta: d, apply: () => { current.Fee = nf; } });
    }
    const wc = window.PawFeatures.tokenize(p.Description || '').length;
    if (wc < 55) {
      const extra = ' Friendly, curious and affectionate. Enjoys gentle play, routine meals, calm company and daily enrichment. Litter or house trained and ready to meet adopters this weekend.';
      const r = Object.assign({}, p, { Description: (p.Description || '') + extra });
      const d = window.PawFeatures.predictPet(model, r).slowProb - baseProb;
      levers.push({ label: 'Expand temperament story', sub: `Adds ~18 descriptive words about behavior and routine`, delta: d, apply: () => { current.Description = (current.Description || '') + extra; } });
    }
    levers.sort((a, b) => a.delta - b.delta);
    window.__topLevers = levers;

    const lv = document.getElementById('leverList');
    if (!levers.length) {
      lv.innerHTML = '<div class="lever">All suggested levers are already applied — nice work!</div>';
    } else {
      lv.innerHTML = levers.slice(0, 4).map(l => {
        const pp = (l.delta * 100);
        const cls = pp <= -0.05 ? 'pos' : (pp >= 0.05 ? 'neg' : '');
        const txt = (pp > 0 ? '+' : '') + pp.toFixed(2) + ' pp';
        return `<div class="lever"><div><strong>${l.label}</strong><div class="muted tiny">${l.sub}</div></div><div class="lever-impact ${cls}">${txt}</div></div>`;
      }).join('');
    }

    const td = (model.metrics.topDrivers || []).slice(0, 6);
    const maxImp = td.length ? td[0].importance : 1;
    document.getElementById('driversList').innerHTML = td.map(d => {
      let label = DRIVER_LABELS[d.name] || (d.name.startsWith('breed_') ? 'Breed: ' + (breedNames[Number(d.name.slice(6))] || d.name.slice(6)) : d.name.startsWith('txt_') ? 'Story topic #' + d.name.slice(4) : d.name);
      return `<div class="driver-row"><span>${label}</span><div class="driver-bar"><span style="width:${Math.max(3, d.importance / maxImp * 100).toFixed(1)}%"></span></div><span>${(d.importance * 100).toFixed(1)}%</span></div>`;
    }).join('');

    renderSupporterPet();
  }

  function renderAll() {
    petToForm();
    renderPresetBar();
    renderCoach();
  }

  // ---------- Supporter tab ----------
  const poolState = {
    total: 500,
    left: 500,
    petMatched: {},
    lastGiftAt: 0,
    gifts: [],
    donated: 0,
    matched: 0
  };
  let chosenAmt = 25;

  function renderSupporterPet() {
    const el = document.getElementById('supporterPetCard');
    if (!el) return;
    el.innerHTML = `<div class="sp-head"><div class="pet-avatar">${petSvg(current)}</div><div><div class="pet-name">${current.name}</div>${tagsHtml(current)}</div></div>
      <div class="sp-body"><strong>About ${current.name}</strong><div class="sp-story">${(current.Description || '').replace(/</g, '&lt;') || 'No story provided yet.'}</div></div>`;
    updateMatchPreview();
  }

  function currentAmt() {
    const v = Number(document.getElementById('customAmt').value);
    return Math.max(1, Math.min(1000, isNaN(v) ? chosenAmt : v));
  }

  function matchQuote(amt) {
    const petCapLeft = Math.max(0, 100 - (poolState.petMatched[current.name] || 0));
    const match = Math.max(0, Math.min(amt, poolState.left, petCapLeft));
    return { match, petCapLeft };
  }

  function updateMatchPreview() {
    const amt = currentAmt();
    const q = matchQuote(amt);
    let note = '';
    if (poolState.left <= 0) note = '<div class="neg tiny">Daily pool exhausted — hard budget stop prevents overspending. Reset sandbox or raise cap to test again.</div>';
    else if (q.petCapLeft <= 0) note = '<div class="neg tiny">Per-pet daily match cap (RM 100) reached — protecting smaller pets from pool starvation.</div>';
    document.getElementById('poolLeft').textContent = poolState.left.toFixed(0);
    document.getElementById('poolTotalLabel').textContent = poolState.total.toFixed(0);
    document.getElementById('poolBar').style.width = (poolState.total ? (poolState.left / poolState.total * 100) : 0).toFixed(1) + '%';
    document.getElementById('matchPreview').innerHTML = `
      <strong>Your sandbox gift:</strong> RM ${amt} &nbsp;+&nbsp; <strong>Sponsor match:</strong> RM ${q.match.toFixed(0)}
      <div style="font-size:18px;font-weight:800;margin-top:4px;">Total to shelter: RM ${(amt + q.match).toFixed(0)}</div>${note}`;
    const st = document.getElementById('ledgerStats');
    if (st) {
      st.innerHTML = `<span class="stat-pill">Gifts: ${poolState.gifts.length}</span><span class="stat-pill">Gift RM: ${poolState.donated}</span><span class="stat-pill">Matched RM: ${poolState.matched}</span><button type="button" class="chip" id="resetSandboxBtn">Reset sandbox</button>`;
      document.getElementById('resetSandboxBtn').addEventListener('click', () => {
        poolState.left = poolState.total;
        poolState.petMatched = {};
        poolState.lastGiftAt = 0;
        poolState.gifts = [];
        poolState.donated = 0;
        poolState.matched = 0;
        document.getElementById('receiptList').innerHTML = '';
        document.getElementById('cooldownMsg').textContent = '';
        updateMatchPreview();
      });
    }
  }

  function handleDonate() {
    const msg = document.getElementById('cooldownMsg');
    msg.textContent = '';
    if (document.getElementById('website_url').value.trim() !== '') {
      msg.textContent = 'Honeypot triggered: automated bot submission blocked before checkout.';
      return;
    }
    if (poolState.gifts.length >= 5) {
      msg.textContent = 'Per-session limit reached (5 sandbox gifts). Click “Reset sandbox” to test fresh.';
      return;
    }
    const now = Date.now();
    const waitSec = Math.ceil((8000 - (now - poolState.lastGiftAt)) / 1000);
    if (poolState.lastGiftAt && waitSec > 0) {
      msg.textContent = `Rate-limit guard: please wait ${waitSec}s before the next sandbox gift.`;
      return;
    }
    const amt = currentAmt();
    const q = matchQuote(amt);
    poolState.left = Math.max(0, poolState.left - q.match);
    poolState.petMatched[current.name] = (poolState.petMatched[current.name] || 0) + q.match;
    poolState.lastGiftAt = now;
    poolState.donated += amt;
    poolState.matched += q.match;
    const ref = 'SBX-' + String(now).slice(-6);
    poolState.gifts.unshift(ref);
    const li = document.createElement('li');
    li.innerHTML = `<span><strong>${ref}</strong> · ${current.name} (sandbox receipt, $0 charged)</span><span>RM ${amt} + RM ${q.match} match</span>`;
    document.getElementById('receiptList').prepend(li);
    updateMatchPreview();
  }

  // ---------- Cost tab ----------
  function renderCost() {
    const mau = Number(document.getElementById('sMau').value);
    const conv = Number(document.getElementById('sConv').value);
    const gift = Number(document.getElementById('sGift').value);
    document.getElementById('vMau').textContent = mau.toLocaleString();
    document.getElementById('vConv').textContent = conv;
    document.getElementById('vGift').textContent = gift;

    const totalBytes = buildSizes.totalBytes || 200000;
    const gbPer1000 = (totalBytes * 1000) / 1e9;
    const mbPer1000 = gbPer1000 * 1000;
    const cdnPer1000 = gbPer1000 * 0.09;
    const mauMult = mau / 1000;
    const mauCdn = cdnPer1000 * mauMult;
    const donors = Math.round(mau * conv / 100);
    const grossRM = donors * gift;
    const grossUSD = grossRM / 4.40;

    document.getElementById('costTableWrap').innerHTML = `
      <table class="cost-t">
        <thead><tr><th>Component</th><th>Per 1,000 users<br>(free static tier)</th><th>At ${mau.toLocaleString()} users<br>(paid CDN stress test)</th></tr></thead>
        <tbody>
          <tr><td>Model inference compute</td><td>$0.00</td><td>$0.00</td></tr>
          <tr><td>LLM / vector DB / model API calls</td><td>$0.00</td><td>$0.00</td></tr>
          <tr><td>Static hosting</td><td>$0.00</td><td>$0.00 (Pages free tier) / $${mauCdn.toFixed(3)} (paid egress @ $0.09/GB)</td></tr>
          <tr><td>Fresh-download payload volume</td><td>${mbPer1000.toFixed(2)} MB</td><td>${(mbPer1000 * mauMult / 1000).toFixed(2)} GB</td></tr>
          <tr><td><strong>PawBoost platform fee to shelters</strong></td><td><strong>0% ($0.00)</strong></td><td><strong>0% ($0.00)</strong></td></tr>
        </tbody>
      </table>`;

    document.getElementById('marginCallout').innerHTML = `
      <strong>Cost per 1,000 users: $0.00</strong> on static free tiers (even a hypothetical paid-CDN overage is only <strong>$${cdnPer1000.toFixed(4)}</strong> per 1,000 fresh downloads because the entire model + app is ${(totalBytes / 1024).toFixed(1)} KB).<br>
      <span class="small">Illustrative scenario at current sliders: ${donors.toLocaleString()} donors × RM ${gift} ≈ <strong>RM ${grossRM.toLocaleString()} (~$${grossUSD.toFixed(0)} USD)</strong> raised gross for shelters before processor fees. Even at 0 donations, fixed operating cost stays $0 on a free static tier.</span>`;

    const m = model.metrics;
    document.getElementById('modelCard').innerHTML = `
      <strong>Model card (trained on ${m.nTrain.toLocaleString()} starter listings)</strong><br>
      • Speed regression 5-fold CV MAE: <code>${m.speedMaeGb}</code> vs mean baseline <code>${m.speedMaeDummy}</code> (ridge linear: <code>${m.speedMaeRidge}</code>).<br>
      • Slow-adoption ROC-AUC: <code>${m.slowAucGb}</code> (logistic baseline <code>${m.slowAucLogReg}</code>).<br>
      • Honest negative result: Pawpularity's 12 binary composition tags scored CV MAE <code>${m.pawpMaeGb}</code> vs mean baseline <code>${m.pawpMaeDummy}</code> — rejected as a photo-appeal oracle. Pawpularity data is used only as an exploratory negative-result benchmark in the notebook.<br>
      • Inference: 140-tree GBDT exported to plain JSON and evaluated locally in JS. 0 cookies, 0 trackers, 0 external API calls.`;
  }

  // ---------- wiring ----------
  document.querySelectorAll('.tab').forEach(btn => {
    btn.addEventListener('click', () => {
      const t = btn.dataset.tab;
      document.querySelectorAll('.tab').forEach(b => { b.classList.toggle('active', b === btn); b.setAttribute('aria-selected', b === btn ? 'true' : 'false'); });
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.toggle('active', p.id === 'tab-' + t));
      if (t === 'supporter') renderSupporterPet();
      if (t === 'cost') renderCost();
    });
  });

  const inputIds = ['fType', 'fBreed', 'fAge', 'fFee', 'fPhoto', 'fVideo', 'fHealth', 'fSize', 'fColor', 'fVacc', 'fDew', 'fSter', 'fDesc'];
  inputIds.forEach(id => {
    document.getElementById(id).addEventListener('input', () => { formToPet(); renderCoach(); });
    document.getElementById(id).addEventListener('change', () => { formToPet(); renderCoach(); });
  });

  document.getElementById('applyBestBtn').addEventListener('click', () => {
    const levers = (window.__topLevers || []).filter(l => l.delta < 0).slice(0, 3);
    if (!levers.length) levers.push(...(window.__topLevers || []).slice(0, 2));
    levers.forEach(l => l.apply());
    petToForm();
    renderCoach();
  });

  document.getElementById('toSupporterBtn').addEventListener('click', () => {
    document.querySelector('.tab[data-tab="supporter"]').click();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });

  document.querySelectorAll('#amountBtns .chip').forEach(c => {
    c.addEventListener('click', () => {
      document.querySelectorAll('#amountBtns .chip').forEach(x => x.classList.remove('selected'));
      c.classList.add('selected');
      chosenAmt = Number(c.dataset.amt);
      document.getElementById('customAmt').value = chosenAmt;
      updateMatchPreview();
    });
  });
  document.getElementById('customAmt').addEventListener('input', updateMatchPreview);
  document.getElementById('poolBudgetInput').addEventListener('input', e => {
    const v = Math.max(50, Number(e.target.value) || 500);
    poolState.total = v;
    poolState.left = Math.min(poolState.left, v);
    updateMatchPreview();
  });
  document.getElementById('donateBtn').addEventListener('click', handleDonate);

  ['sMau', 'sConv', 'sGift'].forEach(id => document.getElementById(id).addEventListener('input', renderCost));
  document.querySelectorAll('#mauPills .chip').forEach(b => b.addEventListener('click', () => {
    document.getElementById('sMau').value = b.dataset.mau;
    renderCost();
  }));

  renderAll();
})();
