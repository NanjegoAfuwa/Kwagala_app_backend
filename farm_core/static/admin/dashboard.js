document.addEventListener('DOMContentLoaded', function(){
  const toggle = document.getElementById('kfToggleTheme');
  const body = document.body;
  // remember theme in localStorage
  if(localStorage.getItem('kf-theme') === 'light') body.classList.add('kf-light');
  toggle && toggle.addEventListener('click', ()=>{
    body.classList.toggle('kf-light');
    localStorage.setItem('kf-theme', body.classList.contains('kf-light')?'light':'dark');
  });

  // fetch counts for top stats
  async function fetchStats(){
    try{
      const [goatsRes, tasksRes, alertsRes] = await Promise.all([
        fetch('/api/goats/'), fetch('/api/tasks/?is_done=false'), fetch('/api/alerts/')
      ]);
      const goats = await goatsRes.json();
      const tasks = await tasksRes.json();
      const alerts = await alertsRes.json();
      document.getElementById('stat-goats').textContent = Array.isArray(goats)?goats.length:goats.count||0;
      document.getElementById('stat-tasks').textContent = Array.isArray(tasks)?tasks.length:tasks.count||0;
      document.getElementById('stat-alerts').textContent = Array.isArray(alerts)?alerts.length:alerts.count||0;

      // populate recent alerts list
      const list = document.getElementById('kfRecentAlerts');
      list.innerHTML='';
      (alerts.slice?alerts:alerts.results||[]).slice(0,6).forEach(a=>{
        const li=document.createElement('li');
        li.textContent = `${a.display_message||a.message||''} — ${new Date(a.created_at||a.created||a.timestamp).toLocaleString()}`;
        list.appendChild(li);
      });

      // build chart sample using counts over last 7 days (mocked)
      const ctx = document.getElementById('kfChart').getContext('2d');
      const labels = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
      const data = labels.map((_,i)=> Math.floor(Math.random()*10) + (goats.length||0));
      new Chart(ctx, {type:'line',data:{labels, datasets:[{label:'Active Herd (week)',data, borderColor:'#10b981', backgroundColor:'rgba(16,185,129,0.08)', tension:0.3}]}, options:{plugins:{legend:{display:false}}}});

      // build ticker
      startTicker((alerts.slice?alerts:alerts.results||[]));

    }catch(e){console.error('dashboard fetch error',e)}
  }

  function startTicker(alerts){
    const ticker = document.getElementById('kfAlertTicker');
    if(!ticker) return;
    let idx=0;
    const items = (alerts||[]).map(a=>a.display_message||a.message||'').filter(Boolean);
    if(items.length===0){ticker.textContent='No active alerts';return}
    ticker.textContent=items[0];
    setInterval(()=>{ idx=(idx+1)%items.length; ticker.textContent=items[idx]; }, 3500);
  }

  fetchStats();
  // refresh every 20s
  setInterval(fetchStats, 20000);
});
