(function () {
  'use strict';

  const THEMES = ['matrix', 'amber', 'cyan', 'dracula'];
  const THEME_LABELS = { matrix: 'Matrix', amber: 'Amber', cyan: 'Cyan', dracula: 'Dracula' };
  const MAX_HIST = 40;

  const I18N = {
    en: {
      subtitle: 'Local hardware, OS, CPU, memory, storage, network, and process telemetry dashboard.',
      tabs: { overview: 'Overview', storage: 'Storage', network: 'Network & HW', processes: 'Processes', export: 'Export' },
      langBtn: 'فارسی',
      live: 'LIVE AGENT',
      demo: 'DEMO PREVIEW',
      paused: 'PAUSED',
      pauseOpt: 'Pause',
      lblKpiCpu: 'CPU Load',
      lblKpiRam: 'Memory (RAM)',
      lblKpiDisk: 'Primary Storage',
      lblKpiUp: 'Uptime',
      lblLiveCharts: 'Live Utilization History',
      lblCpuHist: 'CPU %',
      lblRamHist: 'RAM %',
      lblSysIdent: 'System Identity',
      lblStorageTitle: 'Mounted Disk Partitions',
      lblNetThroughput: 'Network Totals & Rate',
      lblNetRate: 'RX / TX (KiB/s)',
      lblHwTitle: 'GPU, Battery & Thermals',
      lblIfacesTitle: 'Network Interfaces',
      thIfName: 'Interface', thIfState: 'State', thIfAddr: 'IP Addresses',
      procSearchPh: 'Filter by process name or PID...',
      sortMem: 'Sort: Memory %', sortCpu: 'Sort: CPU %', sortPid: 'Sort: PID',
      thProcName: 'Name', thProcUser: 'User', thProcStat: 'Status',
      lblEnvTitle: 'Runtime & Safe Environment',
      lblExportTitle: 'Export Diagnostic Snapshot',
      lblExportDesc: 'Download the latest snapshot locally. Sensitive environment keys are automatically excluded.',
      copyJson: 'Copy JSON',
      footerHint: 'Shortcuts: R refresh · P pause · T theme · L language · 1-5 tabs · / search',
      keys: {
        hostname: 'Hostname', os: 'OS / Distro', kernel: 'Kernel', arch: 'Architecture',
        cpu: 'Processor', freq: 'Frequency', boot: 'Boot Time', python: 'Python Runtime',
        collector: 'Collector', gpu: 'GPU / Display', battery: 'Battery', thermal: 'Thermals',
        envTotal: 'Env Variables', envRedacted: 'Redacted Keys', pathEntries: 'PATH Entries',
        noGpu: 'Not reported', noBattery: 'Not present / desktop', noThermal: 'No sensors exposed',
        plugged: 'Plugged in', onBattery: 'On battery', nominal: 'All thresholds nominal',
        used: 'Used', free: 'Free', total: 'Total'
      },
      alerts: {
        cpu_high: 'High CPU load', cpu_warm: 'Elevated CPU',
        mem_high: 'High memory usage', mem_warm: 'Elevated memory',
        disk_high: 'Disk nearly full', disk_warm: 'Disk usage elevated'
      },
      copied: 'Snapshot JSON copied.',
      exported: 'Report downloaded.',
      refreshed: 'Telemetry updated.',
      cliHelp: 'Commands: refresh | tab overview|storage|network|processes|export | pause | resume | theme [name] | lang [en|fa] | export json|md|txt'
    },
    fa: {
      subtitle: 'داشبورد پایش محلی سخت‌افزار، سیستم‌عامل، پردازنده، حافظه، دیسک، شبکه و پردازش‌ها.',
      tabs: { overview: 'نمای کلی', storage: 'فضای ذخیره‌سازی', network: 'شبکه و سخت‌افزار', processes: 'پردازش‌ها', export: 'خروجی گزارش' },
      langBtn: 'English',
      live: 'عامل زنده محلی',
      demo: 'پیش‌نمایش نمونه',
      paused: 'متوقف',
      pauseOpt: 'توقف',
      lblKpiCpu: 'بار پردازنده',
      lblKpiRam: 'حافظه (RAM)',
      lblKpiDisk: 'دیسک اصلی',
      lblKpiUp: 'زمان فعالیت',
      lblLiveCharts: 'تاریخچه مصرف زنده',
      lblCpuHist: 'مصرف CPU (%)',
      lblRamHist: 'مصرف RAM (%)',
      lblSysIdent: 'هویت سیستم',
      lblStorageTitle: 'پارتیشن‌های متصل',
      lblNetThroughput: 'مجموع و نرخ شبکه',
      lblNetRate: 'دریافت / ارسال (KiB/s)',
      lblHwTitle: 'کارت گرافیک، باتری و دما',
      lblIfacesTitle: 'واسط‌های شبکه',
      thIfName: 'واسط', thIfState: 'وضعیت', thIfAddr: 'آدرس IP',
      procSearchPh: 'جست‌وجو بر اساس نام پردازش یا PID...',
      sortMem: 'مرتب‌سازی: حافظه %', sortCpu: 'مرتب‌سازی: CPU %', sortPid: 'مرتب‌سازی: PID',
      thProcName: 'نام پردازش', thProcUser: 'کاربر', thProcStat: 'وضعیت',
      lblEnvTitle: 'محیط اجرا و متغیرهای ایمن',
      lblExportTitle: 'خروجی گرفتن از گزارش سیستم',
      lblExportDesc: 'آخرین وضعیت سیستم را به‌صورت محلی دانلود کنید. کلیدهای حساس به‌صورت خودکار پنهان می‌شوند.',
      copyJson: 'کپی JSON',
      footerHint: 'میانبرها: R تازه‌سازی · P توقف · T تم · L زبان · 1-5 تب‌ها · / جست‌وجو',
      keys: {
        hostname: 'نام میزبان', os: 'سیستم‌عامل / توزیع', kernel: 'کرنل', arch: 'معماری',
        cpu: 'پردازنده', freq: 'فرکانس', boot: 'زمان راه‌اندازی', python: 'نسخه Python',
        collector: 'موتور جمع‌آوری', gpu: 'گرافیک / نمایشگر', battery: 'باتری', thermal: 'سنسورهای دما',
        envTotal: 'متغیرهای محیطی', envRedacted: 'کلیدهای محافظت‌شده', pathEntries: 'ورودی‌های PATH',
        noGpu: 'گزارش نشده', noBattery: 'موجود نیست / دسکتاپ', noThermal: 'سنسوری در دسترس نیست',
        plugged: 'متصل به برق', onBattery: 'روی باتری', nominal: 'همه شاخص‌ها در محدوده عادی',
        used: 'مصرف‌شده', free: 'آزاد', total: 'کل'
      },
      alerts: {
        cpu_high: 'بار بالای CPU', cpu_warm: 'مصرف افزایشی CPU',
        mem_high: 'مصرف بالای حافظه', mem_warm: 'مصرف افزایشی حافظه',
        disk_high: 'ظرفیت دیسک رو به اتمام', disk_warm: 'مصرف بالای دیسک'
      },
      copied: 'گزارش JSON کپی شد.',
      exported: 'فایل گزارش دانلود شد.',
      refreshed: 'اطلاعات به‌روزرسانی شد.',
      cliHelp: 'دستورات: refresh | tab overview|storage|network|processes|export | pause | resume | theme [name] | lang [en|fa] | export json|md|txt'
    }
  };

  const state = {
    theme: localStorage.getItem('ns_theme') || 'matrix',
    lang: localStorage.getItem('ns_lang') || 'en',
    tab: 'overview',
    rate: 2000,
    timer: null,
    liveBackend: null,
    snap: null,
    cpuHist: [],
    ramHist: [],
    rxHist: [],
    txHist: [],
    demoTick: 0
  };

  const $ = id => document.getElementById(id);

  function toast(msg) {
    const el = $('toast');
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toast._t);
    toast._t = setTimeout(() => el.classList.remove('show'), 2100);
  }

  function themeColor(varName) {
    return getComputedStyle(document.documentElement).getPropertyValue(varName).trim() || '#47ff99';
  }

  function applyTheme(name) {
    if (!THEMES.includes(name)) name = 'matrix';
    state.theme = name;
    document.documentElement.dataset.theme = name;
    localStorage.setItem('ns_theme', name);
    $('themeBtn').textContent = `◈ ${THEME_LABELS[name]}`;
    drawAllCharts();
  }

  function applyLang(lang) {
    state.lang = lang === 'fa' ? 'fa' : 'en';
    const t = I18N[state.lang];
    document.documentElement.lang = state.lang;
    document.documentElement.dir = state.lang === 'fa' ? 'rtl' : 'ltr';
    localStorage.setItem('ns_lang', state.lang);

    $('langBtn').textContent = t.langBtn;
    $('subtitle').textContent = t.subtitle;
    document.querySelectorAll('#tabs button').forEach(b => {
      b.textContent = t.tabs[b.dataset.tab];
    });
    const pauseOpt = $('rateSelect').querySelector('option[value="0"]');
    if (pauseOpt) pauseOpt.textContent = t.pauseOpt;

    $('lblKpiCpu').textContent = t.lblKpiCpu;
    $('lblKpiRam').textContent = t.lblKpiRam;
    $('lblKpiDisk').textContent = t.lblKpiDisk;
    $('lblKpiUp').textContent = t.lblKpiUp;
    $('lblLiveCharts').textContent = t.lblLiveCharts;
    $('lblCpuHist').textContent = t.lblCpuHist;
    $('lblRamHist').textContent = t.lblRamHist;
    $('lblSysIdent').textContent = t.lblSysIdent;
    $('lblStorageTitle').textContent = t.lblStorageTitle;
    $('lblNetThroughput').textContent = t.lblNetThroughput;
    $('lblNetRate').textContent = t.lblNetRate;
    $('lblHwTitle').textContent = t.lblHwTitle;
    $('lblIfacesTitle').textContent = t.lblIfacesTitle;
    $('thIfName').textContent = t.thIfName;
    $('thIfState').textContent = t.thIfState;
    $('thIfAddr').textContent = t.thIfAddr;
    $('procSearch').placeholder = t.procSearchPh;
    const so = $('procSort').options;
    so[0].textContent = t.sortMem;
    so[1].textContent = t.sortCpu;
    so[2].textContent = t.sortPid;
    $('thProcName').textContent = t.thProcName;
    $('thProcUser').textContent = t.thProcUser;
    $('thProcStat').textContent = t.thProcStat;
    $('lblEnvTitle').textContent = t.lblEnvTitle;
    $('lblExportTitle').textContent = t.lblExportTitle;
    $('lblExportDesc').textContent = t.lblExportDesc;
    $('copyJsonBtn').textContent = t.copyJson;
    $('footerHint').textContent = t.footerHint;

    updateModeBadge();
    if (state.snap) renderSnapshot(state.snap);
  }

  function updateModeBadge() {
    const t = I18N[state.lang];
    const badge = $('modeBadge');
    const txt = $('modeText');
    badge.classList.remove('warn');
    if (state.rate === 0) {
      badge.classList.add('warn');
      txt.textContent = t.paused;
    } else if (state.liveBackend === false) {
      badge.classList.add('warn');
      txt.textContent = t.demo;
    } else {
      txt.textContent = t.live;
    }
  }

  function switchTab(tab) {
    state.tab = tab;
    document.querySelectorAll('#tabs button').forEach(b => b.classList.toggle('active', b.dataset.tab === tab));
    document.querySelectorAll('.panel').forEach(p => p.classList.toggle('active', p.id === `panel-${tab}`));
    drawAllCharts();
  }

  function barColor(pct) {
    if (pct >= 85) return 'var(--err)';
    if (pct >= 70) return 'var(--warn)';
    return 'var(--a)';
  }

  function buildDemoSnapshot() {
    state.demoTick += 1;
    const k = state.demoTick;
    const cpuPct = Math.round((24 + 14 * Math.sin(k * 0.45) + 6 * Math.cos(k * 0.9)) * 10) / 10;
    const ramPct = Math.round((54 + 4 * Math.sin(k * 0.25)) * 10) / 10;
    const cores = navigator.hardwareConcurrency || 8;
    const totalGb = navigator.deviceMemory ? Math.max(8, navigator.deviceMemory) : 16;
    const totalBytes = totalGb * 1024 * 1024 * 1024;
    const usedBytes = Math.round(totalBytes * (ramPct / 100));
    const rxRate = (120 + 95 * Math.abs(Math.sin(k * 0.6))) * 1024;
    const txRate = (38 + 42 * Math.abs(Math.cos(k * 0.5))) * 1024;
    return {
      timestamp: new Date().toISOString().slice(0, 19),
      mode: 'demo',
      os: {
        system: 'Linux',
        distro: 'Sample Workstation (Browser Preview)',
        kernel: '6.8.0-generic',
        architecture: 'x86_64',
        hostname: 'workstation-demo',
        python_version: '3.11+',
        uptime_human: `3d 4h ${12 + (k % 45)}m`,
        boot_time: '2026-12-22 14:20:00',
        collector: 'preview'
      },
      cpu: {
        model: 'Multi-Core x86_64 Processor (Demo)',
        physical_cores: Math.max(2, Math.floor(cores / 2)),
        logical_cores: cores,
        freq_mhz: 3200,
        usage_percent: Math.max(4, Math.min(96, cpuPct)),
        load_avg: [1.14, 0.98, 0.87]
      },
      memory: {
        total_bytes: totalBytes,
        used_bytes: usedBytes,
        available_bytes: totalBytes - usedBytes,
        percent: ramPct,
        swap_total_human: '4.0 GiB',
        swap_used_human: '0.4 GiB',
        swap_percent: 10.0,
        total_human: `${totalGb.toFixed(1)} GiB`,
        used_human: `${(usedBytes / 1073741824).toFixed(1)} GiB`,
        available_human: `${((totalBytes - usedBytes) / 1073741824).toFixed(1)} GiB`
      },
      disks: [
        { device: '/dev/nvme0n1p2', mount: '/', fstype: 'ext4', total_human: '468.0 GiB', used_human: '184.2 GiB', free_human: '283.8 GiB', percent: 39.4 },
        { device: '/dev/nvme0n1p1', mount: '/boot/efi', fstype: 'vfat', total_human: '512.0 MiB', used_human: '38.4 MiB', free_human: '473.6 MiB', percent: 7.5 },
        { device: '/dev/sda1', mount: '/mnt/archive', fstype: 'ext4', total_human: '931.5 GiB', used_human: '672.1 GiB', free_human: '259.4 GiB', percent: 72.2 }
      ],
      network: {
        interfaces: [
          { name: 'eth0', state: 'up', addresses: ['192.168.1.42'], rx_human: '14.8 GiB', tx_human: '3.2 GiB' },
          { name: 'wlan0', state: 'up', addresses: ['10.0.0.18'], rx_human: '2.4 GiB', tx_human: '612.5 MiB' },
          { name: 'lo', state: 'up', addresses: ['127.0.0.1'], rx_human: '412.0 MiB', tx_human: '412.0 MiB' }
        ],
        total_rx_human: '17.2 GiB',
        total_tx_human: '3.8 GiB',
        rx_rate_bps: rxRate,
        tx_rate_bps: txRate
      },
      hardware: {
        gpus: ['Integrated Graphics Controller (Demo)'],
        battery: { percent: 84, plugged: true },
        temperatures: [{ label: 'cpu_pkg', celsius: 46.5 }, { label: 'nvme0', celsius: 38.0 }]
      },
      environment: {
        total_vars: 48,
        redacted_sensitive_vars: 5,
        path_entries: 9,
        safe_vars: { SHELL: '/bin/bash', TERM: 'xterm-256color', LANG: 'en_US.UTF-8' }
      },
      alerts: [],
      processes: [
        { pid: 1482, name: 'python3', user: 'user', status: 'running', cpu_percent: 4.2, memory_percent: 2.1 },
        { pid: 2210, name: 'code', user: 'user', status: 'sleeping', cpu_percent: 8.6, memory_percent: 11.4 },
        { pid: 940, name: 'firefox', user: 'user', status: 'sleeping', cpu_percent: 6.1, memory_percent: 14.8 },
        { pid: 512, name: 'systemd-journald', user: 'root', status: 'sleeping', cpu_percent: 0.4, memory_percent: 0.9 },
        { pid: 1904, name: 'gnome-shell', user: 'user', status: 'sleeping', cpu_percent: 3.1, memory_percent: 4.6 },
        { pid: 3102, name: 'bash', user: 'user', status: 'sleeping', cpu_percent: 0.1, memory_percent: 0.2 },
        { pid: 2880, name: 'dockerd', user: 'root', status: 'sleeping', cpu_percent: 1.3, memory_percent: 3.2 }
      ]
    };
  }

  async function fetchSnapshot(showToast) {
    try {
      const res = await fetch('/api/snapshot?limit=40', { cache: 'no-store' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const data = await res.json();
      state.liveBackend = true;
      pushSnapshot(data);
    } catch {
      state.liveBackend = false;
      pushSnapshot(buildDemoSnapshot());
    }
    updateModeBadge();
    if (showToast) toast(I18N[state.lang].refreshed);
  }

  function pushSnapshot(snap) {
    state.snap = snap;
    const cpuVal = Number(snap.cpu?.usage_percent || 0);
    const ramVal = Number(snap.memory?.percent || 0);
    const rxK = Number(snap.network?.rx_rate_bps || 0) / 1024;
    const txK = Number(snap.network?.tx_rate_bps || 0) / 1024;

    state.cpuHist.push(cpuVal);
    state.ramHist.push(ramVal);
    state.rxHist.push(rxK);
    state.txHist.push(txK);
    ['cpuHist', 'ramHist', 'rxHist', 'txHist'].forEach(k => {
      if (state[k].length > MAX_HIST) state[k].shift();
    });
    renderSnapshot(snap);
  }

  function drawSpark(canvasId, series, color, maxVal, series2, color2) {
    const cv = $(canvasId);
    if (!cv) return;
    const ctx = cv.getContext('2d');
    const w = cv.width, h = cv.height;
    ctx.clearRect(0, 0, w, h);

    // subtle horizontal grid lines
    ctx.strokeStyle = themeColor('--edge');
    ctx.lineWidth = 1;
    ctx.globalAlpha = 0.45;
    for (let i = 1; i <= 3; i++) {
      const y = (h / 4) * i;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
    }
    ctx.globalAlpha = 1;
    if (series.length < 2) return;

    const top = Math.max(maxVal, ...series, ...(series2 || [0]), 1);
    const drawLine = (arr, col, fillAlpha) => {
      const step = w / Math.max(1, MAX_HIST - 1);
      const startX = w - (arr.length - 1) * step;
      ctx.beginPath();
      arr.forEach((v, idx) => {
        const x = startX + idx * step;
        const y = h - 6 - (Math.min(v, top) / top) * (h - 14);
        if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.strokeStyle = col;
      ctx.lineWidth = 2.2;
      ctx.stroke();

      if (fillAlpha > 0) {
        ctx.lineTo(startX + (arr.length - 1) * step, h);
        ctx.lineTo(startX, h);
        ctx.closePath();
        ctx.fillStyle = col;
        ctx.globalAlpha = fillAlpha;
        ctx.fill();
        ctx.globalAlpha = 1;
      }
    };

    drawLine(series, color, 0.14);
    if (series2 && series2.length >= 2) drawLine(series2, color2, 0.08);
  }

  function drawAllCharts() {
    drawSpark('cpuCanvas', state.cpuHist, themeColor('--a'), 100);
    drawSpark('ramCanvas', state.ramHist, themeColor('--b'), 100);
    drawSpark('netCanvas', state.rxHist, themeColor('--a'), 200, state.txHist, themeColor('--b'));
  }

  function addKvRow(parent, label, value) {
    const div = document.createElement('div');
    div.className = 'kv';
    const sp = document.createElement('span');
    sp.textContent = label;
    const cd = document.createElement('code');
    cd.dir = 'ltr';
    cd.textContent = value;
    div.append(sp, cd);
    parent.appendChild(div);
  }

  function renderSnapshot(snap) {
    const t = I18N[state.lang];
    const k = t.keys;
    const osI = snap.os || {};
    const cpu = snap.cpu || {};
    const mem = snap.memory || {};
    const net = snap.network || {};
    const disks = snap.disks || [];
    const hw = snap.hardware || {};
    const env = snap.environment || {};

    $('updatedBadge').textContent = (snap.timestamp || '').slice(11, 19) || '--:--:--';
    $('hostBadge').textContent = `${osI.hostname || 'localhost'} · ${osI.collector || 'stdlib'}`;

    const cpuPct = Number(cpu.usage_percent || 0);
    $('kpiCpuCores').textContent = `${cpu.physical_cores || '?'}C / ${cpu.logical_cores || '?'}T`;
    $('kpiCpuVal').textContent = `${cpuPct.toFixed(1)}%`;
    $('kpiCpuBar').style.width = `${Math.min(100, cpuPct)}%`;
    $('kpiCpuBar').style.background = barColor(cpuPct);
    $('kpiCpuSub').textContent = cpu.model || '—';

    const ramPct = Number(mem.percent || 0);
    $('kpiRamPct').textContent = `${mem.used_human || '—'} / ${mem.total_human || '—'}`;
    $('kpiRamVal').textContent = `${ramPct.toFixed(1)}%`;
    $('kpiRamBar').style.width = `${Math.min(100, ramPct)}%`;
    $('kpiRamBar').style.background = barColor(ramPct);
    $('kpiRamSub').textContent = `${k.free}: ${mem.available_human || '—'}`;

    const pDisk = disks[0];
    if (pDisk) {
      $('kpiDiskMount').textContent = pDisk.mount;
      $('kpiDiskVal').textContent = `${Number(pDisk.percent).toFixed(1)}%`;
      $('kpiDiskBar').style.width = `${Math.min(100, pDisk.percent)}%`;
      $('kpiDiskBar').style.background = barColor(pDisk.percent);
      $('kpiDiskSub').textContent = `${pDisk.used_human} / ${pDisk.total_human}`;
    }

    $('kpiUpVal').textContent = osI.uptime_human || '—';
    $('kpiCollector').textContent = osI.collector || 'stdlib';
    $('kpiSwapSub').textContent = `Swap: ${mem.swap_used_human || '0 B'} / ${mem.swap_total_human || '0 B'}`;
    $('kpiLoadSub').textContent = `Load: ${(cpu.load_avg || []).join(' · ') || 'N/A'}`;

    $('sampleCount').textContent = `${state.cpuHist.length} pts`;
    $('cpuHistNow').textContent = `${cpuPct.toFixed(1)}%`;
    $('ramHistNow').textContent = `${ramPct.toFixed(1)}%`;
    drawAllCharts();

    // Alerts
    const aRow = $('alertsRow');
    aRow.innerHTML = '';
    const alerts = snap.alerts || [];
    if (!alerts.length) {
      const b = document.createElement('span');
      b.className = 'badge';
      b.textContent = k.nominal;
      aRow.appendChild(b);
    } else {
      alerts.forEach(a => {
        const b = document.createElement('span');
        b.className = 'badge ' + (a.level === 'crit' ? 'crit' : 'warn');
        b.textContent = `${t.alerts[a.code] || a.code} · ${a.detail}`;
        aRow.appendChild(b);
      });
    }

    // System identity
    const idBox = $('sysIdentity');
    idBox.innerHTML = '';
    addKvRow(idBox, k.hostname, osI.hostname || 'N/A');
    addKvRow(idBox, k.os, osI.distro || 'N/A');
    addKvRow(idBox, k.kernel, osI.kernel || 'N/A');
    addKvRow(idBox, k.arch, osI.architecture || 'N/A');
    addKvRow(idBox, k.cpu, cpu.model || 'N/A');
    addKvRow(idBox, k.freq, cpu.freq_mhz ? `${cpu.freq_mhz} MHz` : 'N/A');
    addKvRow(idBox, k.boot, osI.boot_time || 'N/A');
    addKvRow(idBox, k.python, osI.python_version || 'N/A');
    addKvRow(idBox, k.collector, osI.collector || 'stdlib');

    // Storage
    $('diskCount').textContent = String(disks.length);
    const dBox = $('disksContainer');
    dBox.innerHTML = '';
    disks.forEach(d => {
      const card = document.createElement('div');
      card.className = 'disk-card';
      const top = document.createElement('div');
      top.className = 'disk-top';
      const st = document.createElement('strong');
      st.dir = 'ltr';
      st.textContent = d.mount;
      const bd = document.createElement('span');
      bd.className = 'badge' + (d.percent >= 90 ? ' crit' : d.percent >= 80 ? ' warn' : ' sec');
      bd.dir = 'ltr';
      bd.textContent = `${d.fstype} · ${Number(d.percent).toFixed(1)}%`;
      top.append(st, bd);
      const meter = document.createElement('div');
      meter.className = 'meter';
      const fill = document.createElement('div');
      fill.className = 'meter-fill';
      fill.style.width = `${Math.min(100, d.percent)}%`;
      fill.style.background = barColor(d.percent);
      meter.appendChild(fill);
      const meta = document.createElement('div');
      meta.className = 'disk-meta';
      meta.dir = 'ltr';
      meta.innerHTML = `<span>${d.device}</span><span>${d.used_human} / ${d.total_human} (${k.free}: ${d.free_human})</span>`;
      card.append(top, meter, meta);
      dBox.appendChild(card);
    });

    // Network & Hardware
    $('netTotals').textContent = `RX ${net.total_rx_human || '0 B'} / TX ${net.total_tx_human || '0 B'}`;
    const rxK = (Number(net.rx_rate_bps || 0) / 1024).toFixed(1);
    const txK = (Number(net.tx_rate_bps || 0) / 1024).toFixed(1);
    $('netRateNow').textContent = `${rxK} / ${txK}`;

    const hwBox = $('hwList');
    hwBox.innerHTML = '';
    addKvRow(hwBox, k.gpu, (hw.gpus && hw.gpus.length) ? hw.gpus.join(' | ') : k.noGpu);
    if (hw.battery) {
      addKvRow(hwBox, k.battery, `${hw.battery.percent}% (${hw.battery.plugged ? k.plugged : k.onBattery})`);
    } else {
      addKvRow(hwBox, k.battery, k.noBattery);
    }
    if (hw.temperatures && hw.temperatures.length) {
      addKvRow(hwBox, k.thermal, hw.temperatures.map(x => `${x.label}: ${x.celsius}°C`).join(' · '));
    } else {
      addKvRow(hwBox, k.thermal, k.noThermal);
    }

    const ifBody = $('ifacesBody');
    ifBody.innerHTML = '';
    (net.interfaces || []).forEach(ifc => {
      const tr = document.createElement('tr');
      const tdN = document.createElement('td'); tdN.className = 'mono'; tdN.dir = 'ltr'; tdN.textContent = ifc.name;
      const tdS = document.createElement('td');
      const b = document.createElement('span');
      b.className = 'badge' + (ifc.state === 'up' ? '' : ' warn');
      b.dir = 'ltr';
      b.textContent = ifc.state;
      tdS.appendChild(b);
      const tdA = document.createElement('td'); tdA.className = 'mono'; tdA.dir = 'ltr'; tdA.textContent = (ifc.addresses || []).join(', ') || '—';
      const tdR = document.createElement('td'); tdR.className = 'mono'; tdR.dir = 'ltr'; tdR.textContent = ifc.rx_human;
      const tdT = document.createElement('td'); tdT.className = 'mono'; tdT.dir = 'ltr'; tdT.textContent = ifc.tx_human;
      tr.append(tdN, tdS, tdA, tdR, tdT);
      ifBody.appendChild(tr);
    });

    // Processes
    renderProcesses();

    // Environment & export preview
    const envBox = $('envList');
    envBox.innerHTML = '';
    addKvRow(envBox, k.envTotal, String(env.total_vars ?? 0));
    addKvRow(envBox, k.envRedacted, String(env.redacted_sensitive_vars ?? 0));
    addKvRow(envBox, k.pathEntries, String(env.path_entries ?? 0));
    Object.entries(env.safe_vars || {}).forEach(([ek, ev]) => addKvRow(envBox, ek, ev));
    $('exportPreview').textContent = JSON.stringify(snap, null, 2).slice(0, 2600);
  }

  function renderProcesses() {
    if (!state.snap) return;
    const q = $('procSearch').value.trim().toLowerCase();
    const sortBy = $('procSort').value;
    let list = (state.snap.processes || []).slice();
    if (q) {
      list = list.filter(p => String(p.name).toLowerCase().includes(q) || String(p.pid).includes(q));
    }
    list.sort((a, b) => sortBy === 'pid' ? a.pid - b.pid : (sortBy === 'cpu' ? b.cpu_percent - a.cpu_percent : b.memory_percent - a.memory_percent));

    const body = $('procsBody');
    body.innerHTML = '';
    list.forEach(p => {
      const tr = document.createElement('tr');
      const cells = [
        { v: p.pid, m: true }, { v: p.name, m: true }, { v: p.user, m: true },
        { v: p.status, m: true }, { v: `${Number(p.cpu_percent).toFixed(1)}%`, m: true },
        { v: `${Number(p.memory_percent).toFixed(1)}%`, m: true }
      ];
      cells.forEach(c => {
        const td = document.createElement('td');
        if (c.m) td.className = 'mono';
        td.dir = 'ltr';
        td.textContent = String(c.v);
        tr.appendChild(td);
      });
      body.appendChild(tr);
    });
  }

  function localMarkdown(snap) {
    const osI = snap.os || {}, cpu = snap.cpu || {}, mem = snap.memory || {};
    const rows = [
      '# NodeScope System Diagnostic Report',
      '',
      `- Generated: \`${snap.timestamp}\``,
      `- Host: \`${osI.hostname}\``,
      `- OS: ${osI.distro} (\`${osI.architecture}\`)`,
      `- Kernel: \`${osI.kernel}\``,
      `- Uptime: \`${osI.uptime_human}\``,
      `- CPU: ${cpu.model} (${cpu.usage_percent}%)`,
      `- RAM: ${mem.used_human} / ${mem.total_human} (${mem.percent}%)`,
      ''
    ];
    return rows.join('\n');
  }

  function localText(snap) {
    const osI = snap.os || {}, cpu = snap.cpu || {}, mem = snap.memory || {};
    return [
      'NodeScope · Local System Snapshot (Trueaminm)',
      `Timestamp: ${snap.timestamp}`,
      `Host     : ${osI.hostname}`,
      `OS       : ${osI.distro}`,
      `CPU      : ${cpu.model} (${cpu.usage_percent}%)`,
      `Memory   : ${mem.used_human} / ${mem.total_human} (${mem.percent}%)`,
    ].join('\n') + '\n';
  }

  function downloadExport(fmt) {
    if (state.liveBackend) {
      const a = document.createElement('a');
      a.href = `/api/export?format=${fmt}`;
      a.download = `nodescope-report.${fmt}`;
      a.click();
      toast(I18N[state.lang].exported);
      return;
    }
    if (!state.snap) return;
    const content = fmt === 'md' ? localMarkdown(state.snap) : fmt === 'txt' ? localText(state.snap) : JSON.stringify(state.snap, null, 2);
    const mime = fmt === 'json' ? 'application/json' : fmt === 'md' ? 'text/markdown' : 'text/plain';
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `nodescope-report.${fmt}`;
    a.click();
    URL.revokeObjectURL(url);
    toast(I18N[state.lang].exported);
  }

  function restartPolling() {
    clearInterval(state.timer);
    updateModeBadge();
    if (state.rate > 0) {
      state.timer = setInterval(() => fetchSnapshot(false), state.rate);
    }
  }

  // Event listeners
  $('themeBtn').onclick = () => applyTheme(THEMES[(THEMES.indexOf(state.theme) + 1) % THEMES.length]);
  $('langBtn').onclick = () => applyLang(state.lang === 'en' ? 'fa' : 'en');
  $('refreshBtn').onclick = () => fetchSnapshot(true);
  $('rateSelect').onchange = () => { state.rate = Number($('rateSelect').value); restartPolling(); };
  document.querySelectorAll('#tabs button').forEach(b => b.onclick = () => switchTab(b.dataset.tab));
  $('procSearch').oninput = renderProcesses;
  $('procSort').onchange = renderProcesses;
  $('expJson').onclick = () => downloadExport('json');
  $('expMd').onclick = () => downloadExport('md');
  $('expTxt').onclick = () => downloadExport('txt');
  $('copyJsonBtn').onclick = async () => {
    if (!state.snap) return;
    try { await navigator.clipboard.writeText(JSON.stringify(state.snap, null, 2)); } catch {}
    toast(I18N[state.lang].copied);
  };

  // CLI Command bar
  $('cliInput').addEventListener('keydown', e => {
    if (e.key !== 'Enter') return;
    const raw = $('cliInput').value.trim();
    $('cliInput').value = '';
    if (!raw) return;
    const [cmd, arg] = raw.toLowerCase().split(/\s+/);
    if (cmd === 'help') { toast(I18N[state.lang].cliHelp); return; }
    if (cmd === 'refresh') { fetchSnapshot(true); return; }
    if (cmd === 'pause') { state.rate = 0; $('rateSelect').value = '0'; restartPolling(); return; }
    if (cmd === 'resume') { state.rate = 2000; $('rateSelect').value = '2000'; restartPolling(); return; }
    if (cmd === 'tab' && ['overview','storage','network','processes','export'].includes(arg)) { switchTab(arg); return; }
    if (cmd === 'theme' && THEMES.includes(arg)) { applyTheme(arg); return; }
    if (cmd === 'lang' && (arg === 'en' || arg === 'fa')) { applyLang(arg); return; }
    if (cmd === 'export' && ['json','md','txt'].includes(arg)) { downloadExport(arg); return; }
    toast(I18N[state.lang].cliHelp);
  });

  // Keyboard shortcuts
  document.addEventListener('keydown', e => {
    if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
    const k = e.key.toLowerCase();
    if (k === 'r') fetchSnapshot(true);
    else if (k === 'p') {
      state.rate = state.rate > 0 ? 0 : 2000;
      $('rateSelect').value = String(state.rate);
      restartPolling();
    }
    else if (k === 't') $('themeBtn').click();
    else if (k === 'l') $('langBtn').click();
    else if (k === '/') { e.preventDefault(); switchTab('processes'); $('procSearch').focus(); }
    else if (['1','2','3','4','5'].includes(k)) {
      const order = ['overview','storage','network','processes','export'];
      switchTab(order[Number(k) - 1]);
    }
  });

  // Init
  applyTheme(state.theme);
  applyLang(state.lang);
  fetchSnapshot(false).then(restartPolling);
})();
