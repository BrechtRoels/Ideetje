// LocalExpert demo: one page, hash routes, no framework.
// Buyer: #/ (start a project), #/project/ID (steps). Expert: #/experts, #/experts/ID.
const view = document.getElementById('view');
let state = { credits: 0, ai_live: true, bundle: 20 };
let selected = {}; // project id -> index of the step on screen

// ---------------------------------------------------------------- helpers
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const rich = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>'); // the AI answers use **bold**
const credits = (n) => `${n} credit${n === 1 ? '' : 's'}`;
const cleanName = (expert) => expert.replace(/\s*\(fictional\)/, '');
const firstName = (expert) => cleanName(expert).split(' ')[0];
const initials = (expert) => cleanName(expert).split(/\s+/).map((w) => w[0]).slice(0, 2).join('').toUpperCase();

const ago = (days) => (days === 0 ? 'today' : days === 1 ? 'yesterday' : `${days} days ago`);
const qualityText = (q) => q && q.updated
  ? `Knowledge updated ${ago(q.days)} · ${q.sourced_notes} note${q.sourced_notes === 1 ? '' : 's'} with sources · ${q.cases} case${q.cases === 1 ? '' : 's'}`
  : 'No knowledge yet';

async function api(path, options = {}) {
  if (options.json !== undefined) {
    options = { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(options.json) };
  }
  const res = await fetch('/api' + path, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = Array.isArray(data.detail) ? 'Please fill in every field.' : data.detail;
    throw new Error(detail || 'Something went wrong.');
  }
  return data;
}

function toast(message) {
  const el = document.getElementById('toast');
  el.textContent = message;
  el.hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => (el.hidden = true), 3200);
}

function renderHeader() {
  const expertSide = (location.hash || '').startsWith('#/experts');
  document.getElementById('top-right').innerHTML = expertSide
    ? '<a href="#/">← Back to my projects</a>'
    : `<a href="#/experts">For experts</a>
       <div class="credits"><span><b>${state.credits}</b> credits</span><button id="buy">Add ${state.bundle}</button></div>`;
  document.getElementById('banner').hidden = state.ai_live;
  const buy = document.getElementById('buy');
  if (buy) buy.onclick = async () => {
    state.credits = (await api('/wallet/buy', { method: 'POST' })).credits;
    renderHeader();
    toast(`${state.bundle} credits added. No real payment in this demo.`);
  };
}

// ---------------------------------------------------------------- buyer: start
async function home() {
  const [examples, projects] = await Promise.all([api('/examples'), api('/projects')]);
  view.innerHTML = `
    <section class="hero">
      <div class="eyebrow">For consultancies</div>
      <h1>Find the expertise your team is missing</h1>
      <p>Describe the engagement and who is on your team. We compare the two, show the gaps, and suggest the outside experts who can fill them.</p>
      <form class="start" id="start">
        <label for="title">The engagement</label>
        <input id="title" placeholder="Help a Dutch retail chain open stores in Belgium" autocomplete="off" maxlength="200">
        <label for="team">Your team and what each person knows</label>
        <textarea id="team" rows="3" maxlength="2000" placeholder="One person per line, for example&#10;Anna: retail strategy in the Netherlands&#10;Ben: project management"></textarea>
        <button class="btn" id="go">Find my gaps</button>
      </form>
      <div class="chips"><span class="small muted">Example engagements:</span>${examples.map((e, i) => `<button class="chip" data-i="${i}">${esc(e.title)}</button>`).join('')}</div>
    </section>
    ${projects.length ? `<h3>Your engagements</h3>${projects.map((p) => `
      <a class="card project" href="#/project/${p.id}">
        <div class="row spread"><b>${esc(p.title)}</b>
          <span class="small muted">${p.filled} of ${p.gaps} gaps filled · ${credits(p.spent)} spent</span></div>
        <div class="bar"><i style="width:${p.gaps ? (100 * p.filled) / p.gaps : 0}%"></i></div>
      </a>`).join('')}` : ''}`;

  document.getElementById('start').onsubmit = async (e) => {
    e.preventDefault();
    const title = document.getElementById('title').value.trim();
    const team = document.getElementById('team').value.trim();
    if (title.length < 3) return toast('Tell us your project first.');
    const button = document.getElementById('go');
    button.disabled = true;
    button.textContent = 'Comparing your team with the engagement…';
    try {
      const { id } = await api('/projects', { json: { title, team } });
      location.hash = '#/project/' + id;
    } catch (err) {
      toast(err.message);
      button.disabled = false;
      button.textContent = 'Find my gaps';
    }
  };
  document.querySelectorAll('.hero .chip').forEach((c) => (c.onclick = () => {
    document.getElementById('title').value = examples[c.dataset.i].title;
    document.getElementById('team').value = examples[c.dataset.i].team;
  }));
}

