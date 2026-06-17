# 设计四部 AI 提示词工程库 — 贡献指南

## 如何添加一个提示词

1. **复制模板** → 从 `templates/prompt-template.md` 复制到对应分类目录
2. **填写 frontmatter**
   ```yaml
   title: "商品卡贴片 — 白色家电风格"
   category: "01-tiepian"
   status: "active"
   tags: ["贴片", "商品展示", "白色家电"]
   ```
3. **编写提示词正文** → 确保 `## Prompt` 区域的内容可直接复制使用
4. **运行检查** → `python scripts/check_repo.py`
5. **提交 PR**

## 命名规范

- 文件名使用小写英文连字符: `product-card-white-appliance.md`
- 避免空格和中文文件名
- 同一分类下的文件按字母序排列

## Frontmatter 规范

| 字段 | 必填 | 说明 |
|------|------|------|
| `title` | ✅ | 提示词标题（中文） |
| `category` | ✅ | 分类 ID (01-tiepian 等) |
| `status` | ✅ | active / draft / deprecated |
| `version` | 建议 | 语义化版本 |
| `author` | 建议 | 创建者 |
| `tags` | 建议 | 标签列表 |
| `created` | 建议 | 创建日期 |

## 评审标准

合并前检查清单：
- [ ] Frontmatter 完整
- [ ] 提示词可独立复制使用
- [ ] 变量用 `{{双花括号}}` 标记
- [ ] 无模型特定指令（通用化）
