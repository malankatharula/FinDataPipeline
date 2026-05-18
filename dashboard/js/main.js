const API = 'http://localhost:8000';
let chart = null;
let currentTicker = 'AAPL';

async function fetchJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function loadTicker(ticker) {
  currentTicker = ticker;
  document.getElementById('chart-title').textContent = `${ticker} — Price History`;

  // Reset stats
  ['latest-close','pct-change','ma7','high30','low30','last-date'].forEach(id => {
    document.getElementById(id).textContent = '—';
    document.getElementById(id).className = 'stat-value';
  });

  try {
    const [latest, summary, history] = await Promise.all([
      fetchJSON(`${API}/stocks/${ticker}/latest`),
      fetchJSON(`${API}/stocks/${ticker}/summary`),
      fetchJSON(`${API}/stocks/${ticker}/history?limit=30`)
    ]);

    // Stats
    document.getElementById('latest-close').textContent = `$${latest.close_price.toFixed(2)}`;
    document.getElementById('last-date').textContent = latest.date;
    document.getElementById('high30').textContent = `$${summary['30d_high'].toFixed(2)}`;
    document.getElementById('low30').textContent = `$${summary['30d_low'].toFixed(2)}`;

    if (latest.moving_avg_7) {
      document.getElementById('ma7').textContent = `$${latest.moving_avg_7.toFixed(2)}`;
    }

    if (latest.pct_change !== null && !isNaN(latest.pct_change)) {
      const pct = latest.pct_change;
      const el = document.getElementById('pct-change');
      el.textContent = `${pct > 0 ? '+' : ''}${pct.toFixed(2)}%`;
      el.classList.add(pct >= 0 ? 'positive' : 'negative');
    }

    // Chart
    const sorted = history.slice().reverse();
    const labels = sorted.map(d => d.date);
    const closes = sorted.map(d => d.close_price);
    const ma7 = sorted.map(d => d.moving_avg_7);

    if (chart) chart.destroy();

    const ctx = document.getElementById('priceChart').getContext('2d');
    chart = new Chart(ctx, {
      type: 'line',
      data: {
        labels,
        datasets: [
          {
            label: 'Close Price',
            data: closes,
            borderColor: '#58a6ff',
            backgroundColor: 'rgba(88,166,255,0.08)',
            borderWidth: 2,
            pointRadius: 3,
            fill: true,
            tension: 0.3
          },
          {
            label: '7-Day MA',
            data: ma7,
            borderColor: '#3fb950',
            borderWidth: 1.5,
            pointRadius: 0,
            borderDash: [5, 3],
            fill: false,
            tension: 0.3
          }
        ]
      },
      options: {
        responsive: true,
        interaction: { mode: 'index', intersect: false },
        plugins: {
          legend: { labels: { color: '#8b949e', font: { size: 12 } } },
          tooltip: {
            backgroundColor: '#161b22',
            borderColor: '#30363d',
            borderWidth: 1,
            titleColor: '#e6edf3',
            bodyColor: '#8b949e',
            callbacks: {
              label: ctx => ` $${ctx.parsed.y.toFixed(2)}`
            }
          }
        },
        scales: {
          x: {
            ticks: { color: '#8b949e', maxTicksLimit: 8 },
            grid: { color: '#21262d' }
          },
          y: {
            ticks: {
              color: '#8b949e',
              callback: v => `$${v.toFixed(0)}`
            },
            grid: { color: '#21262d' }
          }
        }
      }
    });

    // Status
    document.getElementById('status-dot').className = 'dot online';
    document.getElementById('status-text').textContent = 'Pipeline online';

  } catch (err) {
    console.error(err);
    document.getElementById('status-text').textContent = 'No data for ' + ticker;
  }
}

// Ticker buttons
document.querySelectorAll('.ticker-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.ticker-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    loadTicker(btn.dataset.ticker);
  });
});

// Initial load
loadTicker('AAPL');