// ---------------------------------------------------------------- buyer: project phases
const ratingHtml = (e) => (e.rating ? `<span class="stars">★ ${Number(e.rating).toFixed(1)}</span> <span class="muted">(${e.reviews})</span>` : '');

// Five stars under an answer; a click saves the rating, then a short review can be added.
const rateHtml = (a) => `<div class="rate" data-q="${a.question_id}" data-my="${a.my_rating || 0}">
  <span class="small muted">${a.my_rating ? 'Your rating' : 'Rate this answer'}</span>
  ${[1, 2, 3, 4, 5].map((n) => `<button type="button" class="star ${n <= (a.my_rating || 0) ? 'on' : ''}" data-s="${n}" aria-label="${n} stars">★</button>`).join('')}
  <span class="rate-extra"></span></div>`;

function bindRate(root) {
  root.querySelectorAll('.rate').forEach((el) => {
    const extra = el.querySelector('.rate-extra');
    let comment = '';
    const save = async (rating) => {
      try { await api(`/questions/${el.dataset.q}/review`, { json: { rating, comment } }); return true; }
      catch (err) { toast(err.message); return false; }
    };
    el.querySelectorAll('.star').forEach((star) => {
      star.onclick = async () => {
        const rating = Number(star.dataset.s);
        if (!(await save(rating))) return;
        el.dataset.my = rating;
        el.querySelectorAll('.star').forEach((x) => x.classList.toggle('on', Number(x.dataset.s) <= rating));
        extra.innerHTML = '<input class="rate-text" placeholder="Add a short review (optional)" maxlength="300"><button type="button" class="btn small ghost">Send</button>';
        const input = extra.querySelector('input');
        extra.querySelector('button').onclick = async () => {
          comment = input.value.trim();
          if (await save(Number(el.dataset.my))) extra.innerHTML = '<span class="small muted">Thanks for your review.</span>';
        };
        input.focus();
      };
    });
  });
}

// One paid answer: who answered, why that expert fits, the answer and what it cost.
function answerHtml(a) {
  const refs = a.sources && a.sources.length
    ? `<details><summary>Based on ${a.sources.length} of ${esc(firstName(a.expert))}'s notes</summary>${a.sources.map((s) =>
        `<p><b>[${s.n}]</b> ${esc(s.text.slice(0, 150))}…</p>`).join('')}</details>` : '';
  return `<div class="by"><span class="avatar sm">${esc(initials(a.expert))}</span>
      <div><b>${esc(cleanName(a.expert))}</b> <span class="muted">· ${esc(a.region)}</span> ${ratingHtml(a)}
      ${a.why ? `<div class="why">${esc(a.why)}</div>` : ''}</div></div>
    <div class="text">${rich(a.answer)}</div>${refs}
    <div class="meta">${[
      credits(a.credits),
      a.confidence ? `Confidence: ${esc(a.confidence)}` : '',
      a.outside ? '<span class="flag warn">Outside this expert\'s expertise</span>' : '',
      a.check_advised ? '<span class="flag">Expert check advised</span>' : '',
      a.answered_by && a.answered_by !== 'Platform agent' ? esc(a.answered_by) : '',
      a.mode === 'demo' ? 'demo answer, no AI' : '',
    ].filter(Boolean).join(' · ')}</div>
    ${a.question_id ? rateHtml(a) : ''}`;
}

// One suggested expert for a gap: who, where, rating, why, a review quote, and a Select toggle.
const expertCardHtml = (e) => `<div class="choice ${e.selected ? 'picked' : ''}" data-pack="${e.pack_id}">
  <span class="avatar sm">${esc(initials(e.expert))}</span>
  <div class="who"><b>${esc(cleanName(e.expert))}</b> <span class="muted">· ${esc(e.region)}</span> ${ratingHtml(e)}
    <div class="why">${esc(e.why)}</div>
    ${e.quote ? `<div class="quote">“${esc(e.quote.comment)}” <span class="muted">— ${esc(e.quote.author)}</span></div>` : ''}
    <div class="small muted note-price">${credits(e.price)} per question · <a href="#" data-cv="${e.pack_id}">View CV</a></div></div>
  <button type="button" class="btn small pick ${e.selected ? '' : 'ghost'}">${e.selected ? 'Selected ✓' : 'Select'}</button></div>`;

