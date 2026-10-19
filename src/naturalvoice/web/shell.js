// App shell: the theme switch in the sidebar. The page's inline head script applies a saved choice before first paint;
// with no saved choice the theme follows the system (dark first).
(() => {
  const KEY = 'voicestudio-theme';
  const root = document.documentElement;
  const current = () => root.dataset.theme || (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
  const label = () => (current() === 'dark' ? 'Light theme' : 'Dark theme');
  for (const button of document.querySelectorAll('[data-theme-toggle]')) {
    const text = button.querySelector('span');
    if (text) text.textContent = label();
    button.setAttribute('aria-label', 'Switch to ' + label().toLowerCase());
    button.addEventListener('click', () => {
      const next = current() === 'dark' ? 'light' : 'dark';
      root.dataset.theme = next;
      try {
        localStorage.setItem(KEY, next);
      } catch {
        /* Storage may be blocked; the switch still applies to this page. */
      }
      if (text) text.textContent = label();
      button.setAttribute('aria-label', 'Switch to ' + label().toLowerCase());
    });
  }
})();
