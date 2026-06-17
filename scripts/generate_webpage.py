#!/usr/bin/env python3
"""
设计四部提示词库 — 网页生成器
扫描 prompts/ 目录下的所有 .md 文件，生成静态导航网页到 docs/
"""
import os
import re
import json
import hashlib
from datetime import datetime

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")
DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "docs")
TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), "..", "templates")

# 分类配置
CATEGORIES = [
    {"id": "01-tiepian",       "name": "直播间贴片",       "icon": "🖼️", "desc": "商品展示卡、促销标签、倒计时、引导关注等直播间视觉贴片"},
    {"id": "02-product-image", "name": "商品主图/详情图",   "icon": "📦", "desc": "商品主图、详情页、场景图、白底图等电商商品视觉"},
    {"id": "03-live-stream-bg","name": "直播间背景/场景",   "icon": "🎬", "desc": "直播间背景、场景搭建、虚拟背景等环境视觉"},
    {"id": "04-social-creative","name": "社媒素材",        "icon": "📱", "desc": "抖音/小红书/视频号等社媒平台的创意设计素材"},
    {"id": "05-brand-visual",  "name": "品牌视觉规范",     "icon": "🎨", "desc": "品牌色、字体、VI 规范等品牌视觉提示词"},
    {"id": "06-ai-workflow",   "name": "AI工作流",        "icon": "⚡", "desc": "元提示词、工作流组合、批量生成等效率类提示词"},
]

STATUS_BADGE = {
    "active":  '<span style="background:#00cec9;color:#000;padding:2px 8px;border-radius:10px;font-size:11px;">✅ 可用</span>',
    "draft":   '<span style="background:#fdcb6e;color:#000;padding:2px 8px;border-radius:10px;font-size:11px;">📝 草稿</span>',
    "deprecated": '<span style="background:#ff6b6b;color:#fff;padding:2px 8px;border-radius:10px;font-size:11px;">⚠️ 废弃</span>',
}

def parse_frontmatter(content):
    """Parse YAML frontmatter from markdown"""
    m = re.match(r'^---\n(.*?)\n---\n(.*)', content, re.DOTALL)
    if not m:
        return {}, content
    
    frontmatter = {}
    for line in m.group(1).split('\n'):
        line = line.strip()
        if ':' in line and not line.startswith('#'):
            key, _, val = line.partition(':')
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if val.startswith('['):
                try:
                    val = json.loads(val.replace("'", '"'))
                except:
                    val = [v.strip().strip('"') for v in val.strip('[]').split(',') if v.strip()]
            frontmatter[key] = val
    content_body = m.group(2).strip()
    return frontmatter, content_body

def scan_prompts():
    """Scan all prompts directory and return prompt metadata"""
    prompts = []
    for cat in CATEGORIES:
        cat_dir = os.path.join(PROMPTS_DIR, cat["id"])
        if not os.path.isdir(cat_dir):
            continue
        for fname in sorted(os.listdir(cat_dir)):
            if not fname.endswith('.md') or fname.startswith('_'):
                continue
            fpath = os.path.join(cat_dir, fname)
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            fm, body = parse_frontmatter(content)
            
            # Extract title
            title = fm.get('title', fname.replace('.md', ''))
            # Extract first line as description
            desc = fm.get('description', '')
            if not desc:
                first_line = body.split('\n')[0].strip().lstrip('#> \t')
                desc = first_line[:120] if len(first_line) > 120 else first_line
            
            status = fm.get('status', 'active')
            tags = fm.get('tags', [])
            if isinstance(tags, str):
                tags = [tags]
            
            prompts.append({
                "title": title,
                "file": fname,
                "path": os.path.join(cat["id"], fname),
                "category": cat["id"],
                "description": desc,
                "status": status,
                "tags": tags,
                "author": fm.get('author', ''),
                "version": fm.get('version', '1.0'),
                "created": fm.get('created', ''),
                "content": content,  # Full markdown content for offline embedding
            })
    return prompts