// Earlier answers; a question answered by several experts is shown once.
const historyHtml = (history) => history.map((h, i) =>
  `${i && history[i - 1].question === h.question ? '' : `<div class="msg q">${esc(h.question)}</div>`}
   <div class="msg a">${answerHtml(h)}</div>`).join('');

async function projectPage(id) {
  const project = await api('/projects/' + id);
  const phase = project.phases[0]; // all needs of an engagement sit in one row
  const needs = phase ? phase.needs : [];
  const mode = selected[id] === 'experts' ? 'experts' : 'gaps';

  const gaps = needs.filter((n) => !n.covered_by);
  const covered = needs.filter((n) => n.covered_by);
  const filled = gaps.filter((n) => n.selected.length).length;
  const chosen = gaps.flatMap((n) => n.experts.filter((e) => e.selected).map((e) => ({ n, e })));
  const team = project.team.split('\n').map((l) => l.split(/[:,(–—]| - /)[0].trim()).filter(Boolean);

  const gapHtml = (n) => {
    const names = n.experts.filter((e) => e.selected).map((e) => firstName(e.expert)).join(', ');
    const tag = n.selected.length
      ? `<span class="tag">Filled · ${esc(names)}</span>`
      : `<span class="tag warn">${n.experts.length ? `${n.experts.length} expert${n.experts.length > 1 ? 's' : ''}` : 'No expert yet'}</span>`;
    const panel = n.experts.length
      ? n.experts.map(expertCardHtml).join('')
      : `<p class="small muted">${n.requested
          ? 'Thanks. Experts now see that someone is waiting for this.'
          : `Nobody on the platform covers this yet. <button class="btn small ghost" data-request="${n.id}">I need an expert for this</button>`}</p>`;
    return `<div class="need gap"><span class="mark ${n.selected.length ? 'ok' : ''}">${n.selected.length ? '✓' : '!'}</span><b>${esc(n.name)}</b>${tag}</div>
      <div class="panel" data-need="${n.id}">${panel}</div>`;
  };

  const gapsView = () => `
    <div class="card">
      <h2>Gaps in your expertise</h2>
      <p class="muted">${gaps.length ? 'Select the outside experts you want to bring in. Selecting is free.' : 'Your team covers everything this engagement needs.'}</p>
      <div class="needs">${gaps.map(gapHtml).join('')}</div>
      <div class="foot">
        <span class="small muted">${filled} of ${gaps.length} gaps filled</span>
        <button class="btn" id="next" ${chosen.length ? '' : 'disabled'}>Continue with ${chosen.length} expert${chosen.length === 1 ? '' : 's'} →</button>
      </div>
    </div>`;

  const expertsView = () => `
    <div class="card">
      <p class="small"><a href="#" class="back">← Back to the gaps</a></p>
      <h2>Your experts</h2>
      <p class="muted">The outside experts you selected. Ask them what you need and pay per answer.</p>
      ${chosen.map(({ n, e }) => `
        <div class="lineup" data-need="${n.id}" data-pack="${e.pack_id}" data-why="${esc(e.why)}">
          <div class="by"><span class="avatar sm">${esc(initials(e.expert))}</span>
            <div><b>${esc(cleanName(e.expert))}</b> <span class="muted">· ${esc(e.region)}</span> ${ratingHtml(e)}
              <div class="small muted">Fills <b>${esc(n.name)}</b> · <a href="#" data-cv="${e.pack_id}">View CV</a></div></div></div>
          <div class="chat">${historyHtml(n.history.filter((h) => h.expert === e.expert))}</div>
          <form class="ask"><input placeholder="Ask ${esc(firstName(e.expert))} a question" autocomplete="off">
            <button class="btn small">Ask · ${credits(e.price)}</button></form>
        </div>`).join('') || '<p class="muted">No experts selected yet.</p>'}
      ${gaps.length - filled ? `<p class="small muted" style="margin-top:14px">${gaps.length - filled} gap${gaps.length - filled > 1 ? 's are' : ' is'} still open. <a href="#" class="back">Back to the gaps</a></p>` : ''}
      <div class="foot"><span class="small muted">${credits(project.spent)} spent</span>
        ${chosen.length ? '<button class="btn ghost small" id="own-ai">Use from your own AI</button>' : ''}</div>
    </div>`;

  view.innerHTML = `
    <p class="small"><a href="#/">← My engagements</a></p>
    <div class="eyebrow">Consultancy engagement · gap analysis</div>
    <h1>${esc(project.title)}</h1>
    <div class="card brief">
      <div class="brief-row"><span class="label">Your team</span>
        <div class="chips">${team.map((t) => `<span class="tag grey">${esc(t)}</span>`).join('') || '<span class="muted small">No team given</span>'}</div></div>
      ${covered.length ? `<div class="brief-row"><span class="label">Covers</span>
        <div class="chips">${covered.map((n) => `<span class="covered"><span class="mark ok">✓</span>${esc(n.name)} <span class="muted">· ${esc(n.covered_by)}</span></span>`).join('')}</div></div>` : ''}
    </div>
    ${mode === 'experts' ? expertsView() : gapsView()}`;

  const go = (m) => { selected[id] = m; projectPage(id); window.scrollTo(0, 0); };
  // The CV window can select an expert too; it calls this and the page redraws.
  cvSelect = async (needId, packId, on) => {
    await api(`/needs/${needId}/select`, { json: { pack_id: Number(packId), selected: on } });
    const y = window.scrollY; await projectPage(id); window.scrollTo(0, y);
  };
  const redraw = async () => { const y = window.scrollY; await projectPage(id); window.scrollTo(0, y); };
  bindRate(view);
  const next = document.getElementById('next');
  if (next) next.onclick = () => go('experts');
  const ownAi = document.getElementById('own-ai');
  if (ownAi) ownAi.onclick = () => openConnector(id);
  document.querySelectorAll('.back').forEach((b) => (b.onclick = (e) => { e.preventDefault(); go('gaps'); }));
  document.querySelectorAll('[data-request]').forEach((b) => (b.onclick = async () => {
    await api(`/needs/${b.dataset.request}/request`, { method: 'POST' });
    redraw();
  }));

  // Select or unselect an expert for a gap. Free: nothing is asked or paid yet.
  document.querySelectorAll('.panel[data-need] .pick').forEach((b) => (b.onclick = async () => {
    const card = b.closest('.choice');
    try {
      await api(`/needs/${b.closest('.panel').dataset.need}/select`, { json: { pack_id: Number(card.dataset.pack), selected: !card.classList.contains('picked') } });
    } catch (err) { return toast(err.message); }
    redraw();
  }));

  // In "Your experts": ask a selected expert a question (this is where credits are spent).
  document.querySelectorAll('.lineup').forEach((box) => {
    const form = box.querySelector('form');
    form.onsubmit = async (e) => {
      e.preventDefault();
      const input = form.querySelector('input');
      const question = input.value.trim();
      if (!question) return;
      const button = form.querySelector('button');
      const label = button.textContent;
      button.disabled = true;
      button.textContent = 'Answering…';
      try {
        const r = await api(`/phases/${phase.id}/ask`, { json: {
          question, pack_id: Number(box.dataset.pack), why: box.dataset.why, need_id: Number(box.dataset.need),
        } });
        state.credits = r.credits;
        renderHeader();
        redraw();
      } catch (err) {
        toast(err.message);
        button.disabled = false;
        button.textContent = label;
      }
    };
  });
}

// ---------------------------------------------------------------- expert: overview
async function experts() {
  const [packs, data] = await Promise.all([api('/packs?all=true'), api('/earnings')]);
  const earned = data.packs.reduce((sum, p) => sum + p.earned, 0);
  const asked = data.packs.reduce((sum, p) => sum + p.asked, 0);
  view.innerHTML = `
    <div class="row spread"><div><h1>Share what you know</h1>
      <p class="muted">Write your knowledge down once, in the tools you already use. People pay per answer when their project needs your subject. <a href="/api/standard/starter-kit">Download the starter kit</a></p></div>
      <button class="btn" id="new">Add my knowledge</button></div>
    <div class="card" id="form" hidden>
      <h2>New knowledge pack</h2>
      <form class="form-grid" id="create" style="margin-top:12px">
        <div class="wide"><label>What is it about?</label><input name="title" placeholder="Renting out a holiday home in the Ardennes" required></div>
        <div><label>Your name</label><input name="expert" required></div>
        <div><label>Region</label><input name="region" placeholder="Ardennes, Belgium" required></div>
        <div><label>Subject</label><input name="topic" placeholder="Tourism rules" required></div>
        <div><label>Price per question (credits)</label><input name="price" type="number" min="1" max="50" value="2" required></div>
        <div class="wide"><label>Why are you the expert?</label><input name="credential" placeholder="Rented out holiday homes in Durbuy for 12 years and advise other owners"></div>
        <div class="wide"><label>Short description</label><textarea name="description" placeholder="Who is this for and what does it cover?"></textarea></div>
        <div class="wide"><button class="btn">Create</button></div>
      </form>
    </div>
    <div class="stats">
      <div class="card stat"><b>${earned}</b><span class="muted">credits earned</span></div>
      <div class="card stat"><b>${asked}</b><span class="muted">question${asked === 1 ? '' : 's'} answered</span></div>
      <div class="card stat"><b>${data.wanted.length}</b><span class="muted">${data.wanted.length === 1 ? 'question' : 'questions'} waiting for an expert</span></div>
    </div>
    ${data.wanted.length ? `<div class="card"><h3>Questions nobody could answer yet</h3>
      ${data.wanted.map((w) => `<div class="wanted"><span><b>${esc(w.question)}</b></span><span class="small muted">${esc(w.project)} · ${esc(w.phase)}</span></div>`).join('')}</div>` : ''}
    <div class="card"><h3>Knowledge packs</h3>
      <table><thead><tr><th>Pack</th><th class="num">Price</th><th class="num">Rating</th><th class="num">Questions</th><th>Status</th><th></th></tr></thead>
      <tbody>${packs.map((p) => `<tr>
        <td><b>${esc(p.title)}</b><br><span class="small muted">${esc(cleanName(p.expert))} · ${esc(p.region)}</span></td>
        <td class="num">${p.price}</td><td class="num">${p.rating ? `<span class="stars">★ ${p.rating.toFixed(1)}</span> <span class="muted">(${p.reviews})</span>` : '–'}</td><td class="num">${p.asked}</td>
        <td><span class="tag ${p.published ? '' : 'grey'}">${p.published ? 'Live' : 'Draft'}</span></td>
        <td><a href="#/experts/${p.id}">Open</a></td></tr>`).join('')}</tbody></table></div>
    <div class="card"><h3>What people asked lately</h3>
      ${data.recent.length ? `<table><tbody>${data.recent.map((q) => `<tr><td>${esc(q.question)}</td>
        <td class="small muted">${esc(q.title)}</td><td class="num">${credits(q.credits)}</td></tr>`).join('')}</tbody></table>`
      : '<p class="muted">No questions yet.</p>'}</div>`;
  document.getElementById('new').onclick = () => { document.getElementById('form').hidden = false; };
  document.getElementById('create').onsubmit = async (e) => {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.target));
    body.price = Number(body.price);
    try {
      const { id } = await api('/packs', { json: body });
      location.hash = '#/experts/' + id;
    } catch (err) { toast(err.message); }
  };
}

