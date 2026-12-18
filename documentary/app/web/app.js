// Ummon Hujjatli: upload -> poll job status -> preview & download.
const $ = (id) => document.getElementById(id);
const STEPS = ['upload', 'transcribe', 'timeline', 'research', 'render', 'done'];
const STEP_TEXT = {
  upload: 'Ovoz yuklandi',
  transcribe: 'Ovoz tahlil qilinmoqda (Whisper)…',
  timeline: 'Matn tushunilmoqda: shaxslar, davlatlar, shaharlar…',
  research: 'Haqiqiy rasmlar va manbalar qidirilmoqda…',
  render: 'Video render qilinmoqda…',
  done: 'Video tayyor!',
};
const TYPE_TEXT = { map: 'Xarita', portrait: 'Portret', photo: 'Foto', gallery: 'Kartochkalar', video: 'Video', card: 'Kartochka', number: 'Raqam' };
let jobId = null;
let timer = null;
let lastOutputs = '';

const savedKey = localStorage.getItem('gemini-key');
if (savedKey) $('gemini_key').value = savedKey;

// Drag & drop + file name.
const drop = $('drop');
$('audio').addEventListener('change', () => {
  const f = $('audio').files[0];
  $('drop-text').textContent = f ? `${f.name} (${(f.size / 1e6).toFixed(1)} MB)` : 'Ovoz faylini tanlang';
});
['dragover', 'dragenter'].forEach((e) => drop.addEventListener(e, (ev) => { ev.preventDefault(); drop.classList.add('over'); }));
['dragleave', 'drop'].forEach((e) => drop.addEventListener(e, () => drop.classList.remove('over')));
drop.addEventListener('drop', (ev) => {
  ev.preventDefault();
  if (ev.dataTransfer.files.length) { $('audio').files = ev.dataTransfer.files; $('audio').dispatchEvent(new Event('change')); }
});

$('form').addEventListener('submit', async (ev) => {
  ev.preventDefault();
  if (!$('audio').files.length) return alert('Avval ovoz faylini tanlang.');
  const key = $('gemini_key').value.trim();
  if (key) localStorage.setItem('gemini-key', key); else localStorage.removeItem('gemini-key');
  $('go').disabled = true;
  $('go').textContent = 'Yuklanmoqda…';
  try {
    const res = await fetch('api/jobs', { method: 'POST', body: new FormData($('form')) });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Xato');
    openJob(data.id);
  } catch (e) {
    alert('Yuklashda xato: ' + e.message);
  } finally {
    $('go').disabled = false;
    $('go').textContent = 'YARATISH';
  }
});

$('new-btn').addEventListener('click', () => {
  localStorage.removeItem('last-job');
  jobId = null;
  clearInterval(timer);
  ['status-card', 'result-card', 'scenes-card', 'transcript-card'].forEach((id) => $(id).classList.add('hidden'));
  $('form-card').classList.remove('hidden');
  setStep('upload', false);
});

$('export-btn').addEventListener('click', async () => {
  const other = $('export-btn').dataset.aspect;
  const fd = new FormData();
  fd.append('aspect', other);
  const res = await fetch(`api/jobs/${jobId}/export`, { method: 'POST', body: fd });
  if (!res.ok) return alert((await res.json()).detail || 'Xato');
  poll();
});

function openJob(id) {
  jobId = id;
  localStorage.setItem('last-job', id);
  $('form-card').classList.add('hidden');
  $('status-card').classList.remove('hidden');
  clearInterval(timer);
  poll();
  timer = setInterval(poll, 2500);
}

function setStep(step, running) {
  const idx = STEPS.indexOf(step);
  document.querySelectorAll('#steps li').forEach((li, i) => {
    li.classList.toggle('done', i < idx || (step === 'done'));
    li.classList.toggle('active', i === idx && running);
  });
}

function fmt(t) {
  const m = Math.floor(t / 60), s = Math.floor(t % 60);
  return `${m}:${String(s).padStart(2, '0')}`;
}

