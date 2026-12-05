/* ==========================================================================
   Portfolio Client Interactivity
   - Theme toggle synced with <meta name="color-scheme"> + cross-tab storage
   - WAI-ARIA Tabs for Always-On Agents 5-primitive explorer
   - Category filter for "Altri Progetti" archive grid
   ========================================================================== */

(function () {
  "use strict";

  const THEME_KEY = "color-scheme";
  const metaColorScheme = document.querySelector('meta[name="color-scheme"]');

  function applyTheme(mode) {
    const resolved = mode === "dark" ? "dark" : "light";
    if (metaColorScheme) {
      metaColorScheme.setAttribute("content", resolved);
    }
    document.documentElement.dataset.theme = resolved;
  }

  function initThemeToggle() {
    const toggleBtn = document.getElementById("theme-toggle");
    if (!toggleBtn) return;

    let current = "light";
    try {
      const saved = localStorage.getItem(THEME_KEY);
      if (saved === "dark" || saved === "light") current = saved;
    } catch (_err) {
      /* localStorage blocked */
    }
    applyTheme(current);

    toggleBtn.addEventListener("click", function () {
      const active = metaColorScheme ? metaColorScheme.getAttribute("content") : "light";
      const next = active === "dark" ? "light" : "dark";
      applyTheme(next);
      try {
        localStorage.setItem(THEME_KEY, next);
      } catch (_err) {
        /* ignore storage failure */
      }
    });

    window.addEventListener("storage", function (e) {
      if (e.key === THEME_KEY && (e.newValue === "dark" || e.newValue === "light")) {
        applyTheme(e.newValue);
      }
    });
  }

  function initAlwaysOnTabs() {
    const tablist = document.querySelector('[role="tablist"]');
    if (!tablist) return;
    const tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));
    const panels = Array.from(document.querySelectorAll('[role="tabpanel"]'));

    function activateTab(tab, focusTab) {
      tabs.forEach(function (t) {
        const selected = t === tab;
        t.setAttribute("aria-selected", selected ? "true" : "false");
        t.setAttribute("tabindex", selected ? "0" : "-1");
      });
      const targetId = tab.getAttribute("aria-controls");
      panels.forEach(function (p) {
        p.hidden = p.id !== targetId;
      });
      if (focusTab) tab.focus();
    }

    tabs.forEach(function (tab, index) {
      tab.addEventListener("click", function () {
        activateTab(tab, false);
      });
      tab.addEventListener("keydown", function (e) {
        let nextIndex = null;
        if (e.key === "ArrowRight") nextIndex = (index + 1) % tabs.length;
        else if (e.key === "ArrowLeft") nextIndex = (index - 1 + tabs.length) % tabs.length;
        else if (e.key === "Home") nextIndex = 0;
        else if (e.key === "End") nextIndex = tabs.length - 1;
        if (nextIndex !== null) {
          e.preventDefault();
          activateTab(tabs[nextIndex], true);
        }
      });
    });
  }

  function initArchiveFilter() {
    const filterBar = document.getElementById("archive-filters");
    const statusEl = document.getElementById("archive-count");
    const cards = Array.from(document.querySelectorAll(".archive-card"));
    if (!filterBar || cards.length === 0) return;

    const buttons = Array.from(filterBar.querySelectorAll(".filter-btn"));

    function applyFilter(category, pushState) {
      let visible = 0;
      cards.forEach(function (card) {
        const cardCat = card.dataset.category || "";
        const match = category === "all" || cardCat === category;
        card.hidden = !match;
        if (match) visible += 1;
      });
      buttons.forEach(function (btn) {
        btn.setAttribute("aria-pressed", btn.dataset.filter === category ? "true" : "false");
      });
      if (statusEl) {
        statusEl.textContent = visible + (visible === 1 ? " progetto" : " progetti");
      }
      if (pushState && window.history && window.history.replaceState) {
        const url = new URL(window.location.href);
        if (category === "all") url.searchParams.delete("cat");
        else url.searchParams.set("cat", category);
        window.history.replaceState({}, "", url.toString());
      }
    }

    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        applyFilter(btn.dataset.filter || "all", true);
      });
    });

    const params = new URLSearchParams(window.location.search);
    const initialCat = params.get("cat");
    if (initialCat && buttons.some(function (b) { return b.dataset.filter === initialCat; })) {
      applyFilter(initialCat, false);
    }
  }

  initThemeToggle();
  initAlwaysOnTabs();
  initArchiveFilter();
})();