// ---------------------------------------------------------------- expert: one pack
async function expertPack(id) {
  const [pack, history] = await Promise.all([api('/packs/' + id), api(`/packs/${id}/interview`)]);
  const answered = history.filter((h) => h.answer);
  const open = history.find((h) => !h.answer);
  view.innerHTML = `
    <p class="small"><a href="#/experts">← All packs</a></p>
    <div class="row spread">
      <div><h1>${esc(pack.title)}</h1>
        <p class="muted">${esc(pack.region)} · ${esc(pack.topic)} · ${credits(pack.price)} per question · ${pack.passages} notes · <a href="#" data-cv="${pack.id}">View CV</a></p></div>
      <div class="row"><span class="tag ${pack.published ? '' : 'grey'}">${pack.published ? 'Live' : 'Draft'}</span>
        <button class="btn" id="publish">${pack.published ? 'Take offline' : 'Go live'}</button></div>
    </div>
    <div class="two">
      <div class="card">
        <h3>Your pack</h3>
        <p class="small muted">${esc(qualityText(pack.quality))}</p>
        <ul class="checklist">${pack.check.map((c) => `<li class="${c.level}"><span>${c.level === 'ok' ? '✓' : c.level === 'fix' ? '!' : '•'}</span>${c.level === 'fix' ? '<b>Fix:</b> ' : ''}${esc(c.text)}</li>`).join('')}</ul>
        <table class="files"><tbody>${pack.files.map((f) => `<tr><td>${esc(f.path)}</td><td class="num small muted">${f.valid_until ? `valid until ${esc(f.valid_until)}` : ''}</td></tr>`).join('')}</tbody></table>
        <a class="btn small ghost" href="/api/packs/${pack.id}/download" style="margin-top:12px">Download pack (.zip)</a>
      </div>
      <div class="card">
        <h3>Work in your own tools</h3>
        <p class="small muted">Keep writing where you already write. The platform only needs the pack format. <a href="/api/standard/starter-kit">Starter kit</a></p>
        <div class="way"><b>Upload</b><span class="small muted">A whole pack (.zip) or one document: PDF, Word, .txt or .md</span>
          <input type="file" id="file" accept=".zip,.pdf,.docx,.txt,.md"></div>
        <div class="way"><b>Sync a folder</b><span class="small muted">A Drive, SharePoint, OneDrive or Git folder on this computer</span>
          <form id="sync" class="inline"><input id="folder" value="${esc(pack.sync_path)}" placeholder="/Users/you/My expert pack"><button class="btn small">Sync now</button></form></div>
        <div class="way"><b>Your own agent</b><span class="small muted">Questions go to your agent as a standard question packet${pack.agent_url ? '' : ` · <a href="#" id="demo-agent">use the demo agent</a>`}</span>
          <form id="agent" class="inline"><input id="agent-url" value="${esc(pack.agent_url)}" placeholder="https://your-agent.example/ask"><button class="btn small">Save</button></form>
          ${pack.agent_url ? '<button class="btn small ghost" id="test-agent">Test the connection</button> <button class="btn small ghost" id="stop-agent">Disconnect</button>' : ''}</div>
      </div>
    </div>
    <div class="card" style="margin-top:16px">
      <h3>Or just answer questions</h3>
      <p class="small muted">The interviewer asks one question at a time. Every answer is saved in knowledge/interview.md.</p>
      <div class="chat">${answered.map((h) =>
        `<div class="msg a">${esc(h.question)}</div><div class="msg q">${esc(h.answer)}</div>`).join('')}
        ${open ? `<div class="msg a">${esc(open.question)}</div>` : ''}</div>
      ${open
        ? `<form id="answer"><textarea id="text" placeholder="Answer as you would explain it to a client"></textarea>
           <button class="btn small" style="margin-top:8px">Save and next question</button></form>`
        : `<button class="btn ghost small" id="start">${answered.length ? 'Continue the interview' : 'Start the interview'}</button>`}
    </div>
    <div class="card" style="margin-top:16px"><h3>Reviews ${pack.rating ? `<span class="stars">★ ${pack.rating.toFixed(1)}</span> <span class="muted">(${pack.reviews})</span>` : ''}</h3>
      ${pack.review_list.length ? pack.review_list.map((r) => `<div class="review"><span class="stars">${'★'.repeat(r.rating)}${'☆'.repeat(5 - r.rating)}</span>
        <div>${r.comment ? esc(r.comment) : '<span class="muted">No comment</span>'} <span class="muted small">— ${esc(r.author)}</span></div></div>`).join('')
        : '<p class="small muted">No reviews yet. Buyers rate each answer they pay for.</p>'}</div>`;

  document.getElementById('publish').onclick = async () => {
    try {
      await api(`/packs/${id}/publish`, { json: { published: !pack.published } });
      expertPack(id);
    } catch (err) { toast(err.message); }
  };
  document.getElementById('file').onchange = async (e) => {
    const body = new FormData();
    body.append('file', e.target.files[0]);
    try {
      const r = await api(`/packs/${id}/upload`, { method: 'POST', body });
      toast(r.kind === 'pack' ? `Pack uploaded: ${r.files} files. See the check.` : `Added as ${r.path}.`);
      expertPack(id);
    } catch (err) { toast(err.message); }
  };
  document.getElementById('sync').onsubmit = async (e) => {
    e.preventDefault();
    try {
      const r = await api(`/packs/${id}/sync`, { json: { path: document.getElementById('folder').value.trim() } });
      toast(`Synced ${r.files} files.`);
      expertPack(id);
    } catch (err) { toast(err.message); }
  };
  const saveAgent = async (url) => {
    try { await api(`/packs/${id}/agent`, { json: { url } }); toast(url ? 'Your agent now answers for this pack.' : 'Disconnected. The platform agent answers again.'); expertPack(id); }
    catch (err) { toast(err.message); }
  };
  document.getElementById('agent').onsubmit = (e) => { e.preventDefault(); saveAgent(document.getElementById('agent-url').value.trim()); };
  const demoAgent = document.getElementById('demo-agent');
  if (demoAgent) demoAgent.onclick = (e) => { e.preventDefault(); saveAgent(`${location.origin}/demo/own-agent/${id}`); };
  const stopAgent = document.getElementById('stop-agent');
  if (stopAgent) stopAgent.onclick = () => saveAgent('');
  const testAgent = document.getElementById('test-agent');
  if (testAgent) testAgent.onclick = async () => {
    testAgent.disabled = true; testAgent.textContent = 'Testing…';
    try {
      const r = await api(`/packs/${id}/agent/test`, { method: 'POST' });
      toast(r.ok ? 'Your agent answered in the standard format.' : `Your agent answered, but is missing: ${r.missing.join(', ')}.`);
    } catch (err) { toast(err.message); }
    testAgent.disabled = false; testAgent.textContent = 'Test the connection';
  };
  const step = async (answer, button) => {
    button.disabled = true;
    button.textContent = 'Thinking of the next question…';
    try {
      await api(`/packs/${id}/interview`, { json: { answer } });
    } catch (err) { toast(err.message); }
    expertPack(id);
  };
  const start = document.getElementById('start');
  if (start) start.onclick = () => step('', start);
  const form = document.getElementById('answer');
  if (form) form.onsubmit = (e) => {
    e.preventDefault();
    const text = document.getElementById('text').value.trim();
    if (text) step(text, form.querySelector('button'));
  };
}

