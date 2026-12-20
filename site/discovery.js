/* Progressive enhancement for the visible FAQ search and its WebMCP form. */
const faqForm = document.querySelector('.faq-search');
if (faqForm) {
  const field = faqForm.elements.q;
  const status = document.querySelector('#faq-search-status');
  const entries = [...document.querySelectorAll('.faq-list details')];
  const normalize = value => value.normalize('NFKC').toLocaleLowerCase('en').trim();

  function searchFaq(query) {
    const terms = normalize(query).split(/\s+/).filter(Boolean);
    const matches = [];
    for (const entry of entries) {
      const matchesQuery = terms.every(term => normalize(entry.textContent).includes(term));
      entry.hidden = !matchesQuery;
      entry.open = matchesQuery && terms.length > 0;
      if (matchesQuery) matches.push({
        question: entry.querySelector('summary').textContent,
        answer: entry.querySelector('p').textContent,
        url: `${location.origin}/#${entry.id}`,
      });
    }
    status.textContent = terms.length
      ? `${matches.length} matching ${matches.length === 1 ? 'answer' : 'answers'}${matches.length ? '.' : '. Try a shorter search or clear the field to see all questions.'}`
      : 'Browse all questions below.';
    return matches;
  }

  faqForm.addEventListener('submit', event => {
    event.preventDefault();
    const query = field.value.trim().slice(0, 200);
    const matches = searchFaq(query);
    const url = new URL(location.href);
    if (query) url.searchParams.set('q', query);
    else url.searchParams.delete('q');
    url.hash = 'faq';
    history.pushState(null, '', url);
    // Declarative WebMCP, when supported, returns the same visible results.
    if (event.agentInvoked && typeof event.respondWith === 'function') {
      event.respondWith(Promise.resolve({ query, results: matches }));
    }
  });

  function restoreQuery() {
    field.value = (new URL(location.href).searchParams.get('q') || '').slice(0, 200);
    searchFaq(field.value);
  }
  window.addEventListener('popstate', restoreQuery);
  restoreQuery();
}
