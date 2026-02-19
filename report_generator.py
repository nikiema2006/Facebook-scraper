"""
Générateur de rapport HTML interactif pour les prospects
"""
from datetime import datetime
from pathlib import Path
from dataclasses import asdict


def generate_html_report(profiles: list, path: Path):
    stats = {
        "total"       : len(profiles),
        "with_phone"  : sum(1 for p in profiles if p.phone),
        "with_website": sum(1 for p in profiles if p.website),
        "with_email"  : sum(1 for p in profiles if p.email),
        "avg_followers": int(sum(p.followers for p in profiles) / len(profiles)) if profiles else 0,
        "high_quality": sum(1 for p in profiles if p.profile_complete >= 60),
        "no_website"  : sum(1 for p in profiles if not p.website),
    }

    cards_html = ""
    for p in profiles[:150]:
        score_color = "#27ae60" if p.profile_complete >= 70 else "#e67e22" if p.profile_complete >= 40 else "#e74c3c"

        posts_html = ""
        for post in (p.posts or [])[:3]:
            posts_html += f"""
            <div class="post-card">
              {'<img src="'+post.get("picture","")+'" class="post-img" loading="lazy">' if post.get("picture") else ""}
              <p class="post-text">{post.get("message","")[:200]}{"..." if len(post.get("message","")) > 200 else ""}</p>
              <div class="post-stats">
                <span>❤️ {post.get("likes",0):,}</span>
                <span>💬 {post.get("comments",0):,}</span>
                <span>🔁 {post.get("shares",0):,}</span>
                <span class="eng-score">Score: {post.get("engagement_score",0):.0f}</span>
              </div>
            </div>"""

        hours_html = ""
        if p.hours:
            days_fr = {"mon":"Lun","tue":"Mar","wed":"Mer","thu":"Jeu","fri":"Ven","sat":"Sam","sun":"Dim"}
            for day_key, day_label in days_fr.items():
                open_key  = f"{day_key}_1_open"
                close_key = f"{day_key}_1_close"
                if open_key in p.hours:
                    hours_html += f'<span class="hour-item"><b>{day_label}</b> {p.hours[open_key]}-{p.hours.get(close_key,"")}</span>'

        tags_html = " ".join([f'<span class="htag">#{t}</span>' for t in (p.top_hashtags or [])[:8]])
        cats_html = " ".join([f'<span class="cat-tag">{c}</span>' for c in (p.category_list or [])[:3]])
        photos_html = "".join([
            f'<img src="{photo}" class="gallery-img" loading="lazy">'
            for photo in (p.photos or [])[:6] if photo
        ])

        no_website_badge = "" if p.website else '<span class="prospect-badge">🎯 SANS SITE WEB</span>'

        cards_html += f"""
    <div class="card" 
         data-score="{p.profile_complete}" 
         data-name="{p.name.lower()}" 
         data-city="{p.city.lower()}"
         data-category="{p.category.lower()}"
         data-nosite="{'1' if not p.website else '0'}">
      
      {'<img src="'+p.cover_picture+'" class="cover">' if p.cover_picture else '<div class="cover cover-placeholder"></div>'}
      
      <div class="card-inner">
        <div class="card-top">
          {'<img src="'+p.profile_picture+'" class="avatar">' if p.profile_picture else '<div class="avatar avatar-ph">🏢</div>'}
          <div class="card-meta">
            <h3 class="biz-name">{p.name}</h3>
            <div class="cats">{cats_html or f'<span class="cat-tag">{p.category}</span>'}</div>
          </div>
          <div class="score-pill" style="background:{score_color}">{p.profile_complete}%</div>
        </div>

        {no_website_badge}

        <p class="biz-desc">{(p.description or p.about or "Aucune description disponible.")[:280]}</p>

        <div class="info-list">
          {'<div class="info-row"><span>📍</span><span>'+p.address+'</span></div>' if p.address else ''}
          {'<div class="info-row"><span>📞</span><a href="tel:'+p.phone+'">'+p.phone+'</a></div>' if p.phone else ''}
          {'<div class="info-row"><span>📧</span><a href="mailto:'+p.email+'">'+p.email+'</a></div>' if p.email else ''}
          {'<div class="info-row"><span>🌐</span><a href="'+p.website+'" target="_blank">'+p.website+'</a></div>' if p.website else ''}
          {'<div class="info-row"><span>💬</span><a href="https://wa.me/'+p.whatsapp.replace("+","").replace(" ","")+'">'+p.whatsapp+'</a></div>' if p.whatsapp else ''}
        </div>

        <div class="metrics">
          <div class="metric"><strong>{p.followers:,}</strong><span>Abonnés</span></div>
          <div class="metric"><strong>{"⭐ "+str(p.rating) if p.rating else "—"}</strong><span>Note</span></div>
          <div class="metric"><strong>{p.checkins:,}</strong><span>Check-ins</span></div>
          <div class="metric"><strong>{p.avg_engagement:.0f}</strong><span>Engagement</span></div>
        </div>

        <div class="activity-badge">{p.posting_frequency}</div>

        {f'<div class="hours-grid">{hours_html}</div>' if hours_html else ''}
        {f'<div class="hashtags">{tags_html}</div>' if tags_html else ''}

        {f'<div class="gallery">{photos_html}</div>' if photos_html else ''}

        {f'<div class="posts-section"><h4>📰 Posts récents</h4>{posts_html}</div>' if posts_html else ''}

        <div class="card-actions">
          <a href="{p.facebook_url}" target="_blank" class="btn btn-blue">Facebook</a>
          {'<a href="'+p.website+'" target="_blank" class="btn btn-green">Site Web</a>' if p.website else '<span class="btn btn-orange">Créer son site !</span>'}
        </div>
      </div>
    </div>"""

    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>🇧🇫 Prospection Burkina Faso - {datetime.now().strftime("%d/%m/%Y")}</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Segoe UI',system-ui,sans-serif;background:#f0f2f5;color:#1c1e21}}

