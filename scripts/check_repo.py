#!/usr/bin/env python3
"""
设计四部提示词库 — 质量检查脚本
检查 frontmatter 完整性、文件命名规范、必填字段等
"""
import os
import re
import sys

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")

REQUIRED_FRONTMATTER = ["title", "category", "status"]
VALID_STATUSES = ["active", "draft", "deprecated"]
VALID_CATEGORIES = [
    "01-tiepian", "02-product-image", "03-live-stream-bg",
    "04-social-creative", "05-brand-visual", "06-ai-workflow"
]

errors = 0
warnings = 0

def check_frontmatter(filepath, relpath):
    global errors, warnings
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check frontmatter exists
    m = re.match(r'^---\n(.*?)\n---\n', content, re.DOTALL)
    if not m:
        print(f"  ❌ 缺少 frontmatter: {relpath}")
        errors += 1
        return ""
    
    fm_text = m.group(1)
    
    # Parse simple key: value pairs
    fm = {}
    for line in fm_text.split('\n'):
        line = line.strip()
        if ':' in line and not line.startswith('#'):
            key, _, val = line.partition(':')
            fm[key.strip()] = val.strip().strip('"').strip("'")
    
    # Check required fields
    for field in REQUIRED_FRONTMATTER:
        if field not in fm:
            print(f"  ❌ 缺少必填字段 '{field}': {relpath}")
            errors += 1
    
    # Check status
    status = fm.get('status', '')
    if status and status not in VALID_STATUSES:
        print(f"  ⚠️ 无效状态 '{status}'（应为 active|draft|deprecated）: {relpath}")
        warnings += 1
    
    # Check title
    if not fm.get('title', ''):
        print(f"  ⚠️ title 为空: {relpath}")
        warnings += 1
    
    return status

def check_filename(filepath, relpath):
    global errors
    fname = os.path.basename(filepath)
    if not fname.endswith('.md'):
        print(f"  ❌ 非 .md 文件: {relpath}")
        errors += 1
        return
    if fname.startswith('_'):
        return  # Skip files starting with underscore (notes, etc.)
    if ' ' in fname:
        print(f"  ⚠️ 文件名含空格（建议用连字符）: {relpath}")
        warnings += 1

def main():
    global errors, warnings
    print("=" * 50)
    print("🔍 设计四部提示词库 — 质量检查")
    print("=" * 50)
    
    if not os.path.isdir(PROMPTS_DIR):
        print(f"\n❌ 目录不存在: {PROMPTS_DIR}")
        sys.exit(1)
    
    total = 0
    for root, dirs, files in os.walk(PROMPTS_DIR):
        for fname in sorted(files):
            if not fname.endswith('.md'):
                continue
            filepath = os.path.join(root, fname)
            relpath = os.path.relpath(filepath, os.path.join(PROMPTS_DIR, ".."))
            total += 1
            print(f"\n📄 {relpath}")
            check_filename(filepath, relpath)
            check_frontmatter(filepath, relpath)
    
    print(f"\n{'=' * 50}")
    print(f"📊 统计: {total} 个文件, {errors} 个错误, {warnings} 个警告")
    if errors > 0:
        print("❌ 请修复错误后重新检查")
        sys.exit(1)
    else:
        print("✅ 检查通过!")
        return 0

if __name__ == "__main__":
    main()
