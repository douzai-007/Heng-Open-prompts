---
title: "商品卡贴片 — Midjourney 通用模板"
category: "01-tiepian"
subcategory: "商品展示"
author: "设计四部"
version: "1.0"
created: "2026-06-17"
status: "draft"
tags:
  - "贴片"
  - "商品展示"
  - "Midjourney"
  - "通用模板"
---

# 商品卡贴片 — Midjourney 通用模板

> 直播间商品展示贴片的 Midjourney 提示词模板，覆盖简约商务、高端质感、促销风格等多种场景。

## 适用场景

抖音直播间商品展示贴片，用于展示商品外观、价格、卖点。可配合后续叠加文字排版使用。

## 输入参数

- **商品名：** `{{product_name}}`
- **风格：** `{{style}}`（简约商务 / 高端质感 / 潮流时尚 / 科技感 / 国潮风）
- **主色调：** `{{color}}`
- **形状：** `{{shape}}`（圆角矩形 / 不规则形状 / 卡片+阴影）

## Prompt

```
E-commerce livestream product showcase overlay card for "{{product_name}}",
style: {{style}}, {{shape}},
color palette: {{color}} with complementary accents,
clean minimalist layout, product-focused composition,
suitable for Douyin/TikTok live shopping stream overlay,
high quality, sharp text, gradient background,
soft shadows, professional lighting
--ar 9:16 --style raw
```

## 使用示例

**输入：**
- 商品：冰丝速干T恤
- 风格：简约商务
- 色调：#6c5ce7
- 形状：圆角矩形

**输出：**
```
E-commerce livestream product showcase overlay card for "冰丝速干T恤",
style: 简约商务, 圆角矩形,
color palette: #6c5ce7 with complementary accents,
clean minimalist layout, product-focused composition,
suitable for Douyin/TikTok live shopping stream overlay,
high quality, sharp text, gradient background,
soft shadows, professional lighting
--ar 9:16 --style raw
```

## 迭代记录

- **v1.0** (2026-06-17): 初始版本，通用商品卡贴片模板