/* HEADER */
.header{{background:linear-gradient(135deg,#1877f2 0%,#0a4fa8 100%);color:#fff;padding:50px 20px 40px;text-align:center}}
.header h1{{font-size:2.4em;letter-spacing:-0.5px;margin-bottom:8px}}
.header p{{opacity:.85;font-size:1.05em}}

/* STATS */
.stats-bar{{display:flex;flex-wrap:wrap;justify-content:center;gap:0;background:#fff;box-shadow:0 2px 12px rgba(0,0,0,.1);padding:0}}
.stat-box{{flex:1;min-width:130px;padding:22px 15px;text-align:center;border-right:1px solid #f0f2f5}}
.stat-box:last-child{{border-right:none}}
.stat-box .num{{font-size:1.9em;font-weight:800;color:#1877f2}}
.stat-box .lbl{{color:#65676b;font-size:.82em;margin-top:4px}}

/* CONTROLS */
.controls{{background:#fff;padding:15px 20px;display:flex;gap:12px;flex-wrap:wrap;align-items:center;border-bottom:1px solid #e4e6ea;position:sticky;top:0;z-index:100;box-shadow:0 2px 8px rgba(0,0,0,.06)}}
.controls input,.controls select{{padding:9px 14px;border:1.5px solid #ddd;border-radius:8px;font-size:.9em;outline:none;transition:border-color .2s}}
.controls input:focus,.controls select:focus{{border-color:#1877f2}}
.controls input{{flex:1;min-width:200px}}
#counter{{margin-left:auto;color:#65676b;font-size:.88em;white-space:nowrap}}

/* GRID */
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(400px,1fr));gap:20px;padding:20px;max-width:1700px;margin:0 auto}}

/* CARD */
.card{{background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,.08);transition:transform .2s,box-shadow .2s}}
.card:hover{{transform:translateY(-5px);box-shadow:0 12px 30px rgba(0,0,0,.15)}}
.cover{{width:100%;height:150px;object-fit:cover;display:block}}
.cover-placeholder{{height:80px;background:linear-gradient(135deg,#e4e6ea,#cdd0d5)}}
.card-inner{{padding:20px}}
.card-top{{display:flex;align-items:flex-start;gap:14px;margin-bottom:14px}}
.avatar{{width:60px;height:60px;border-radius:50%;object-fit:cover;border:3px solid #1877f2;flex-shrink:0;margin-top:-35px;background:#fff}}
.avatar-ph{{width:60px;height:60px;border-radius:50%;background:#e4e6ea;display:flex;align-items:center;justify-content:center;font-size:1.6em;border:3px solid #1877f2;flex-shrink:0;margin-top:-35px}}
.card-meta{{flex:1;min-width:0}}
.biz-name{{font-size:1.05em;font-weight:700;margin-bottom:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.cats{{display:flex;flex-wrap:wrap;gap:5px}}
.cat-tag{{background:#e7f0fd;color:#1877f2;padding:2px 9px;border-radius:20px;font-size:.72em;font-weight:600}}
.score-pill{{padding:4px 12px;border-radius:20px;color:#fff;font-weight:700;font-size:.82em;flex-shrink:0;align-self:flex-start}}

.prospect-badge{{display:inline-block;background:linear-gradient(135deg,#ff6b35,#f03a17);color:#fff;padding:5px 14px;border-radius:8px;font-size:.78em;font-weight:700;margin-bottom:12px}}

.biz-desc{{color:#65676b;font-size:.875em;line-height:1.55;margin-bottom:14px}}

.info-list{{display:flex;flex-direction:column;gap:6px;margin-bottom:14px}}
.info-row{{display:flex;gap:8px;font-size:.84em;align-items:flex-start}}
.info-row a{{color:#1877f2;text-decoration:none}}
.info-row a:hover{{text-decoration:underline}}

.metrics{{display:flex;background:#f7f8fa;border-radius:12px;padding:12px;margin-bottom:12px}}
.metric{{flex:1;text-align:center}}
.metric strong{{display:block;font-size:1.05em;font-weight:700}}
.metric span{{font-size:.72em;color:#65676b}}

.activity-badge{{display:inline-block;background:#fff3cd;color:#856404;padding:4px 12px;border-radius:20px;font-size:.78em;font-weight:600;margin-bottom:10px}}

.hours-grid{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}}
.hour-item{{background:#f0f9ff;padding:3px 9px;border-radius:8px;font-size:.75em;color:#0369a1}}

.hashtags{{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:12px}}
.htag{{background:#e7f0fd;color:#1877f2;padding:2px 9px;border-radius:20px;font-size:.75em}}

.gallery{{display:grid;grid-template-columns:repeat(3,1fr);gap:5px;margin-bottom:12px;border-radius:10px;overflow:hidden}}
.gallery-img{{width:100%;height:80px;object-fit:cover}}

.posts-section h4{{font-size:.85em;color:#65676b;margin-bottom:8px;font-weight:600}}
.post-card{{background:#f7f8fa;border-radius:10px;padding:10px;margin-bottom:8px}}
.post-img{{width:100%;max-height:110px;object-fit:cover;border-radius:7px;margin-bottom:6px}}
.post-text{{font-size:.8em;color:#444;line-height:1.45;margin-bottom:6px}}
.post-stats{{display:flex;gap:10px;font-size:.75em;color:#65676b}}
.eng-score{{margin-left:auto;color:#1877f2;font-weight:700}}

.card-actions{{display:flex;gap:10px;margin-top:16px;flex-wrap:wrap}}
.btn{{padding:8px 18px;border-radius:9px;font-size:.85em;font-weight:700;text-decoration:none;border:none;cursor:pointer;transition:opacity .2s}}
.btn:hover{{opacity:.85}}
.btn-blue{{background:#1877f2;color:#fff}}
.btn-green{{background:#16a34a;color:#fff}}
.btn-orange{{background:#ff6b35;color:#fff}}

.hidden{{display:none!important}}

@media(max-width:500px){{
  .grid{{grid-template-columns:1fr;padding:12px}}
  .header h1{{font-size:1.6em}}
  .stats-bar{{gap:0}}
}}
</style>
</head>
<body>

<div class="header">
  <h1>🇧🇫 Prospection Burkina Faso</h1>
  <p>Rapport généré le {datetime.now().strftime("%d %B %Y à %H:%M")} • {stats["total"]} entreprises analysées</p>
</div>

<div class="stats-bar">
  <div class="stat-box"><div class="num">{stats["total"]}</div><div class="lbl">Entreprises</div></div>
  <div class="stat-box"><div class="num">{stats["high_quality"]}</div><div class="lbl">Profils complets (≥60%)</div></div>
  <div class="stat-box"><div class="num">{stats["no_website"]}</div><div class="lbl">Sans site web 🎯</div></div>
  <div class="stat-box"><div class="num">{stats["with_phone"]}</div><div class="lbl">Avec téléphone</div></div>
  <div class="stat-box"><div class="num">{stats["with_email"]}</div><div class="lbl">Avec email</div></div>
  <div class="stat-box"><div class="num">{stats["avg_followers"]:,}</div><div class="lbl">Abonnés moyens</div></div>
</div>

<div class="controls">
  <input type="text" id="searchInput" placeholder="🔍 Rechercher (nom, ville, catégorie...)" oninput="applyFilters()">
  <select id="scoreFilter" onchange="applyFilters()">
    <option value="0">Tous les scores</option>
    <option value="70">≥ 70% — Haute priorité</option>
    <option value="50">≥ 50% — Priorité moyenne</option>
    <option value="30">≥ 30%</option>
  </select>
  <select id="websiteFilter" onchange="applyFilters()">
    <option value="all">Tous</option>
    <option value="nosite">Sans site web uniquement 🎯</option>
    <option value="withsite">Avec site web</option>
  </select>
  <div id="counter">— entreprises affichées</div>
</div>

<div class="grid" id="grid">
{cards_html}
</div>

<script>
function applyFilters() {{
  const q      = document.getElementById('searchInput').value.toLowerCase();
  const score  = parseInt(document.getElementById('scoreFilter').value);
  const site   = document.getElementById('websiteFilter').value;
  let visible  = 0;
  
  document.querySelectorAll('.card').forEach(card => {{
    const name  = card.dataset.name || '';
    const city  = card.dataset.city || '';
    const cat   = card.dataset.category || '';
    const sc    = parseInt(card.dataset.score || 0);
    const nosite= card.dataset.nosite === '1';
    
    const matchQ    = !q || name.includes(q) || city.includes(q) || cat.includes(q);
    const matchSc   = sc >= score;
    const matchSite = site === 'all' || (site === 'nosite' && nosite) || (site === 'withsite' && !nosite);
    
    const show = matchQ && matchSc && matchSite;
    card.classList.toggle('hidden', !show);
    if (show) visible++;
  }});
  
  document.getElementById('counter').textContent = visible + ' entreprise(s) affichée(s)';
}}

applyFilters();
</script>
</body>
</html>"""

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path