// ---------------------------------------------------------------- expert CV
// A full CV in a window, so a buyer can check an expert before selecting them.
let cvSelect = null; // set by the engagement page

async function openCv(packId, needId, picked) {
  const modal = document.getElementById('modal');
  const sheet = document.getElementById('sheet');
  sheet.innerHTML = '<p class="muted">Loading the CV…</p>';
  modal.hidden = false;
  document.body.classList.add('locked');
  let d;
  try { d = await api(`/packs/${packId}/cv`); } catch (err) { sheet.innerHTML = `<p>${esc(err.message)}</p>`; return; }
  const cv = d.cv;
  const list = (items) => (items || []).map((x) => `<li>${esc(x)}</li>`).join('');
  const checks = d.checks
    ? `<div class="checks"><span>✓ Identity checked</span><span>✓ Diplomas checked</span><span>✓ ${d.checks.references} references checked</span><span class="muted">Checked by the platform · ${esc(d.checks.checked)}</span></div>`
    : '<div class="checks none">Not checked by the platform yet</div>';
  sheet.innerHTML = `
    <button class="close" aria-label="Close">×</button>
    <div class="cv-head">
      <span class="avatar lg">${esc(initials(d.expert))}</span>
      <div class="cv-id"><h2>${esc(cleanName(d.expert))}</h2>
        <div>${esc(cv ? cv.headline : d.topic)}</div>
        <div class="small muted">${esc(cv ? cv.location : d.region)}${cv ? ` · ${esc(cv.languages.join(', '))}` : ''}</div></div>
      <div class="cv-meta">${ratingHtml(d) || '<span class="muted small">No reviews yet</span>'}
        <div class="small muted">${credits(d.price)} per question</div>
        ${cv ? `<div class="small muted">${cv.years} years of experience</div>` : ''}</div>
    </div>
    ${checks}
    <div class="quality small muted">${esc(qualityText(d.quality))}${d.own_agent ? ' · answers through the expert\'s own agent' : ''}</div>
    ${cv ? `
      <div class="highlights">${cv.highlights.map((h) => `<div>${esc(h)}</div>`).join('')}</div>
      <h3>About</h3><p>${esc(cv.summary)}</p>
      <h3>Experience</h3>
      <div class="timeline">${cv.experience.map((x) => `
        <div class="job"><div class="when">${esc(x.from)} – ${esc(x.to)}</div>
          <div><b>${esc(x.role)}</b><div class="small muted">${esc(x.org)} · ${esc(x.place)}</div><ul>${list(x.points)}</ul></div></div>`).join('')}</div>
      <h3>Selected engagements</h3>
      <div class="projects">${cv.projects.map((x) => `
        <div class="proj"><b>${esc(x.title)}</b><div class="small muted">${esc(x.client)} · ${esc(x.year)}</div><p>${esc(x.result)}</p></div>`).join('')}</div>
      <div class="cv-cols">
        <div><h3>Education</h3><ul>${cv.education.map((x) => `<li>${esc(x.degree)}<span class="muted"> · ${esc(x.school)}, ${esc(x.year)}</span></li>`).join('')}</ul></div>
        <div><h3>Certifications</h3><ul>${list(cv.certifications)}</ul><h3>Memberships</h3><ul>${list(cv.memberships)}</ul></div>
      </div>
      <h3>Skills</h3><div class="chips">${cv.skills.map((x) => `<span class="tag grey">${esc(x)}</span>`).join('')}</div>`
      : `<h3>About</h3><p>${esc(d.credential || 'This expert has not added a CV yet.')}</p>`}
    ${d.review_list.length ? `<h3>Reviews</h3>${d.review_list.map((r) => `<div class="review"><span class="stars">${'★'.repeat(r.rating)}${'☆'.repeat(5 - r.rating)}</span>
      <div>${esc(r.comment)} <span class="muted small">— ${esc(r.author)}</span></div></div>`).join('')}` : ''}
    <div class="cv-foot">
      <span class="small muted">Demo CV. The person and everything in it are invented.</span>
      ${needId && cvSelect ? `<button class="btn ${picked ? 'ghost' : ''}" id="cv-select">${picked ? 'Unselect' : `Select ${esc(firstName(d.expert))}`}</button>` : ''}
    </div>`;
  sheet.querySelector('.close').onclick = closeCv;
  const pick = document.getElementById('cv-select');
  if (pick) pick.onclick = async () => {
    try { await cvSelect(needId, packId, !picked); closeCv(); } catch (err) { toast(err.message); }
  };
}