def generate_html(prompts):
    """Generate the complete HTML page"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    total = len(prompts)
    
    # Group prompts by category
    cat_prompts = {c["id"]: [] for c in CATEGORIES}
    for p in prompts:
        if p["category"] in cat_prompts:
            cat_prompts[p["category"]].append(p)
    
    html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>设计四部 · AI 提示词工程库</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", sans-serif;
    background: #0e0e12;
    color: #e8e8f0;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
  }
  .container { max-width: 1100px; margin: 0 auto; padding: 32px 24px 60px; }
  
  /* Header */
  header {
    display: flex; align-items: center; justify-content: space-between;
    padding-bottom: 28px; border-bottom: 1px solid #2a2a3a; margin-bottom: 32px; flex-wrap: wrap; gap: 12px;
  }
  .logo h1 { font-size: 22px; font-weight: 700; letter-spacing: -0.3px; }
  .logo p { font-size: 13px; color: #9898b0; margin-top: 4px; }
  .badge { font-size: 12px; padding: 4px 14px; border-radius: 20px; background: rgba(108,92,231,0.15); color: #6c5ce7; border: 1px solid rgba(108,92,231,0.25); }
  
  /* Stats */
  .stats { display: flex; gap: 20px; margin-bottom: 32px; flex-wrap: wrap; }
  .stat-card {
    background: #16161d; border: 1px solid #2a2a3a; border-radius: 10px;
    padding: 16px 20px; flex: 1; min-width: 120px; text-align: center;
  }
  .stat-card .num { font-size: 28px; font-weight: 700; color: #6c5ce7; }
  .stat-card .label { font-size: 12px; color: #686880; margin-top: 4px; }
  
  /* Categories */
  .cat-card {
    background: #16161d; border: 1px solid #2a2a3a; border-radius: 12px;
    margin-bottom: 20px; overflow: hidden;
  }
  .cat-header {
    padding: 16px 20px; display: flex; align-items: center; gap: 12px;
    border-bottom: 1px solid #2a2a3a; cursor: pointer; user-select: none;
    transition: background .15s;
  }
  .cat-header:hover { background: rgba(108,92,231,0.04); }
  .cat-header .icon { font-size: 24px; }
  .cat-header .cat-name { font-size: 16px; font-weight: 600; }
  .cat-header .cat-count { font-size: 12px; color: #686880; margin-left: auto; }
  .cat-header .arrow { transition: transform .2s; color: #686880; }
  .cat-header .arrow.open { transform: rotate(180deg); }
  .cat-desc { font-size: 12px; color: #686880; margin-top: 2px; }
  
  .cat-body { padding: 12px 20px; }
  .cat-body.collapsed { display: none; }
  
  /* Prompt list */
  .prompt-item {
    display: flex; align-items: center; gap: 12px;
    padding: 12px; border-radius: 8px;
    transition: background .12s; cursor: pointer;
  }
  .prompt-item:hover { background: rgba(108,92,231,0.06); }
  .prompt-item .info { flex: 1; min-width: 0; }
  .prompt-item .title { font-size: 14px; font-weight: 500; color: #e8e8f0; }
  .prompt-item .desc { font-size: 12px; color: #686880; margin-top: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .prompt-item .meta { display: flex; gap: 8px; align-items: center; flex-shrink: 0; }
  .prompt-item .tag { font-size: 11px; padding: 2px 8px; border-radius: 10px; background: #1e1e28; color: #9898b0; border: 1px solid #2a2a3a; }
  .no-prompts { text-align: center; padding: 32px; color: #686880; font-size: 14px; }
  .no-prompts .emoji { font-size: 32px; display: block; margin-bottom: 10px; }
  
  /* Toolbar */
  .toolbar { margin-bottom: 20px; display: flex; gap: 10px; flex-wrap: wrap; }
  .search-box {
    flex: 1; min-width: 200px; padding: 10px 14px;
    background: #1e1e28; border: 1px solid #2a2a3a; border-radius: 8px;
    color: #e8e8f0; font-size: 14px; outline: none;
  }
  .search-box:focus { border-color: #6c5ce7; box-shadow: 0 0 0 3px rgba(108,92,231,0.15); }
  .filter-btn {
    padding: 8px 16px; border-radius: 8px; font-size: 13px;
    background: #1e1e28; border: 1px solid #2a2a3a; color: #9898b0;
    cursor: pointer; transition: all .12s;
  }
  .filter-btn:hover { border-color: #686880; color: #e8e8f0; }
  .filter-btn.active { background: rgba(108,92,231,0.12); border-color: rgba(108,92,231,0.3); color: #6c5ce7; }
  
  /* Footer */
  footer { margin-top: 40px; padding-top: 20px; border-top: 1px solid #2a2a3a; text-align: center; font-size: 12px; color: #585870; }
  footer a { color: #6c5ce7; text-decoration: none; }
  
  /* Prompt detail modal */
  .modal-overlay {
    display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.7);
    z-index: 100; align-items: center; justify-content: center; padding: 20px;
    backdrop-filter: blur(4px);
  }
  .modal-overlay.show { display: flex; }
  .modal {
    background: #16161d; border: 1px solid #2a2a3a; border-radius: 14px;
    max-width: 720px; width: 100%; max-height: 80vh; overflow-y: auto;
    box-shadow: 0 20px 60px rgba(0,0,0,0.5);
  }
  .modal-header {
    padding: 16px 20px; border-bottom: 1px solid #2a2a3a;
    display: flex; align-items: center; justify-content: space-between;
    position: sticky; top: 0; background: #16161d; z-index: 1;
  }
  .modal-header h2 { font-size: 16px; font-weight: 600; }
  .modal-close {
    width: 32px; height: 32px; border-radius: 8px; border: none;
    background: #1e1e28; color: #9898b0; cursor: pointer; font-size: 16px;
    display: flex; align-items: center; justify-content: center;
  }
  .modal-close:hover { background: #2a2a3a; color: #e8e8f0; }
  .modal-body { padding: 20px; }
  .modal-body pre {
    background: #1e1e28; border: 1px solid #2a2a3a; border-radius: 8px;
    padding: 16px; font-size: 13px; line-height: 1.7; overflow-x: auto;
    white-space: pre-wrap; word-break: break-word; color: #c8c8d8;
  }
  .modal-body .fm-row { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 12px; }
  .modal-body .fm-item { font-size: 12px; color: #686880; }
  .modal-body .fm-item strong { color: #9898b0; }
  .copy-btn {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 8px 16px; border-radius: 8px; font-size: 13px; font-weight: 500;
    background: #6c5ce7; color: #fff; border: none; cursor: pointer;
    margin-top: 12px; transition: all .12s;
  }
  .copy-btn:hover { background: #7d6ff0; box-shadow: 0 2px 12px rgba(108,92,231,0.3); }
  
  @media (max-width: 600px) {
    .container { padding: 20px 16px; }
    .stat-card .num { font-size: 22px; }
    .prompt-item { flex-wrap: wrap; }
  }
</style>
</head>
<body>
<div class="container">

  <!-- Header -->
  <header>
    <div class="logo">
      <h1>🎨 设计四部 · AI 提示词工程库</h1>
      <p>电商设计团队 · AI 提示词工程化实战体系</p>
    </div>
    <span class="badge">v1.0</span>
  </header>

  <!-- Stats -->
  <div class="stats">
    <div class="stat-card">
      <div class="num">''' + str(total) + '''</div>
      <div class="label">提示词总数</div>
    </div>
    <div class="stat-card">
      <div class="num">''' + str(len(CATEGORIES)) + '''</div>
      <div class="label">场景分类</div>
    </div>
    <div class="stat-card">
      <div class="num">''' + str(sum(1 for p in prompts if p["status"] == "active")) + '''</div>
      <div class="label">可用</div>
    </div>
  </div>

  <!-- Toolbar -->
  <div class="toolbar">
    <input type="text" class="search-box" id="searchBox" placeholder="🔍 搜索提示词名称、标签、描述…" oninput="filterPrompts()">
    <button class="filter-btn active" onclick="filterByStatus(this, 'all')">全部</button>
    <button class="filter-btn" onclick="filterByStatus(this, 'active')">✅ 可用</button>
    <button class="filter-btn" onclick="filterByStatus(this, 'draft')">📝 草稿</button>
  </div>

  <!-- Categories -->
  <div id="categories">'''

    for cat in CATEGORIES:
        prompts_in_cat = cat_prompts[cat["id"]]
        count = len(prompts_in_cat)
        active_count = sum(1 for p in prompts_in_cat if p["status"] == "active")
        
        html += f'''
    <div class="cat-card" data-category="{cat["id"]}">
      <div class="cat-header" onclick="toggleCat(this)">
        <span class="icon">{cat["icon"]}</span>
        <div>
          <div class="cat-name">{cat["name"]}</div>
          <div class="cat-desc">{cat["desc"]}</div>
        </div>
        <span class="cat-count">{active_count}/{count}</span>
        <span class="arrow">▼</span>
      </div>
      <div class="cat-body">'''
        
        if prompts_in_cat:
            for p in prompts_in_cat:
                status_badge = STATUS_BADGE.get(p["status"], STATUS_BADGE["draft"])
                tags = ''.join(f'<span class="tag">{t}</span>' for t in p["tags"][:3])
                html += f'''
        <div class="prompt-item" data-status="{p["status"]}" onclick="showPrompt('{p["path"]}')">
          <div class="info">
            <div class="title">{p["title"]} {status_badge}</div>
            <div class="desc">{p["description"]}</div>
          </div>
          <div class="meta">
            {tags}
          </div>
        </div>'''
        else:
            html += f'''
        <div class="no-prompts">
          <span class="emoji">📭</span>
          还没有提示词，等待添加…
        </div>'''
        
        html += '''
      </div>
    </div>'''

    html += '''
  </div>

  <footer>
    <p>设计四部 · 更新于 ''' + now + ''' · 共 ''' + str(total) + ''' 个提示词 · 离线工作</p>
  </footer>
</div>

<!-- Modal -->
<div class="modal-overlay" id="modal">
  <div class="modal">
    <div class="modal-header">
      <h2 id="modalTitle">提示词</h2>
      <button class="modal-close" onclick="closeModal()">✕</button>
    </div>
    <div class="modal-body" id="modalBody">
      <div class="fm-row" id="modalMeta"></div>
      <pre id="modalContent">加载中…</pre>
      <button class="copy-btn" onclick="copyPrompt()">📋 复制提示词</button>
    </div>
  </div>
</div>

<script>
// ==================== 嵌入的提示词数据 ====================
const PROMPT_DATA = ''' + json.dumps({p["path"]: p["content"] for p in prompts}, ensure_ascii=False) + ''';

const PROMPTS = ''' + json.dumps(prompts, ensure_ascii=False) + ''';

function toggleCat(header) {
  const body = header.nextElementSibling;
  const arrow = header.querySelector('.arrow');
  body.classList.toggle('collapsed');
  arrow.classList.toggle('open');
}

function filterPrompts() {
  const q = document.getElementById('searchBox').value.toLowerCase();
  document.querySelectorAll('.prompt-item').forEach(item => {
    const title = item.querySelector('.title')?.textContent?.toLowerCase() || '';
    const desc = item.querySelector('.desc')?.textContent?.toLowerCase() || '';
    item.style.display = (title.includes(q) || desc.includes(q)) ? '' : 'none';
  });
  document.querySelectorAll('.cat-card').forEach(cat => {
    const visible = [...cat.querySelectorAll('.prompt-item')].some(p => p.style.display !== 'none');
    cat.style.display = visible ? '' : 'none';
  });
}

function filterByStatus(btn, status) {
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('.prompt-item').forEach(item => {
    if (status === 'all') { item.style.display = ''; return; }
    item.style.display = item.dataset.status === status ? '' : 'none';
  });
  document.querySelectorAll('.cat-card').forEach(cat => {
    const visible = [...cat.querySelectorAll('.prompt-item')].some(p => p.style.display !== 'none');
    cat.style.display = visible ? '' : 'none';
  });
}

function showPrompt(path) {
  document.getElementById('modal').classList.add('show');
  
  const p = PROMPTS.find(x => x.path === path);
  document.getElementById('modalTitle').textContent = p ? p.title : '提示词';
  
  if (p) {
    let meta = '';
    if (p.author) meta += '<span class="fm-item"><strong>作者</strong> ' + p.author + '</span>';
    if (p.version) meta += '<span class="fm-item"><strong>版本</strong> ' + p.version + '</span>';
    if (p.created) meta += '<span class="fm-item"><strong>创建</strong> ' + p.created + '</span>';
    document.getElementById('modalMeta').innerHTML = meta;
  }
  
  // Load from embedded data (offline-capable)
  const text = PROMPT_DATA[path] || '// 提示词内容未嵌入\n// 请重新运行生成脚本';
  const parts = text.split('## Prompt');
  const promptText = parts.length > 1 ? '## Prompt' + parts[1] : text;
  document.getElementById('modalContent').textContent = promptText;
}

function closeModal() {
  document.getElementById('modal').classList.remove('show');
}

function copyPrompt() {
  const text = document.getElementById('modalContent').textContent;
  navigator.clipboard.writeText(text).then(() => {
    const btn = document.querySelector('.copy-btn');
    btn.textContent = '✅ 已复制';
    setTimeout(() => btn.innerHTML = '📋 复制提示词', 2000);
  });
}

document.getElementById('modal').addEventListener('click', function(e) {
  if (e.target === this) closeModal();
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') closeModal();
});
</script>
</body>
</html>'''

    return html

def main():
    print("🔍 扫描提示词文件...")
    prompts = scan_prompts()
    print(f"   找到 {len(prompts)} 个提示词")
    
    for p in prompts:
        print(f"   [{p['status']}] {p['category']}/{p['file']} — {p['title']}")
    
    print("\n📝 生成导航网页...")
    html = generate_html(prompts)
    
    os.makedirs(DOCS_DIR, exist_ok=True)
    outpath = os.path.join(DOCS_DIR, "index.html")
    with open(outpath, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"   ✅ 网页已生成: {outpath}")
    
    # Also update CATALOG.md
    print("\n📝 更新 CATALOG.md...")
    update_catalog(prompts)
    print("   ✅ CATALOG.md 已更新")

def update_catalog(prompts):
    """Auto-generate CATALOG.md"""
    lines = [
        "# 设计四部 AI 提示词工程库 — 完整目录",
        "",
        f"> 自动生成于 {datetime.now().strftime('%Y-%m-%d %H:%M')} · 共 {len(prompts)} 个提示词",
        "",
    ]
    
    for cat in CATEGORIES:
        p_list = [p for p in prompts if p["category"] == cat["id"]]
        status_emoji = {"active": "✅", "draft": "📝", "deprecated": "⚠️"}
        
        lines.append(f"## {cat['icon']} {cat['name']}")
        lines.append("")
        lines.append(f"| 提示词 | 版本 | 状态 |")
        lines.append(f"|--------|------|------|")
        
        if p_list:
            for p in p_list:
                s = status_emoji.get(p["status"], "📝")
                lines.append(f"| **{p['title']}** - {p['description'][:60]} | v{p['version']} | {s} |")
        else:
            lines.append(f"| — | — | 📝 待添加 |")
        
        lines.append("")
    
    catalog_path = os.path.join(os.path.dirname(__file__), "..", "CATALOG.md")
    with open(catalog_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

if __name__ == "__main__":
    main()
