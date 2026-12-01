#!/usr/bin/env python3
import argparse, hashlib, html, json, re
from content_dedup import find_duplicate_subject, normalize_subject
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TOPICS_FILE=ROOT/'content/topics/topics.json'; MANIFEST=ROOT/'content/published_manifest.json'; POSTS=ROOT/'posts'
MAX_PER_DAY=3; MAX_PER_RUN=5
def norm(s): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s.lower())).strip()
def digest(s): return hashlib.sha256(norm(s).encode()).hexdigest()
def slugify(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:70] or 'security-tip'
def load(path,default):
    if not path.exists(): return default
    try: return json.loads(path.read_text(encoding='utf-8'))
    except Exception as e: raise SystemExit(f'Cannot read {path}: {e}')
def check(title,body,action,detail,steps,team_note):
    errors=[]
    if not 8<=len(title.strip())<=90: errors.append('title length outside 8–90 characters')
    if not 12<=len(body.split())<=90: errors.append('body must be 12–90 words')
    if len(action.split())<4: errors.append('call-to-action too short')
    if len(detail.split())<60: errors.append('a topic-specific explanation of at least 60 words is required')
    if not isinstance(steps,list) or len(steps)<4 or any(len(str(step).split())<5 for step in steps):
        errors.append('at least four practical steps of five or more words are required')
    if len(team_note.split())<20: errors.append('small-team context of at least 20 words is required')
    all_steps=[str(step) for step in steps] if isinstance(steps,list) else []
    full_copy=' '.join([title,body,action,detail,team_note,*all_steps])
    if re.search(r'https?://|www\\.',full_copy,re.I): errors.append('URLs disallowed in generated copy')
    if any(re.search(p,full_copy,re.I) for p in [r'\\b100%\\s+secure\\b',r'\\bguaranteed\\s+protection\\b',r'\\bimpossible to hack\\b',r'\\bzero risk\\b']): errors.append('absolute/misleading security claim')
    return errors