// ---------------------------------------------------------------- the consultancy's own AI
async function openConnector(projectId) {
  const modal = document.getElementById('modal');
  const sheet = document.getElementById('sheet');
  sheet.innerHTML = '<p class="muted">Making a key…</p>';
  modal.hidden = false;
  document.body.classList.add('locked');
  let k;
  try { k = await api(`/projects/${projectId}/key`, { method: 'POST' }); } catch (err) { sheet.innerHTML = `<p>${esc(err.message)}</p>`; return; }
  const mcp = `claude mcp add localexpert -e LOCALEXPERT_KEY=${k.key} -- python3 "${k.connector}"`;
  const curl = `curl -X POST ${location.origin}/api/v1/ask \\\n  -H "X-Access-Key: ${k.key}" -H "Content-Type: application/json" \\\n  -d '{"expert": "Sophie", "question": "Is a 3-year break realistic?", "brief": "First store, landlord asks 9 years"}'`;
  sheet.innerHTML = `
    <button class="close" aria-label="Close">×</button>
    <h2>Use your experts from your own AI</h2>
    <p class="muted">Ask the ${k.experts} expert${k.experts === 1 ? '' : 's'} you selected from the AI Brain, Claude Code or any tool that supports MCP. Same experts, same credits. Every answer says how confident it is and whether to have the expert check it.</p>
    <h3>1. Add the connector once</h3>
    <div class="code"><pre>${esc(mcp)}</pre><button class="btn small ghost" data-copy="${esc(mcp)}">Copy</button></div>
    <h3>2. Ask in your own words</h3>
    <p>“Which experts do we have on this engagement?” or “Ask Sophie whether a 3-year tenant break is realistic. Brief: first store, the landlord asks 9 years.”</p>
    <h3>Or call it from your own code</h3>
    <div class="code"><pre>${esc(curl)}</pre><button class="btn small ghost" data-copy="${esc(curl)}">Copy</button></div>
    <div class="cv-foot"><span class="small muted">The key only opens the experts selected for this engagement. Send a short brief, never raw transcripts or client names.</span></div>`;
  sheet.querySelector('.close').onclick = closeCv;
  sheet.querySelectorAll('[data-copy]').forEach((b) => (b.onclick = async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); toast('Copied.'); } catch { toast('Select the text and copy it.'); }
  }));
}

function closeCv() {
  document.getElementById('modal').hidden = true;
  document.body.classList.remove('locked');
}

document.getElementById('modal').addEventListener('click', (e) => { if (e.target.id === 'modal') closeCv(); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') closeCv(); });
document.addEventListener('click', (e) => {
  const link = e.target.closest('[data-cv]');
  if (!link) return;
  e.preventDefault();
  const panel = link.closest('.panel[data-need]');
  openCv(link.dataset.cv, panel ? panel.dataset.need : null, !!link.closest('.choice.picked'));
});

// ---------------------------------------------------------------- router
async function route() {
  closeCv();
  cvSelect = null;
  const [, section, id] = (location.hash || '#/').split('/');
  view.className = section === 'experts' ? 'wide' : '';
  renderHeader();
  window.scrollTo(0, 0);
  try {
    if (section === 'project' && id) await projectPage(id);
    else if (section === 'experts' && id) await expertPack(id);
    else if (section === 'experts') await experts();
    else await home();
  } catch (err) {
    view.innerHTML = `<p class="center"><span class="tag warn">${esc(err.message)}</span></p><p class="center"><a href="#/">Back to the start</a></p>`;
  }
}

window.addEventListener('hashchange', route);
api('/state').then((s) => { state = s; route(); });
