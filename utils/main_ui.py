MAIN_HTML = """
<!doctype html>
<html data-theme="dark">
<head>
  <meta charset="utf-8"/>
  <title>BC Launcher</title>
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <style>
    :root {
      --radius: 10px;
      --gap: 14px;
      font-family: Inter, "Segoe UI", Roboto, "Helvetica Neue", Arial;
    }

    :root[data-theme="dark"] {
      --bg: #0d1117;
      --panel: #161b22;
      --soft: #21262d;
      --soft-alt: #121a22;
      --elevated: #101822;
      --chip: #18212a;
      --toast-bg: #1a2835;
      --accent-blue: #3399ff;
      --accent-green: #79c99e;
      --muted: #b3c9d9;
      --text: #f0f0f0;
      --danger: #f85149;
      --soft-hover: #1a2633;
      color-scheme: dark;
    }

    :root[data-theme="light"] {
      --bg: #f3f4f6;
      --panel: #ffffff;
      --soft: #f1f5f9;
      --soft-alt: #e0edff;
      --elevated: #f8fafc;
      --chip: #e5edff;
      --toast-bg: #e5f0ff;
      --accent-blue: #2563eb;
      --accent-green: #22c55e;
      --text: #020617;
      --muted: #6b7280;
      --danger: #dc2626;
      --soft-hover: #dbeafe;
    
      color-scheme: light;
    }


    *{box-sizing:border-box}
    html,body {
      height:100%;
      margin:0;
      background-color: var(--bg);
      color: var(--text);
    }
    .app {
      max-width:1100px;
      margin:20px auto;
      padding:20px;
      border-radius:16px;
      background-color: var(--panel);
      box-shadow: 0 0 25px rgba(0,0,0,0.6);
      min-height:640px;
      display:grid;
      grid-template-columns: 1fr 420px;
      gap:var(--gap);
    }
    header {
      grid-column: 1 / -1;
      display:flex;
      align-items:center;
      gap:16px;
      margin-bottom:8px;
    }
    .logo {
      width:54px; height:54px;
      border-radius:10px;
      background-color: var(--accent-blue);
      color:#001219;
      display:flex;
      align-items:center;
      justify-content:center;
      font-weight:700;
      font-size:18px;
    }
    h1 {margin:0; font-size:20px; color: var(--text);}
    p.lead {margin:0; color: var(--muted); font-size:13px;}

    .main {display:flex; flex-direction:column; gap:var(--gap);}
    .card {
      background-color: var(--soft);
      border-radius: var(--radius);
      padding:14px;
      border:1px solid rgba(0,0,0,0.05);
      box-shadow: 0 0 10px rgba(0,0,0,0.4);
    }
    .card h2 {margin:0 0 10px 0; font-size:14px; color: var(--text);}
    .servers {display:flex; flex-direction:column; gap:8px;}
    .server-row {
      display:flex; align-items:center; justify-content:space-between;
      padding:10px; border-radius:8px;
      background-color: var(--soft-alt);
      border:1px solid rgba(0,0,0,0.05);
      transition: all 0.15s ease;
      cursor:pointer;
    }
    .server-row:hover {background-color:var(--soft-hover); transform:translateY(-2px);}
    .server-info {display:flex; gap:10px; align-items:center;}
    .server-badge {
      background-color: var(--accent-blue);
      color:#001018;
      padding:4px 8px;
      border-radius:6px;
      font-weight:600;
      font-size:12px;
    }
    .server-url {font-size:12px; color:var(--muted); max-width:540px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;}
    .controls {display:flex; gap:8px;}
    button.btn {
      background-color: var(--accent-green);
      color:#001211;
      border:none;
      padding:8px 12px;
      border-radius:8px;
      font-weight:600;
      cursor:pointer;
    }
    button.btn:hover {filter:brightness(0.9);}
    button.pink {
      background-color: #f0d0e0;
      color:#001211;
      border:none;
      padding:8px 12px;
      border-radius:8px;
      font-weight:600;
      cursor:pointer;
    }
    button.pink:hover {background-color:#d0b0c0;}
    button.ghost {
      background-color: transparent;
      border:1px solid var(--accent-blue);
      color: var(--text);
      padding:8px 10px;
      border-radius:8px;
      cursor:pointer;
    }
    button.ghost:hover {background-color:rgba(51,153,255,0.15);}
    .mods-list {
      max-height:260px;
      overflow:auto;
      padding:8px;
      background-color:var(--elevated);
      border-radius:8px;
    }
    .mod-item {
      display:flex;align-items:center;justify-content:space-between;
      padding:8px;border-radius:8px;margin-bottom:8px;
      background-color:var(--chip);
      border:1px solid rgba(0,0,0,0.05);
      font-size:13px;
    }
    .mod-item small{color:var(--muted);}
    .mod-actions{display:flex;gap:8px;}
    input[type="text"], input[type="url"], input[type="number"], select {
      width:100%; padding:10px;
      border-radius:8px;
      border:1px solid rgba(0,0,0,0.05);
      background-color:var(--elevated);
      color:var(--text);
      font-size:13px;
    }
    .row{display:flex; gap:10px; align-items:center;}
    .col{display:flex; flex-direction:column; gap:8px;}
    .aside{display:flex; flex-direction:column; gap:var(--gap);}
    .proxy-note{font-size:12px;color:var(--muted); margin-top:6px;}
    .footer-actions{display:flex; gap:12px; justify-content:flex-end; margin-top:8px;}
    .status{font-size:13px;color:var(--muted);}
    @media (max-width:980px){
      .app{grid-template-columns:1fr;}
      header{flex-direction:column; align-items:flex-start;}
    }

    .toast-container {
      position:fixed;
      top:20px; right:20px;
      display:flex; flex-direction:column;
      gap:10px;
      z-index:9999;
    }
    .toast {
      background-color:var(--toast-bg);
      color:var(--text);
      border-left:4px solid var(--accent-blue);
      padding:10px 16px;
      border-radius:8px;
      font-size:13px;
      box-shadow:0 0 8px rgba(0,0,0,0.4);
      opacity:0;
      transform:translateY(-10px);
      animation:toastIn 0.3s forwards;
    }
    .toast.success{border-left-color:var(--accent-green);}
    .toast.error{border-left-color:var(--danger); color:#ffdede;}
    .toast.info{border-left-color:var(--accent-blue);}
    @keyframes toastIn {to{opacity:1; transform:translateY(0);}}
    @keyframes toastOut {to{opacity:0; transform:translateY(-10px);}}
  </style>
</head>
<body>
  <div id="toast-container" class="toast-container"></div>
  <div class="app">
    <header>
      <div>
        <h1>BC Launcher</h1>
        <p class="lead">Version 0.4-dev Koephi</p>
      </div>
      <div style="flex:1"></div>
      <button id="theme-toggle" class="ghost" type="button" onclick="toggleTheme()">切换为亮色</button>
    </header>

    <main class="main">
      <section class="card">
        <h2>可用服务器</h2>
        <div id="servers" class="servers" aria-live="polite"></div>
        <div style="display:flex; gap:8px; margin-top:12px;">
          <button class="pink" onclick="startGame()">启动游戏</button>
          <button class="ghost" onclick="refreshServers()">刷新</button>
          <div style="flex:1"></div>
          <span class="status" id="last-server-label"></span>
        </div>
      </section>

      <section class="card">
        <h2>添加 Mod 管理器</h2>
        <div class="row" style="margin-bottom:8px">
          <input id="new-mod-url" type="url" placeholder="粘贴 Mod 管理器脚本 URL（以 https:// 开头）">
          <button class="btn" onclick="addMod()" style="min-width:90px">添加</button>
        </div>
        <div class="mods-list" id="mods-list" aria-live="polite"></div>
        <div class="footer-actions">
          <button class="btn" onclick="saveConfig()">保存配置</button>
          <button class="ghost" onclick="clearMods()">清空 Mods</button>
        </div>
      </section>
    </main>

    <aside class="aside">
      <section class="card">
        <h2>Proxy 设置</h2>
        <div class="col">
          <label style="font-size:13px;color:var(--muted)">启用代理</label>
          <div style="display:flex; gap:8px;">
            <select id="proxy-enabled" style="width:120px">
              <option value="no">关闭</option>
              <option value="yes">启用</option>
            </select>
            <input id="proxy-host" type="text" placeholder="127.0.0.1">
            <input id="proxy-port" type="number" placeholder="12345" style="width:120px">
          </div>
          <div class="proxy-note">更改后请保存配置并 <strong>重启程序</strong> 以使代理生效。</div>
        </div>
        <div style="display:flex; gap:8px; margin-top:12px; justify-content:flex-end;">
          <button class="btn" onclick="applyProxy()">保存并提示重启</button>
        </div>
      </section>

      <section class="card">
        <h2>快速操作</h2>
        <div style="display:flex;flex-direction:column;gap:8px">
          <button class="ghost" onclick="selectLast()">选择上次服务器</button>
          <button class="ghost" onclick="openLogs()">打开缓存目录</button>
          <div style="font-size:12px;color:var(--muted)">提示：点击服务器条目可选择它，然后点击“启动”。</div>
        </div>
      </section>
    </aside>
  </div>

<script>
  const THEME_KEY = 'bc_launcher_theme';

  function getPreferredTheme(){
    try {
      const stored = localStorage.getItem(THEME_KEY);
      if (stored === 'light' || stored === 'dark') return stored;
    } catch(e) {
      // 本地存储不可用时忽略
    }
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) {
      return 'light';
    }
    return 'dark';
  }

  function applyTheme(theme){
    document.documentElement.setAttribute('data-theme', theme);
    const btn = document.getElementById('theme-toggle');
    if (btn) {
      btn.textContent = theme === 'dark' ? '切换为亮色' : '切换为夜间';
    }
  }

  function initTheme(){
    const theme = getPreferredTheme();
    applyTheme(theme);
  }

  function toggleTheme(){
    const current = document.documentElement.getAttribute('data-theme') || 'dark';
    const next = current === 'dark' ? 'light' : 'dark';
    try {
      localStorage.setItem(THEME_KEY, next);
    } catch(e) {}
    applyTheme(next);
  }

  initTheme();

  let config = {mods: [], last_server: null, proxy: {enabled:false, host:'', port:''}};
  let servers = [];
  let selectedServer = null;

  function showToast(msg, type='info', duration=3000){
    const cont = document.getElementById('toast-container');
    const el = document.createElement('div');
    el.className = 'toast ' + type;
    el.textContent = msg;
    cont.appendChild(el);
    setTimeout(()=>{ el.style.animation='toastOut 0.4s forwards'; setTimeout(()=>el.remove(),400); }, duration);
  }

  async function init(){
    try {
      config = await window.pywebview.api.read_config();
      config.mods = config.mods || [];
      config.proxy = config.proxy || {enabled:false, host:'', port:''};
      servers = await window.pywebview.api.get_servers();
      populateServers();
      populateMods();
      populateProxy();
      updateLastLabel();
      showToast('初始化完成','success');
    } catch (e) {
      console.error(e);
      showToast('初始化失败: ' + e, 'error');
    }
  }

  function updateLastLabel(){
    const lbl = document.getElementById('last-server-label');
    lbl.textContent = config.last_server ? ('上次: ' + config.last_server) : '';
  }

  function populateServers(){
    const cont = document.getElementById('servers');
    cont.innerHTML = '';
    servers.forEach(s=>{
      const row = document.createElement('div');
      row.className = 'server-row';
      row.dataset.url = s.url;
      row.onclick = ()=>{ selectServer(s.url, row); };
      const info = document.createElement('div');
      info.className = 'server-info';
      const badge = document.createElement('div');
      badge.className = 'server-badge';
      badge.textContent = s.version || 'server';
      const url = document.createElement('div');
      url.className = 'server-url';
      url.title = s.url;
      url.textContent = s.url;
      info.appendChild(badge);
      info.appendChild(url);
      const ctrl = document.createElement('div');
      ctrl.className = 'controls';
      const chooseBtn = document.createElement('button');
      chooseBtn.className = 'ghost';
      chooseBtn.textContent = '选择';
      chooseBtn.onclick = (ev)=>{ ev.stopPropagation(); selectServer(s.url, row); };
      ctrl.appendChild(chooseBtn);
      row.appendChild(info);
      row.appendChild(ctrl);
      cont.appendChild(row);
      if(config.last_server === s.url) selectServer(s.url, row);
    });
  }

  function selectServer(url, rowEl){
    document.querySelectorAll('.server-row').forEach(r=>r.style.outline='none');
    rowEl.style.outline = '2px solid var(--accent-green)';
    selectedServer = url;
    showToast('已选择服务器','info');
  }

  function populateMods(){
    const list = document.getElementById('mods-list');
    list.innerHTML = '';
    (config.mods||[]).forEach((m,i)=>{
      const itm = document.createElement('div');
      itm.className = 'mod-item';
      const left = document.createElement('div');
      left.innerHTML = '<div style="font-weight:600;font-size:13px;">Mod #' + (i+1) + '</div><small>' + m + '</small>';
      const actions = document.createElement('div');
      actions.className = 'mod-actions';
      const copyBtn = document.createElement('button');
      copyBtn.className = 'ghost';
      copyBtn.textContent = '复制';
      copyBtn.onclick = ()=>{ navigator.clipboard.writeText(m); showToast('已复制 Mod URL','success'); };
      const delBtn = document.createElement('button');
      delBtn.className = 'ghost';
      delBtn.textContent = '删除';
      delBtn.onclick = ()=>{ removeMod(i); };
      actions.appendChild(copyBtn);
      actions.appendChild(delBtn);
      itm.appendChild(left);
      itm.appendChild(actions);
      list.appendChild(itm);
    });
    if(!config.mods.length) list.innerHTML = '<div style="color:var(--muted); padding:8px">尚未添加 Mod。</div>';
  }

  function removeMod(i){
    config.mods.splice(i,1);
    populateMods();
    showToast('已删除 Mod','info');
  }

  async function addMod(){
    const url = document.getElementById('new-mod-url').value.trim();
    if(!url) return showToast('请输入 Mod URL','error');
    config.mods.push(url);
    document.getElementById('new-mod-url').value = '';
    populateMods(); showToast('已添加 Mod','success');
  }

  async function saveConfig(){
    if(selectedServer) config.last_server = selectedServer;
    const enabled = document.getElementById('proxy-enabled').value === 'yes';
    const host = document.getElementById('proxy-host').value.trim();
    const port = document.getElementById('proxy-port').value.trim();
    config.proxy = {enabled, host, port};
    await window.pywebview.api.save_config(config);
    showToast('配置已保存','success');
    updateLastLabel();
  }

  async function refreshServers(){
    try {
      servers = await window.pywebview.api.get_servers(true);
      populateServers(); showToast('服务器列表已刷新','success');
    } catch(e){ showToast('刷新失败: '+e,'error'); }
  }

  async function startGame(){
    if(!selectedServer) return showToast('请先选择服务器','error');
    config.last_server = selectedServer;
    await window.pywebview.api.save_config(config);
    await window.pywebview.api.start_game(selectedServer, config.mods||[]);
    showToast('正在启动游戏...','info');
  }

  function populateProxy(){
    const p = config.proxy || {enabled:false, host:'', port:''};
    document.getElementById('proxy-enabled').value = p.enabled?'yes':'no';
    document.getElementById('proxy-host').value = p.host || '';
    document.getElementById('proxy-port').value = p.port || '';
  }

  function applyProxy(){
    saveConfig();
    showToast('Proxy 设置已保存，请重启程序','success');
  }

  function selectLast(){
    if(!config.last_server) return showToast('无上次服务器记录','error');
    const rows = Array.from(document.querySelectorAll('.server-row'));
    const found = rows.find(r=>r.dataset.url===config.last_server);
    if(found) selectServer(config.last_server,found);
    else {selectedServer=config.last_server; showToast('已选择上次服务器','info');}
  }

  function openLogs(){
    try {
      window.pywebview.api.open_cache && window.pywebview.api.open_cache();
      showToast('已打开缓存目录','success');
    }
    catch(e){ showToast('打开缓存失败','error'); }
  }

  window.addEventListener('pywebviewready', init);
</script>
</body>
</html>
"""
