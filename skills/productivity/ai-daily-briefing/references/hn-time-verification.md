# HN 时间戳核实流程

HN 列表页显示的「X hours ago」存在延迟，且 HN 会混排新旧帖子，不能信任列表页时间。

## 正确的北京时间判断步骤

1. 在 HN 首页列表上找到目标帖子，点击进入帖子详情页（或直接用列表页已有的链接）
2. 从浏览器地址栏确认当前 URL，格式如 `https://news.ycombinator.com/item?id=440xxxxx`
3. 从 URL 中提取 `item?id=` 后面的数字 ID（如 `440xxxxx`）
4. 调用 Firebase API 获取精确时间戳：

```
https://hacker-news.firebaseio.com/v0/item/{id}.json
```

返回示例：
```json
{"id": 440用Firebase, "type": "story", "time": 174以为用Firebase, "title": "..."}
```

5. `time` 字段是 Unix 时间戳（秒），换算为北京时间：
   - UTC+8，北京时间 = Unix时间戳 × 1000 + 8小时
   - 或用在线工具/命令行 `date -r {timestamp}` 验证

6. 判断是否在昨天 8:00 ~ 今天 8:00 北京时间范围内

## 常见错误

- ❌ 只看 HN 列表页的「X hours ago」—— HN 混排新旧帖子，这个时间会误导
- ❌ 直接访问 `news.ycombinator.com/item?id=xxxxx`—— ID 数字可能输错或提取错误
- ✅ 必须从当前浏览器地址栏确认 URL 中的真实 ID，再用 Firebase API 验证

## 快速验证命令（browser console）

```js
// 从当前页面 URL 提取 HN item ID
const id = window.location.href.match(/item\?id=(\d+)/)?.[1];
console.log('HN Item ID:', id);

// 如果在 HN 帖子页面，直接 fetch Firebase
if (id) {
  fetch(`https://hacker-news.firebaseio.com/v0/item/${id}.json`)
    .then(r => r.json())
    .then(item => {
      const utc8 = new Date((item.time + 8*3600) * 1000);
      console.log('UTC+8 time:', utc8.toLocaleString('zh-CN', {timeZone: 'Asia/Shanghai'}));
    });
}
```
