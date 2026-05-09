---
name: feishu-doc-scraper
description: 抓取需要登录的飞书云文档内容，通过点击目录逐节提取完整文本
triggers:
  - 爬取飞书文档
  - feishu doc scraper
  - 飞书文档内容抓取
  - 飞书云文档
---

# Feishu Doc Scraper

## Skill Description
抓取需要登录的飞书（飞书云文档）内容，适用于公开但未登录状态下只能看到部分内容的情况。通过点击目录章节逐节提取完整文本。

## Approach

### Step 1: 导航到文档
```
URL 格式: https://my.feishu.cn/docx/{document_id}
```

### Step 2: 尝试直接方法（均会失败）
```bash
# curl 直接请求 → 返回登录页
curl -s "https://my.feishu.cn/docx/{id}" 

# 飞书 Open API → 需要 access token
curl "https://open.feishu.cn/open-apis/docx/v1/documents/{id}"

# 导出为 Markdown → 需要登录
curl "https://my.feishu.cn/docx/{id}?exportFormat=markdown"

# 浏览器 JS 提取 DOM（通用方法）→ 内容截断
# Feishu 使用 shadow DOM，页面只渲染可见区域，TreeWalker 只能获取已加载内容
```

### Step 3: 成功方法 — 逐章完整滚动收集

**核心原则**：飞书使用虚拟滚动，每个章节点击后内容是分片懒加载的。只滚动一次会漏掉章节中间大量内容。必须**滚动到底（看到下一章标题出现）才算当前章节完成**。

1. 浏览器打开文档，等页面完全加载
2. 点击左侧目录的第一个章节（browser_click 目录链接）
3. **循环执行以下步骤**（每个章节需 8-15 次 PageDown）：
   - 按一次 PageDown（browser_press key='PageDown'）
   - 用 JS 收集当前可见文本（见下方收集函数）
   - **重复直到看到下一章节的标题出现在内容中** → 此时才说明当前章节完整
4. 点击下一个目录项，重复以上步骤
5. 所有章节收集完后，汇总写入文件

**实用技巧**：
- 在章节中间时，按 `End` 键可快速跳到章节底部（能看到下一章标题），再按 `Home` 回顶部开始收集
- 如果发现内容开始重复上一章节的结尾，说明已经滚过头了

1. 浏览器打开文档，等页面完全加载
2. 点击左侧目录的第一个章节（browser_click 目录链接）
3. **多次执行以下循环**（每个章节需 8-15 次 PageDown）：
   - 按一次 PageDown（browser_press key='PageDown'）
   - 用 JS 收集当前可见文本（见下方收集函数）
   - 重复直到看到下一章节标题出现
4. 换到下一个目录项，重复以上步骤

```javascript
// 收集当前可见文本（过滤掉导航、页脚等干扰内容）
(() => {
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null, false);
  let text = '';
  let prev = '';
  while(walker.nextNode()) {
    const t = walker.currentNode.textContent?.trim();
    if (t && t.length > 8 && !t.includes('document.cookie') && 
        !t.includes('跳转至首条评论') && !t.includes('帮助中心') && 
        !t.includes('效率指南') && !t.includes('feishu') && 
        !t.includes('function') && !t.includes('PerformanceObserver') && 
        !t.includes('s.pp') && !t.includes('DocxWhiteboardBlock') && 
        !t.includes('precollect') && !t.includes('header-v2') && 
        !t.includes('chrome-extension') && !t.includes('lsep') && 
        !t.includes('numToAttrib') && !t.includes('catalogRecordInfo') && 
        !t.includes('catalogueContentCallbacks') && !t.includes('fourthChunk') && 
        !t.includes('chunkStart') && !t.includes('chunkEnd')) {
      if (t !== prev && !/^\d+$/.test(t)) {
        text += t + '\n';
        prev = t;
      }
    }
  }
  return text;
})()
```

5. 所有章节收集完后，汇总写入文件

### Step 4: 提取图片（如需要）
```javascript
// 使用 browser_get_images 获取所有图片的 blob URL
// blob URL 需要飞书认证，无法直接下载
// 替代方案：用 browser_vision 分析图片内容
```

## Key Findings

- **飞书使用虚拟滚动（virtual scrolling）**：每个章节点击后只渲染当前视口内容，必须多次滚动（8-15次 PageDown）才能把整个章节的内容都加载出来。只滚动一次会漏掉章节中间大量内容。
- **Feishu 文档需要登录**：直接请求、API、导出均需要认证
- **Shadow DOM 截断内容**：常规 JS 提取只能获取视口内已渲染内容，超长文档被截断
- **点击目录触发渲染**：Feishu 是 SPA，点击目录才会动态加载对应章节的完整内容到 DOM
- **createTreeWalker 优于 querySelectorAll**：飞书 DOM 结构复杂，用 TreeWalker 能遍历所有文本节点
- **图片 blob 链接**：飞书图片是 `blob:https://my.feishu.cn/...` 格式，无法直接下载，需要登录态
- **"附件不支持打印"**：这是飞书内置水印提示语，不是正文内容

## ⚠️ 最关键的坑（血的教训）

**不要每次滚动后只截取当前可见内容就跳到下一章——这样会漏掉章节中间大量的内容！**

正确流程：
1. 点击章节标题
2. **反复按 PageDown + 收集文本**，直到看到下一章节的标题出现，才算这个章节完整
3. 再点击下一个章节标题，重复

错误流程（会导致大量内容丢失）：
- 点击 → 滚动一次 → 收集 → 跳到下一章 ❌

飞书使用虚拟滚动，每个章节的内容是分片懒加载的，只滚动一次只能抓到视口内的一小段。必须像"翻书"一样，滚动到底（下一章出现）才算完成当前章节。
- 不要用 browser_snapshot 的完整模式抓取（只能获取 accessibility tree，内容有限）
- 每次点击后要等页面渲染（约 500ms），再执行 JS 提取
- 提取时用 `substring` 限制长度（建议 8000-10000 chars），避免超长输出
- 目录可能有子章节（如 8. 我的总结 下的 1-5），需要额外点击子目录项
- 提取的内容包含目录侧边栏文字，需要用章节关键词过滤正文章节

## Verification
抓取完成后，用 vision 工具打开保存的 MD 文件，确认内容完整（尤其是后半部分章节）。