async function poll() {
  if (!jobId) return;
  let st;
  try {
    const res = await fetch(`api/jobs/${jobId}`, { cache: 'no-store' });
    if (res.status === 404) { $('new-btn').click(); return; }
    st = await res.json();
  } catch (e) { return; }
  const running = st.status === 'running' || st.status === 'waiting' || st.status === 'queued';
  setStep(st.step, running);
  $('status-title').textContent = st.status === 'error' ? 'Xato yuz berdi' :
    st.status === 'waiting' ? 'Navbatda (boshqa video render qilinmoqda)…' : (STEP_TEXT[st.step] || st.step);
  $('status-sub').textContent = st.status === 'error' ? st.error : (st.filename || '');
  $('bar-fill').style.width = `${Math.round((st.status === 'done' ? 1 : stepFraction(st)) * 100)}%`;
  $('st-duration').textContent = st.duration ? fmt(st.duration) : '–';
  $('st-scenes').textContent = st.shots.length || '–';
  $('st-subjects').textContent = st.mentions.length ? new Set(st.mentions.map((m) => m.qid)).size : '–';
  $('st-media').textContent = st.shots.reduce((n, s) => n + s.media.length, 0) || '–';
  if (st.transcript) {
    $('transcript-card').classList.remove('hidden');
    $('transcript').textContent = st.transcript;
  }
  $('log').textContent = st.log.join('\n');
  renderScenes(st, running);
  const outputs = st.outputs || {};
  const keys = Object.keys(outputs);
  if (keys.length) {
    $('result-card').classList.remove('hidden');
    const aspect = outputs[st.aspect] ? st.aspect : keys[0];
    const name = outputs[aspect];
    const sig = JSON.stringify(outputs) + st.status;
    if (sig !== lastOutputs && st.status === 'done') {
      lastOutputs = sig;
      $('video').src = `api/jobs/${jobId}/file/${name}?t=${Date.now()}`;
    }
    $('dl').href = `api/jobs/${jobId}/file/${name}?download=1`;
    $('dl').textContent = `MP4 yuklab olish (${aspect})`;
    $('credits').href = `api/jobs/${jobId}/file/credits.txt`;
    const other = aspect === '9:16' ? '16:9' : '9:16';
    $('export-btn').dataset.aspect = other;
    if (outputs[other]) {
      $('export-btn').outerHTML = `<a class="btn" id="export-btn" href="api/jobs/${jobId}/file/${outputs[other]}?download=1">${other} MP4 yuklab olish</a>`;
    } else {
      $('export-btn').textContent = `${other} versiyasini yaratish`;
      $('export-btn').disabled = running;
    }
  }
  if (!running) { clearInterval(timer); timer = null; }
  else if (!timer) timer = setInterval(poll, 2500);
}

function stepFraction(st) {
  const idx = Math.max(0, STEPS.indexOf(st.step));
  const w = [0, 0.3, 0.05, 0.15, 0.5];
  let base = 0;
  for (let i = 0; i < idx && i < w.length; i++) base += w[i];
  return Math.min(1, base + (w[idx] || 0) * (st.progress || 0));
}

let scenesSig = '';
function renderScenes(st, running) {
  if (!st.shots.length) return;
  $('scenes-card').classList.remove('hidden');
  const sig = JSON.stringify(st.shots.map((s) => [s.media.map((m) => m.title), s.subjects])) + running + JSON.stringify(st.outputs);
  if (sig === scenesSig) return;
  scenesSig = sig;
  const wide = st.aspect === '16:9';
  const hasVideo = Object.keys(st.outputs || {}).length > 0;
  $('scenes').innerHTML = '';
  st.shots.forEach((s) => {
    const el = document.createElement('div');
    el.className = 'scene' + (wide ? ' wide' : '');
    const img = hasVideo ? `<img loading="lazy" src="api/jobs/${jobId}/file/thumb_${String(s.id).padStart(3, '0')}.jpg?t=${Date.now()}" alt="">` : '';
    el.innerHTML = `${img}<div class="body">
      <div class="meta"><span class="type">${TYPE_TEXT[s.type] || s.type}</span><span>${fmt(s.start)}–${fmt(s.end)}</span></div>
      <div class="subj"></div><div class="txt"></div></div>`;
    el.querySelector('.subj').textContent = s.subjects.join(', ') + (s.stats.length ? '  ·  ' + s.stats.join(', ') : '');
    el.querySelector('.txt').textContent = s.text;
    if (hasVideo) {
      const b = document.createElement('button');
      b.className = 'btn';
      b.textContent = 'Qayta yaratish';
      b.disabled = running;
      b.onclick = async () => {
        b.disabled = true;
        const res = await fetch(`api/jobs/${jobId}/scenes/${s.id}/regenerate`, { method: 'POST' });
        if (!res.ok) alert((await res.json()).detail || 'Xato');
        lastOutputs = '';
        poll();
      };
      el.querySelector('.body').appendChild(b);
    }
    $('scenes').appendChild(el);
  });
}

const last = localStorage.getItem('last-job');
if (last) openJob(last);