def render(title,category,body,action,date,detail,steps,team_note):
    steps_html=''.join(f'<li>{html.escape(str(step))}</li>' for step in steps)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{html.escape(body, quote=True)}"><title>{html.escape(title)} | Redeemed Hacker Pro</title><meta property="og:type" content="article"><meta property="og:site_name" content="Redeemed Hacker Pro"><meta property="og:title" content="{html.escape(title, quote=True)} | Redeemed Hacker Pro"><meta property="og:description" content="{html.escape(body, quote=True)}"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="{html.escape(title, quote=True)} | Redeemed Hacker Pro"><meta name="twitter:description" content="{html.escape(body, quote=True)}"><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet"><style>:root{{--bg:#07101f;--panel:#0c1b30;--cyan:#42d9f4;--green:#70f4c5;--text:#edf5ff;--muted:#a4b5cc;--border:rgba(100,180,230,.2)}}*{{box-sizing:border-box}}body{{margin:0;background:radial-gradient(ellipse at top,#102746 0%,#07101f 55%);color:var(--text);font-family:Manrope,Arial,sans-serif;line-height:1.75;min-height:100vh}}.wrap{{width:min(900px,calc(100% - 32px));margin:0 auto;padding:28px 0 70px}}header{{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:12px 0 28px;border-bottom:1px solid var(--border)}}.brand{{font-weight:800;letter-spacing:-.04em;font-size:19px}}.brand span{{color:var(--cyan)}}.tag{{font:12px 'DM Mono',monospace;color:var(--green);letter-spacing:.08em;text-transform:uppercase}}a{{color:var(--cyan);text-decoration:none}}a:hover{{text-decoration:underline}}.back{{display:inline-block;margin:26px 0;color:var(--green);font-size:14px}}article{{margin-top:12px;padding:clamp(24px,6vw,54px);border:1px solid var(--border);border-radius:22px;background:linear-gradient(145deg,rgba(12,27,48,.96),rgba(7,16,31,.96));box-shadow:0 24px 80px rgba(0,0,0,.22)}}.meta{{font:12px 'DM Mono',monospace;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}}h1{{font-size:clamp(30px,6vw,48px);line-height:1.15;letter-spacing:-.045em;margin:22px 0;color:white}}h2{{margin:26px 0 8px;color:white;font-size:22px}}li{{margin:7px 0}}.rule{{height:3px;width:68px;background:linear-gradient(90deg,var(--cyan),var(--green));border-radius:5px;margin:24px 0}}.body{{font-size:17px;color:#d7e4f4}}.action{{margin-top:30px;padding:20px 22px;border:1px solid rgba(112,244,197,.3);border-radius:14px;background:rgba(112,244,197,.06)}}.action strong{{display:block;color:var(--green);font-size:12px;letter-spacing:.1em;text-transform:uppercase;margin-bottom:6px}}.note{{margin-top:30px;padding-top:20px;border-top:1px solid var(--border);color:var(--muted);font-size:12px}}footer{{padding:24px 0;color:var(--muted);font-size:12px;text-align:center}}@media(max-width:500px){{.tag{{font-size:10px}}.wrap{{width:calc(100% - 22px)}}}}</style></head><body><div class="wrap"><header><div class="brand">REDEEMED <span>HACKER PRO</span></div><div class="tag">Security awareness</div></header><a class="back" href="/posts/">&#8592; All cybersecurity posts</a><article><div class="meta">{html.escape(category)} &nbsp; / &nbsp; <time datetime="{html.escape(date, quote=True)}">{html.escape(date)}</time></div><h1>{html.escape(title)}</h1><div class="rule"></div><p class="body">{html.escape(body)}</p><div class="action"><strong>Try this</strong>{html.escape(action)}</div><section class="expanded-guidance"><h2>Why this matters</h2><p>{html.escape(detail)}</p><h2>Practical checks</h2><ol>{steps_html}</ol><h2>Considerations for small teams</h2><p>{html.escape(team_note)}</p></section><div class="action"><strong>For business teams</strong>Explore RHP's <a href="/services/business-security-awareness.html">90-minute online workshop</a> or use the <a href="/small-business-cybersecurity-checklist.html">free small-business checklist</a>.</div><p class="note">Cybersecurity awareness information. Adapt advice to your device, account, and organization policies.</p></article><footer>&copy; Redeemed Hacker Pro &middot; Stay aware. Stay secure.</footer></div></body></html>'''
def write_index(items):
    POSTS.mkdir(parents=True, exist_ok=True)

    # Show the newest article for each topic on the learning hub. Older article
    # URLs remain published and in the sitemap, but the index stays focused.
    latest_by_topic = {}
    for item in items:
        topic_key = norm(item.get('topic') or item.get('title', ''))
        if not topic_key:
            continue
        previous = latest_by_topic.get(topic_key)
        if previous is None or item.get('date', '') >= previous.get('date', ''):
            latest_by_topic[topic_key] = item

    visible_items = sorted(
        latest_by_topic.values(),
        key=lambda x: (x.get('date', ''), x.get('title', '')),
        reverse=True
    )
    rows = []
    for x in visible_items:
        rows.append(
            f'<li class="post-item">'
            f'<time>{html.escape(str(x.get("date", "")))}</time>'
            f'<span class="dash">—</span> '
            f'<a href="/{html.escape(str(x.get("path", "")), quote=True)}">'
            f'{html.escape(str(x.get("title", "")))}</a> '
            f'<span class="category">'
            f'{html.escape(str(x.get("category", "")))}</span>'
            f'</li>'
        )
    listing = '\n'.join(rows) or (
        '<li class="post-item">No posts published yet.</li>'
    )
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Practical cybersecurity guidance for small businesses and digital teams, with actionable tips, trusted resources and a free business checklist.">
<title>Small-Business Cybersecurity Guides and Tips | Redeemed Hacker Pro</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
:root {{
  --bg: #07101f;
  --panel: #0c1b30;
  --cyan: #42d9f4;
  --green: #70f4c5;
  --text: #edf5ff;
  --muted: #a4b5cc;
  --border: rgba(100,180,230,.2);
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  min-height: 100vh;
  background: radial-gradient(ellipse at top, #102746 0%, var(--bg) 58%);
  color: var(--text);
  font-family: Manrope, Arial, sans-serif;
  line-height: 1.7;
}}
.wrap {{ width: min(1000px, calc(100% - 32px)); margin: 0 auto; }}
header {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 24px 0;
  border-bottom: 1px solid var(--border);
}}
.brand {{ font-size: 19px; font-weight: 800; letter-spacing: -.04em; }}
.brand span {{ color: var(--cyan); }}
.tag {{
  color: var(--green);
  font: 12px 'DM Mono', monospace;
  letter-spacing: .08em;
  text-transform: uppercase;
}}
main {{ padding: 48px 0 64px; }}
.eyebrow {{
  color: var(--green);
  font: 12px 'DM Mono', monospace;
  letter-spacing: .1em;
  text-transform: uppercase;
}}
h1 {{
  margin: 12px 0;
  color: white;
  font-size: clamp(32px, 6vw, 52px);
  line-height: 1.15;
  letter-spacing: -.045em;
}}
.intro {{ color: var(--muted); margin-bottom: 28px; }}
.panel {{
  padding: clamp(18px, 4vw, 32px);
  border: 1px solid var(--border);
  border-radius: 20px;
  background: linear-gradient(145deg, rgba(12,27,48,.96), rgba(7,16,31,.96));
  box-shadow: 0 24px 80px rgba(0,0,0,.22);
}}
ol {{ list-style: none; padding: 0; margin: 0; }}
.post-item {{
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 8px;
  padding: 16px 0;
  border-bottom: 1px solid var(--border);
}}
.post-item:last-child {{ border-bottom: 0; }}
time, .category {{
  color: var(--muted);
  font: 12px 'DM Mono', monospace;
}}
a {{ color: var(--cyan); text-decoration: none; }}
a:hover {{ color: var(--green); text-decoration: underline; }}
.dash {{ color: var(--muted); }}
.category {{
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 2px 8px;
}}
.back {{
  display: inline-block;
  margin-top: 28px;
  color: var(--green);
  font-size: 14px;
}}
footer {{
  padding: 24px 0;
  border-top: 1px solid var(--border);
  color: var(--muted);
  font-size: 12px;
  text-align: center;
}}
@media (max-width: 600px) {{
  .post-item {{ gap: 6px; }}
  .category {{ font-size: 10px; }}
}}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div class="brand">REDEEMED <span>HACKER PRO</span></div>
  <div class="tag">Security awareness</div>
</header>
<main>
  <div class="eyebrow">Learn · Protect · Stay aware</div>
  <h1>Cybersecurity guides and practical tips</h1>
  <p class="intro">Clear, practical guidance for small businesses, digital teams and anyone responsible for protecting everyday business accounts and information.</p>
  <section class="panel featured-cta" aria-label="Business cybersecurity workshop">
    <div class="eyebrow">FOR SMALL BUSINESSES AND DIGITAL TEAMS</div>
    <h2>Turn good security advice into safer team habits.</h2>
    <p class="intro">Explore RHP's practical 90-minute live online cybersecurity-awareness workshop, request a written proposal or start with the free checklist.</p>
    <div class="cta-links">
      <a href="/services/business-security-awareness.html">Explore the 90-minute workshop</a>
      <a href="mailto:support@redeemedhackerpro.com?subject=Request%20a%20business%20workshop%20proposal">Request a proposal by email</a>
      <a href="/small-business-cybersecurity-guide.html">Read the small-business cybersecurity guide</a>
      <a href="/small-business-cybersecurity-checklist.html">Get the free checklist</a>
      <a href="/workshop-overview.html">View the workshop overview</a>
    </div>
  </section>
  <section class="panel">
    <ol>{listing}</ol>
  </section>
  <a class="back" href="/">&larr; Return to Redeemed Hacker Pro</a>
</main>
<footer>&copy; Redeemed Hacker Pro &middot; Stay aware. Stay secure.</footer>
</div>
</body>
</html>'''
    (POSTS / 'index.html').write_text(page, encoding='utf-8')


def write_sitemap():
    """Canonicalize near-duplicate post versions and generate a canonical-only sitemap."""
    site_url = "https://redeemedhackerpro.com"
    sitemap_path = ROOT / "sitemap.xml"
    manifest = load(MANIFEST, {"items": []})
    items = manifest.get("items", [])

    # Select the newest published URL for each normalized topic. Older versions
    # remain live for existing links, but point search engines to this canonical.
    latest_by_topic = {}
    for item in items:
        topic_key = normalize_subject(item.get("topic") or item.get("title", ""))
        if not topic_key:
            continue
        previous = latest_by_topic.get(topic_key)
        if previous is None or item.get("date", "") >= previous.get("date", ""):
            latest_by_topic[topic_key] = item

    for item in items:
        article_path = ROOT / item.get("path", "")
        if not article_path.is_file():
            continue
        topic_key = normalize_subject(item.get("topic") or item.get("title", ""))
        canonical_item = latest_by_topic.get(topic_key, item)
        canonical_url = site_url + "/" + canonical_item["path"]
        canonical_tag = f'<link rel="canonical" href="{html.escape(canonical_url, quote=True)}">'
        article_html = article_path.read_text(encoding="utf-8")

        canonical_pattern = re.compile(r'<link\b[^>]*\brel=["\']canonical["\'][^>]*>', re.IGNORECASE)
        if canonical_pattern.search(article_html):
            article_html = canonical_pattern.sub(lambda _match: canonical_tag, article_html, count=1)
        else:
            article_html, inserted = re.subn(r"</head>", canonical_tag + "</head>", article_html, count=1, flags=re.IGNORECASE)
            if not inserted:
                raise SystemExit(f"Cannot add canonical link: missing </head> in {item['path']}")

        business_cta = (
            '<div class="action"><strong>For business teams</strong>'
            'Want a practical session for your staff? '
            '<a href="/services/business-security-awareness.html">Explore RHP\'s 90-minute online workshop</a> '
            'or use the <a href="/small-business-cybersecurity-checklist.html">free small-business checklist</a>.</div>'
        )
        if 'class="action"><strong>For business teams</strong>' not in article_html:
            article_html = article_html.replace(
                '</div><p class="note">',
                '</div>' + business_cta + '<p class="note">',
                1
            )
        article_path.write_text(article_html, encoding="utf-8")

    urls = {
        "/",
        "/privacy.html",
        "/terms.html",
        "/posts/",
        "/agency-partnerships.html",
        "/work-with-us.html",
        "/small-business-cybersecurity-checklist.html",
        "/small-business-cybersecurity-guide.html",
        "/workshop-overview.html",
    }

    services_dir = ROOT / "services"
    if services_dir.exists():
        for path in services_dir.rglob("*.html"):
            if path.is_file():
                urls.add("/" + path.relative_to(ROOT).as_posix())

    for item in latest_by_topic.values():
        urls.add("/" + item["path"])

    entries = "\n".join(
        "  <url>\n"
        f"    <loc>{html.escape(site_url + path, quote=True)}</loc>\n"
        "  </url>"
        for path in sorted(urls)
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )
    sitemap_path.write_text(sitemap, encoding="utf-8")

def main():
    p=argparse.ArgumentParser(); p.add_argument('--limit',type=int,default=5); p.add_argument('--date',help='UTC date YYYY-MM-DD'); a=p.parse_args()
    if not 1<=a.limit<=MAX_PER_RUN: raise SystemExit(f'--limit must be 1–{MAX_PER_RUN}')
    today=a.date or datetime.now(timezone.utc).strftime('%Y-%m-%d')
    try: datetime.strptime(today,'%Y-%m-%d')
    except ValueError: raise SystemExit('--date must be YYYY-MM-DD')
    topics=load(TOPICS_FILE,[]); manifest=load(MANIFEST,{'items':[],'daily_counts':{}}); items=manifest.setdefault('items',[]); counts=manifest.setdefault('daily_counts',{})
    subject_group_by_topic = {
        normalize_subject(topic.get('topic', '')): normalize_subject(
            topic.get('subject_group') or topic.get('topic', '')
        )
        for topic in topics
        if topic.get('topic')
    }
    already=int(counts.get(today,0)); limit=min(a.limit,max(0,MAX_PER_DAY-already))
    if not limit: print(f'Daily cap reached ({MAX_PER_DAY}) for {today}; nothing published.'); return
    titles={norm(x.get('title','')) for x in items}; hashes={x.get('content_hash') for x in items}
    published_topics={normalize_subject(x.get('topic','')) for x in items if x.get('topic')}
    for f in POSTS.rglob('*.html') if POSTS.exists() else []:
        try: m=re.search(r'<h1>(.*?)</h1>',f.read_text(encoding='utf-8'),re.S|re.I)
        except OSError: continue
        if m:
            article_title = html.unescape(m.group(1))
            titles.add(norm(article_title))
            published_topics.add(normalize_subject(article_title))
    # Derive curated groups after scanning article headings as well as the
    # manifest, so a post missing from the manifest cannot bypass group checks.
    published_groups={
        subject_group_by_topic.get(topic_key, topic_key)
        for topic_key in published_topics
        if topic_key
    }
    created=[]
    for i,t in enumerate(topics):
        if len(created)>=limit: break
        name=str(t.get('topic','')).strip(); category=str(t.get('category','Cybersecurity')).strip(); tip=str(t.get('tip','')).strip(); action=str(t.get('action','')).strip()
        if not name or not tip or not action: print(f'CHECK: skipped incomplete topic {name!r}'); continue
        subject_key = normalize_subject(name)
        subject_group = subject_group_by_topic.get(subject_key, subject_key)
        duplicate_reason = find_duplicate_subject(
            name,
            published_topics,
            candidate_group=subject_group,
            published_groups=published_groups,
        )
        if duplicate_reason:
            print(f'DUPLICATE SUBJECT: skipped {name} ({duplicate_reason})')
            continue
        title=name; body=tip; fp=digest(title+' '+body+' '+action)
        detail=str(t.get('detail','')).strip()
        steps=t.get('steps',[])
        team_note=str(t.get('team_note','')).strip()
        problems=check(title,body,action,detail,steps,team_note)
        if problems: print(f'CHECK: rejected {title!r}: {problems}'); continue
        if norm(title) in titles or fp in hashes: print(f'DUPLICATE: skipped {title}'); continue
        slug=slugify(name+'-'+hashlib.sha1(fp.encode()).hexdigest()[:8]); rel=Path('posts')/today[:4]/today[5:7]/(slug+'.html'); out=ROOT/rel; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(render(title,category,body,action,today,detail,steps,team_note),encoding='utf-8')
        item={'date':today,'topic':name,'title':title,'category':category,'path':rel.as_posix(),'content_hash':fp}; items.append(item); created.append(item); titles.add(norm(title)); hashes.add(fp); published_topics.add(subject_key); published_groups.add(subject_group)
    counts[today]=already+len(created); MANIFEST.parent.mkdir(parents=True,exist_ok=True); MANIFEST.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8'); write_index(items); write_sitemap()
    print(f'Created {len(created)} post(s) for {today}; daily count {counts[today]}/{MAX_PER_DAY}.')
    for x in created: print(f'PASS: {x["path"]} — {x["title"]}')
    if not created: print('No new posts passed checks. No content was published.')
if __name__=='__main__': main()
