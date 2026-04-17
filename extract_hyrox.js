// extract_hyrox.js - run via agent-browser eval
// Extracts all athletes from current page's table
(function() {
  const table = document.querySelector('table');
  if (!table) return JSON.stringify({error: 'no table'});
  const rows = table.querySelectorAll('tbody tr');
  const data = [...rows].map(r => {
    const cells = [...r.querySelectorAll('td')];
    return {
      rank: cells[1]?.textContent.trim(),
      ag_rank: cells[2]?.textContent.trim(),
      name: cells[3]?.textContent.trim(),
      ag: cells[4]?.textContent.trim(),
      time: cells[5]?.textContent.trim()
    };
  });
  return JSON.stringify({count: data.length, data});
})();
