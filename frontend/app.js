
const API_URL = "/estimate";
let history_ = []; // in-memory demo storage — di deployment asli, ganti ke localStorage (lihat catatan di bawah)
let usingDemoMode = false;

const TIERS = [
  {max:1.00, key:'normal',   label:'Normal',   color:'var(--green-normal)'},
  {max:1.10, key:'moderate', label:'Moderate', color:'var(--amber)'},
  {max:1.25, key:'high',     label:'High',     color:'#FF6B4A'},
  {max:1.50, key:'peak',     label:'Peak',     color:'var(--coral)'},
];

function initForm(){
  const jamSelect = document.getElementById('jam');
  for(let h=0;h<24;h++){
    const opt = document.createElement('option');
    opt.value = h;
    opt.innerText = `${String(h).padStart(2,'0')}:00`;
    jamSelect.appendChild(opt);
  }
  jamSelect.value = 17;
  document.getElementById('tanggal').value = '2025-08-15';
}
initForm();

function showScreen(id){
  document.querySelectorAll('.screen').forEach(s=>s.classList.remove('active'));
  document.getElementById(id).classList.add('active');
}
function navTo(id){
  showScreen(id);
  document.querySelectorAll('.navbtn').forEach(b=>b.classList.toggle('active', b.dataset.nav===id));
  if(id==='screen-history') renderHistory();
}

function tierFor(surge){
  for(const t of TIERS){ if(surge <= t.max + 1e-6) return t; }
  return TIERS[TIERS.length-1];
}

function surgeToAngleDeg(surge){
  const clamped = Math.min(Math.max(surge,1.0),1.5);
  return ((clamped-1.0)/0.5)*180; // 0deg = normal start, 180deg = peak end
}

function applyGauge(surge){
  const angle = surgeToAngleDeg(surge);
  document.getElementById('needleGroup').style.transform = `rotate(${angle-90}deg)`;
  const tier = tierFor(surge);
  document.getElementById('gauge-surge-val').innerText = `(${surge.toFixed(2)}×)`;
  const badge = document.getElementById('tier-badge');
  badge.innerText = `● ${tier.label}`;
  badge.style.color = tier.color.startsWith('var') ? getComputedStyle(document.documentElement).getPropertyValue(tier.color.slice(4,-1)) : tier.color;
  badge.style.background = hexAlpha(tier.color, 0.14);
}
function hexAlpha(cssVar, alpha){
  const tmp = document.createElement('div');
  tmp.style.color = cssVar;
  document.body.appendChild(tmp);
  const rgb = getComputedStyle(tmp).color;
  document.body.removeChild(tmp);
  return rgb.replace('rgb', 'rgba').replace(')', `, ${alpha})`);
}

async function fetchPrediction(payload){
  try{
    const response = await fetch(API_URL, {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify(payload)
    });
    if(!response.ok) throw new Error('API error');
    usingDemoMode = false;
    document.getElementById('demoFlag').style.display = 'none';
    return await response.json();
  }catch(err){
    // fallback demo mode — biar UI bisa dicoba tanpa backend FastAPI nyala
    usingDemoMode = true;
    document.getElementById('demoFlag').style.display = 'block';
    return simulatePrediction(payload);
  }
}

function simulatePrediction(payload){
  const baseFare = 10750 + payload.jarak_km * 2675 * (payload.kondisi_lalu_lintas==='macet'?1.35:payload.kondisi_lalu_lintas==='sedang'?1.1:1);
  const crossZone = payload.zona_asal !== payload.zona_tujuan;
  const hour = payload.jam;
  const isRush = (hour>=6&&hour<=8)||(hour>=16&&hour<=18);
  const isNight = hour>=22||hour<=4;
  let demandRatio = 0.9 + (isRush?0.5:0) + (isNight?0.3:0) + (crossZone?0.15:0);
  let surge = 1.00;
  if(demandRatio>=1.5) surge=1.50; else if(demandRatio>=1.2) surge=1.25; else if(demandRatio>=0.8) surge=1.10;
  const mult = crossZone ? 1.02 : 0.98;
  const finalPrice = Math.round(baseFare * mult * surge / 50) * 50;
  return { harga_akhir: finalPrice, base_fare: Math.round(baseFare), multiplier: mult, surge_factor: surge };
}

function buildPayload(overrideJam=null){
  return {
    jarak_km: parseFloat(document.getElementById('jarak_km').value),
    tanggal: document.getElementById('tanggal').value,
    jam: overrideJam !== null ? overrideJam : parseInt(document.getElementById('jam').value),
    kondisi_lalu_lintas: document.getElementById('kondisi_lalu_lintas').value,
    zona_asal: parseInt(document.getElementById('zona_asal').value),
    zona_tujuan: parseInt(document.getElementById('zona_tujuan').value)
  };
}

