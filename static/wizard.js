document.addEventListener('DOMContentLoaded', () => {
  const configEl = document.getElementById('wizard-config');
  let modelsData = JSON.parse(configEl.dataset.models);
  let targetsData = JSON.parse(configEl.dataset.targets);
  const i18n = window.WIZARD_I18N;

  let currentStep = 1, budgetProfile = 'option_b', lang = 'es', tourActive = false, activeTab = 'models';
  let selectedTargets = new Set(['kilocode', 'cline', 'antigravity']);
  let stationModels = {};

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  function applyLanguage() {
    const dict = i18n[lang];
    document.documentElement.lang = lang;
    document.title = dict.app_title;
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const key = el.getAttribute('data-i18n');
      if (dict[key]) el.textContent = dict[key];
    });
    document.querySelectorAll('[data-i18n-aria]').forEach(el => {
      const key = el.getAttribute('data-i18n-aria');
      if (dict[key]) el.setAttribute('aria-label', dict[key]);
    });

    const projInput = document.getElementById('project-name');
    const stackInput = document.getElementById('stack');
    const rulesArea = document.getElementById('arch-rules');
    const otherLang = lang === 'es' ? 'en' : 'es';
    if (!projInput.value.trim()) projInput.value = dict.default_proj;
    if (!stackInput.value.trim()) stackInput.value = dict.default_stack;
    if (!rulesArea.value.trim()) rulesArea.value = dict.default_rules;
    if (tourActive) {
      document.getElementById('project-name').value = dict.tour_project;
      document.getElementById('stack').value = dict.tour_stack;
      document.getElementById('arch-rules').value = dict.tour_rules;
      document.getElementById('critical-paths').value = dict.tour_critical;
    }
    if (projInput.value === i18n[otherLang].default_proj) projInput.value = dict.default_proj;
    if (rulesArea.value.trim() === i18n[otherLang].default_rules.trim()) rulesArea.value = dict.default_rules;

    const isLight = document.body.classList.contains('light-theme');
    document.getElementById('btn-theme').textContent = isLight ? dict.themeDark : dict.themeLight;
    renderTargets();
    renderStations();
    updateStepUI();
  }

  function applyBudgetProfile(profile) {
    budgetProfile = profile;
    document.getElementById('card-opt-a').classList.toggle('selected', profile === 'option_a');
    document.getElementById('card-opt-b').classList.toggle('selected-green', profile === 'option_b');
    modelsData.stations.forEach(st => { stationModels[st.id] = st[profile].model; });
    renderStations();
  }

  function renderTargets() {
    const container = document.getElementById('targets-grid');
    container.innerHTML = '';
    const targetDict = i18n[lang].target_i18n || {};
    targetsData.targets.forEach(t => {
      const checked = selectedTargets.has(t.id);
      const name = targetDict[t.id]?.name || t.name;
      const desc = targetDict[t.id]?.desc || t.desc || '';
      const card = document.createElement('div');
      card.className = `option-card ${checked ? 'selected' : ''}`;
      card.innerHTML = `<div class="option-title">${checked ? '☑' : '☐'} ${escapeHtml(name)}</div><div class="option-desc">${escapeHtml(desc)}</div>`;
      card.onclick = () => { checked ? selectedTargets.delete(t.id) : selectedTargets.add(t.id); renderTargets(); };
      container.appendChild(card);
    });
  }

  function renderStations() {
    const container = document.getElementById('stations-list');
    const stDict = i18n[lang].stations_i18n || {};
    container.innerHTML = '';
    modelsData.stations.forEach(st => {
      const label = stDict[st.id] ? stDict[st.id].name : st.name;
      const desc = stDict[st.id] ? stDict[st.id].desc : st.role_desc;
      const row = document.createElement('div');
      row.className = 'station-row';
      row.innerHTML = `<div class="station-info"><div class="option-title" style="color:var(--primary)">${escapeHtml(label)}</div><div class="option-desc">${escapeHtml(desc || '')}</div></div><input type="text" class="station-input" value="${escapeHtml(stationModels[st.id] || '')}" />`;
      row.querySelector('input').addEventListener('input', e => { stationModels[st.id] = e.target.value; });
      container.appendChild(row);
    });
  }

  function renderTreePreview() {
    const fallbackProject = i18n[lang].tree_fallback_project;
    const slug = ((document.getElementById('project-name').value.trim() || fallbackProject).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || fallbackProject);
    let html = `<div class="tree-root">📦 ai-factory-${slug}.zip</div><div class="tree-base">├── 📁 .ai/brain/architecture.md</div><div class="tree-base">├── 📁 .ai/brain/lessons.md</div><div class="tree-base">├── 📁 .ai/scripts/gatekeeper.py</div>`;
    html += `<div class="tree-base">├── 📁 .ai/skills/ (${i18n[lang].tree_skills})</div>`;
    if (document.getElementById('chk-githook').checked) html += `<div class="tree-base">├── 📁 .ai/scripts/install_git_hook.py</div>`;
    selectedTargets.forEach(tid => {
      const found = targetsData.targets.find(t => t.id === tid);
      if (found) html += `<div class="tree-file">└── 📄 ${escapeHtml(found.output_path)}</div>`;
    });
    document.getElementById('tree-preview').innerHTML = html;
  }

  function updateStepUI() {
    document.getElementById('step-indicator').textContent = i18n[lang].stepBadge(currentStep);
    for (let i = 1; i <= 4; i++) {
      document.getElementById(`panel-${i}`).classList.toggle('active', i === currentStep);
      document.getElementById(`prog-${i}`).classList.toggle('active', i <= currentStep);
    }
    document.getElementById('btn-prev').style.visibility = currentStep > 1 ? 'visible' : 'hidden';
    document.getElementById('btn-next').style.display = currentStep < 4 ? 'inline-block' : 'none';
    const banner = document.getElementById('tour-banner');
    banner.classList.toggle('active', tourActive);
    if (tourActive) document.getElementById('tour-message').innerHTML = i18n[lang].tourSteps[currentStep - 1];
    if (currentStep === 4) renderTreePreview();
  }

  document.getElementById('btn-tour').onclick = () => {
    tourActive = true; currentStep = 1; applyBudgetProfile('option_b');
    document.getElementById('project-name').value = i18n[lang].tour_project;
    document.getElementById('stack').value = i18n[lang].tour_stack;
    document.getElementById('arch-rules').value = i18n[lang].tour_rules;
    document.getElementById('critical-paths').value = i18n[lang].tour_critical;
    updateStepUI();
  };
  document.getElementById('btn-close-tour').onclick = () => { tourActive = false; updateStepUI(); };

  document.getElementById('btn-reset').onclick = () => {
    tourActive = false; currentStep = 1;
    document.getElementById('project-name').value = i18n[lang].default_proj;
    document.getElementById('stack').value = i18n[lang].default_stack;
    document.getElementById('arch-rules').value = i18n[lang].default_rules;
    document.getElementById('critical-paths').value = i18n[lang].reset_critical;
    applyBudgetProfile('option_b'); updateStepUI();
  };

  document.getElementById('btn-lang').onclick = () => { lang = lang === 'es' ? 'en' : 'es'; applyLanguage(); };
  document.getElementById('btn-theme').onclick = () => { document.body.classList.toggle('light-theme'); applyLanguage(); };

  const modal = document.getElementById('registry-modal'), editorArea = document.getElementById('json-editor-area');
  function loadTab(tab) {
    activeTab = tab;
    document.getElementById('tab-models').className = tab === 'models' ? 'btn btn-primary' : 'btn btn-secondary';
    document.getElementById('tab-targets').className = tab === 'targets' ? 'btn btn-primary' : 'btn btn-secondary';
    editorArea.value = JSON.stringify(tab === 'models' ? modelsData : targetsData, null, 2);
  }
  document.getElementById('btn-open-registry').onclick = () => { loadTab('models'); modal.classList.add('active'); };
  document.getElementById('btn-close-modal').onclick = () => modal.classList.remove('active');
  document.getElementById('tab-models').onclick = () => loadTab('models');
  document.getElementById('tab-targets').onclick = () => loadTab('targets');
  document.getElementById('btn-save-registry').onclick = async () => {
    try {
      const parsed = JSON.parse(editorArea.value);
      const res = await fetch(`/api/registry/${activeTab}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(parsed) });
      if (res.ok) {
        if (activeTab === 'models') modelsData = parsed; else targetsData = parsed;
        applyBudgetProfile(budgetProfile); renderTargets(); modal.classList.remove('active');
      } else {
        const error = await res.json().catch(() => ({ detail: res.statusText }));
        alert(i18n[lang].save_catalog_error + ': ' + (error.detail || res.statusText));
      }
    } catch (e) { alert(i18n[lang].invalid_json + ': ' + e.message); }
  };

  document.getElementById('card-opt-a').onclick = () => applyBudgetProfile('option_a');
  document.getElementById('card-opt-b').onclick = () => applyBudgetProfile('option_b');
  document.getElementById('chk-githook').onchange = renderTreePreview;
  document.getElementById('btn-prev').onclick = () => { if (currentStep > 1) { currentStep--; updateStepUI(); } };
  document.getElementById('btn-next').onclick = () => { if (currentStep < 4) { currentStep++; updateStepUI(); } };

  document.getElementById('btn-download').onclick = async () => {
    const btn = document.getElementById('btn-download'); btn.disabled = true;
    try {
      const projName = document.getElementById('project-name').value.trim() || i18n[lang].tree_fallback_project;
      const payload = {
        project_name: projName, stack: document.getElementById('stack').value,
        architecture_rules: document.getElementById('arch-rules').value,
        critical_paths: document.getElementById('critical-paths').value.split(',').map(s => s.trim()).filter(Boolean),
        budget_profile: budgetProfile, selected_targets: Array.from(selectedTargets),
        station_models: stationModels, include_git_hook: document.getElementById('chk-githook').checked
      };
      const res = await fetch('/api/generate', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
      if (!res.ok) {
        const error = await res.json().catch(() => ({ detail: res.statusText }));
        alert(i18n[lang].generate_error + ': ' + (error.detail || res.statusText));
        return;
      }
      const blob = await res.blob();
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
      const slug = projName.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'project';
      a.download = `ai-factory-${slug}.zip`;
      document.body.appendChild(a); a.click(); a.remove();
      URL.revokeObjectURL(a.href);
    } finally { btn.disabled = false; }
  };

  applyBudgetProfile('option_b'); renderTargets(); applyLanguage();
});
