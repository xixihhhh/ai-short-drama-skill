/* Dramake GitHub Pages interactive controls (zero dependencies) */
(function () {
  // 1. Theme toggle (respects prefers-color-scheme, persists user override)
  const root = document.documentElement;
  const themeBtn = document.getElementById("theme-toggle");
  let saved;
  try { saved = localStorage.getItem("dramake-theme"); } catch {}
  if (saved === "dark" || saved === "light") {
    root.setAttribute("data-theme", saved);
  }
  function currentTheme() {
    const attr = root.getAttribute("data-theme");
    if (attr === "dark" || attr === "light") return attr;
    return window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
  }
  function syncThemeIcon() {
    if (!themeBtn) return;
    themeBtn.textContent = currentTheme() === "dark" ? "☀ Light" : "☾ Dark";
  }
  syncThemeIcon();
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const next = currentTheme() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("dramake-theme", next); } catch {}
      syncThemeIcon();
    });
  }

  // 2. Multi-client install switcher + copy buttons
  const tabs = Array.from(document.querySelectorAll(".install-tab"));
  const codeEl = document.getElementById("install-cmd");
  if (tabs.length && codeEl) {
    tabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        tabs.forEach((t) => t.classList.remove("active"));
        tab.classList.add("active");
        codeEl.textContent = tab.dataset.cmd || "";
      });
    });
  }

  async function copyText(text, btn) {
    const orig = btn.textContent;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
      } else {
        const ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        ta.remove();
      }
      btn.textContent = btn.dataset.copied || "Copied!";
      setTimeout(() => { btn.textContent = orig; }, 1800);
    } catch (_) {
      btn.textContent = orig;
    }
  }

  document.querySelectorAll("[data-copy-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = document.getElementById(btn.dataset.copyTarget);
      if (target) copyText(target.textContent.trim(), btn);
    });
  });
  document.querySelectorAll("[data-copy-text]").forEach((btn) => {
    btn.addEventListener("click", () => copyText(btn.dataset.copyText, btn));
  });

  // 3. Phone-frame sample player: sound toggle, shot jump, and 9:16 safe-zone overlays
  const video = document.getElementById("sample-video");
  const soundBtn = document.getElementById("sound-toggle");
  if (video && soundBtn) {
    soundBtn.addEventListener("click", () => {
      video.muted = !video.muted;
      soundBtn.textContent = video.muted ? "🔇 Sound" : "🔊 On";
      if (!video.muted && video.paused) {
        video.play().catch(() => {});
      }
    });
  }

  const shotBtns = Array.from(document.querySelectorAll("[data-seek]"));
  if (video && shotBtns.length) {
    shotBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const sec = parseFloat(btn.dataset.seek || "0");
        if (Number.isFinite(sec)) {
          video.currentTime = sec;
          video.play().catch(() => {});
        }
        shotBtns.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
      });
    });
    video.addEventListener("timeupdate", () => {
      const t = video.currentTime || 0;
      const idx = t < 2.5 ? 0 : t < 5.0 ? 1 : 2;
      shotBtns.forEach((b, i) => b.classList.toggle("active", i === idx));
    });
  }

  const ZONES = {
    douyin: { top: 13, bottom: 24, right: 16 },
    tiktok: { top: 12, bottom: 22, right: 16 },
    reels: { top: 14, bottom: 26, right: 15 },
    shorts: { top: 11, bottom: 21, right: 15 }
  };
  const szLayer = document.getElementById("sz-layer");
  const szTop = document.getElementById("sz-top");
  const szBottom = document.getElementById("sz-bottom");
  const szRight = document.getElementById("sz-right");
  const zoneBtns = Array.from(document.querySelectorAll("[data-zone]"));
  if (szLayer && zoneBtns.length) {
    function setZone(key) {
      zoneBtns.forEach((b) => b.classList.toggle("active", b.dataset.zone === key));
      const cfg = ZONES[key];
      if (!cfg) {
        szLayer.classList.remove("on");
        return;
      }
      szLayer.classList.add("on");
      szTop.style.height = cfg.top + "%";
      szBottom.style.height = cfg.bottom + "%";
      szRight.style.top = cfg.top + "%";
      szRight.style.bottom = cfg.bottom + "%";
      szRight.style.width = cfg.right + "%";
    }
    zoneBtns.forEach((b) => b.addEventListener("click", () => setZone(b.dataset.zone)));
    setZone("off");
  }
  root.classList.add("interactive");
})();