document.getElementById('prediction-form').addEventListener('submit', async function(e){
  e.preventDefault();
  const payload = buildPayload();
  const btn = document.getElementById('submitBtn');
  btn.disabled = true; btn.innerText = 'Menghitung...';

  const result = await fetchPrediction(payload);
  btn.disabled = false; btn.innerText = 'Hitung harga';
  if(!result) return;

  const rp = n => new Intl.NumberFormat('id-ID',{style:'currency',currency:'IDR',maximumFractionDigits:0}).format(n);
  document.getElementById('final-price').innerText = rp(result.harga_akhir);
  document.getElementById('price-sub').innerText = `${rp(result.base_fare)} base × ${result.multiplier.toFixed(2)} × ${result.surge_factor.toFixed(2)} surge`;
  document.getElementById('bd-base').innerText = rp(result.base_fare);
  document.getElementById('bd-mult').innerText = result.multiplier.toFixed(2) + '×';
  document.getElementById('bd-surge').innerText = result.surge_factor.toFixed(2) + '×';
  applyGauge(result.surge_factor);

  saveToHistory(payload, result.harga_akhir, result.surge_factor);
  showScreen('screen-result');
});

function saveToHistory(inputData, hargaAkhir, surge){
  history_.unshift({
    waktu_input: new Date().toLocaleString('id-ID'),
    tanggal: inputData.tanggal,
    jam: `${String(inputData.jam).padStart(2,'0')}:00`,
    jarak: inputData.jarak_km,
    kondisi: inputData.kondisi_lalu_lintas,
    harga: hargaAkhir,
    surge: surge
  });
  if(history_.length>10) history_.pop();
}

function renderHistory(){
  const list = document.getElementById('history-list');
  list.innerHTML = '';
  if(history_.length===0){
    list.innerHTML = `<div class="empty-state"><div class="ic">🧾</div><p>Belum ada riwayat perhitungan.</p></div>`;
    return;
  }
  const rp = n => new Intl.NumberFormat('id-ID',{style:'currency',currency:'IDR',maximumFractionDigits:0}).format(n);
  history_.forEach(item=>{
    const tier = tierFor(item.surge);
    const el = document.createElement('div');
    el.className = 'receipt';
    el.innerHTML = `
      <div>
        <div class="rprice">${rp(item.harga)}</div>
        <div class="rmeta">${item.jarak} km · ${item.tanggal} ${item.jam} · ${item.kondisi}</div>
      </div>
      <div class="tier-badge" style="color:${tier.color.startsWith('var')?'':tier.color}">${tier.label}</div>
    `;
    list.appendChild(el);
  });
}

async function prepareComparison(){
  const jarak = parseFloat(document.getElementById('jarak_km').value);
  const tanggal = document.getElementById('tanggal').value;
  const jamAwal = parseInt(document.getElementById('jam').value);
  if(!jarak || !tanggal){ alert('Isi jarak km dan tanggal dulu!'); return; }

  const scenarios = [
    {nama:'Jam ini', delta:0},
    {nama:'+2 jam', delta:2},
    {nama:'+4 jam', delta:4}
  ];

  showScreen('screen-compare');
  const container = document.getElementById('compare-container');
  container.innerHTML = '<p class="note">Memproses skenario...</p>';

  const results = await Promise.all(scenarios.map(s=>fetchPrediction(buildPayload((jamAwal+s.delta)%24))));
  container.innerHTML = '';
  const rp = n => new Intl.NumberFormat('id-ID',{style:'currency',currency:'IDR',maximumFractionDigits:0}).format(n);

  let bestIdx = 0;
  results.forEach((r,i)=>{ if(r && r.harga_akhir < results[bestIdx].harga_akhir) bestIdx = i; });

  results.forEach((res,i)=>{
    if(!res) return;
    const tier = tierFor(res.surge_factor);
    const jamTampil = (jamAwal+scenarios[i].delta)%24;
    const card = document.createElement('div');
    card.className = 'compare-card' + (i===bestIdx?' best':'');
    card.innerHTML = `
      <svg class="compare-mini-gauge" viewBox="0 0 220 130">
        <path d="M 20 110 A 90 90 0 0 1 200 110" fill="none" stroke="var(--mist)" stroke-width="20" stroke-linecap="round"/>
        <line x1="110" y1="110" x2="110" y2="34" stroke="${tier.color.startsWith('var')?'#3DBE8B':tier.color}" stroke-width="6" stroke-linecap="round"
          transform="rotate(${surgeToAngleDeg(res.surge_factor)-90} 110 110)"/>
      </svg>
      <div class="compare-info">
        <div class="time">${scenarios[i].nama} · ${String(jamTampil).padStart(2,'0')}:00</div>
        <div class="price">${rp(res.harga_akhir)}</div>
        <div class="tier" style="color:${tier.color.startsWith('var')?'#3DBE8B':tier.color}">${tier.label} · ${res.surge_factor.toFixed(2)}×</div>
      </div>
    `;
    container.appendChild(card);
  });
}