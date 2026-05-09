# The Verge 点击失效的解决方法

## 问题描述

The Verge 使用客户端 JS 事件处理（`onclick` 绑定而非标准 `<a href>` 导航）。点击 `<article>` 元素或文章标题链接时，浏览器地址栏不变，页面不跳转，`browser_click` 工具报告成功但实际未导航。

## 识别方法

点击后执行 `browser_console` `window.location.href`，如果 URL 不变说明点击失效。

## 解决方法

### 方法 1：Google 搜索文章标题（推荐）

```js
// 在浏览器 console 中执行：
const title = document.querySelector('h2')?.textContent || document.title;
window.open(`https://www.google.com/search?q=${encodeURIComponent(title + ' site:theverge.com')}`, '_blank');
```

然后从 Google 搜索结果复制真实文章链接。

### 方法 2：从 DOM 提取链接后人工构造

The Verge 文章 URL 格式为：
```
https://www.theverge.com/YYYY/MM/DD/article-id/slug
```

从列表页提取所有链接：
```js
// 在浏览器 console 执行
const links = Array.from(document.querySelectorAll('a[href]'))
  .filter(a => a.href.includes('theverge.com/202'))
  .map(a => ({ text: a.textContent.trim().slice(0,60), href: a.href }));
console.table(links);
```

### 方法 3：绕过 The Verge 列表页

直接访问 The Verge 的 AI 专题频道或品牌专题页（如 `/openai`、`/anthropic`），通常有更稳定的导航结构。

## 注意事项

- The Verge 的 `<article>` 元素有点击处理，但 `href` 属性指向的是用于追踪的中间 URL，非真实文章地址
- 文章 ID（如 `27744057`）无法从列表页 DOM 可靠获取，建议用 Google 搜索
- The Verge AMP 页面（`theverge.com/-/...`）可能有不同的链接结构
