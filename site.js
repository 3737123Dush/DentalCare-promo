(() => {
  const allowed = ['yclid','utm_source','utm_medium','utm_campaign','utm_content','utm_term','dc_match'];
  const p = new URLSearchParams(location.search);
  document.querySelectorAll('a[href^="/"]').forEach(a => {
    const u = new URL(a.getAttribute('href'),location.origin);
    for (const k of allowed) {
      if (p.has(k) && !u.searchParams.has(k)) u.searchParams.set(k,p.get(k));
    }
    a.href = u.pathname + u.search + u.hash;
  });
  document.querySelector('#callback-form')?.addEventListener('submit', e => e.preventDefault());
})();
