---
name: vercel-serverchan-contact-form
description: 在 Vercel 托管的静态网站上，接一个联系表单后端，通过 Server酱推送到微信通知，无需服务器，完全零成本。
---

# Vercel + Server酱 联系表单（零成本微信推送后端）

## What
在静态网站（Vercel 托管）上接一个联系表单，访客提交后通过 Server酱推送微信通知，无需服务器。

## Stack
- **Frontend:** 静态 HTML 表单，fetch POST 到 `/api/contact`
- **Backend:** Vercel Serverless Function (`api/contact.js`)
- **通知:** Server酱（免费，每天500条，微信推送）
- **Cost:** ¥0

## Files
```
/
  api/
    contact.js        # Vercel Serverless Function
  about-contact.html  # 联系表单页面
  vercel.json        # minimal config（可省略）
```

## Setup Steps

### 1. Server酱配置
1. 微信搜「Server酱」公众号，关注
2. 打开 https://sct.ftqq.com/ ，GitHub 登录
3. 点「SendKey」→ 复制 `SCT...` KEY

### 2. Vercel 环境变量
Vercel 项目后台 → Settings → Environment Variables：
```
SERVERCHAN_SEND_KEY = SCT...（你的KEY）
```

### 3. 核心代码

**api/contact.js**:
```javascript
export default async function handler(req, res) {
  if (req.method !== 'POST') {
    return res.status(405).json({ success: false, message: '只支持 POST 请求' });
  }

  const { name, wechat, phone, message } = req.body || {};

  if (!name || !wechat || !message) {
    return res.status(400).json({ success: false, message: '请填写必填项' });
  }

  const title = `📩 新联系请求 - ${name}`;
  const desp = [
    `**姓名：** ${name}`,
    `**微信：** ${wechat}`,
    phone ? `**手机：** ${phone}` : '',
    `**留言：**\n${message}`,
    ``,
    `---`,
    `来源：juliansol.com`
  ].filter(Boolean).join('\n');

  const SEND_KEY = process.env.SERVERCHAN_SEND_KEY;

  try {
    const url = `https://sctapi.ftqq.com/${SEND_KEY}.send`;
    const params = new URLSearchParams({ title, desp });

    const response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: params.toString()
    });

    const result = await response.json();

    if (result.code === 0 || result.code === 200) {
      return res.status(200).json({ success: true, message: '发送成功，我会尽快联系你！' });
    } else {
      return res.status(500).json({ success: false, message: '通知发送失败' });
    }
  } catch (err) {
    return res.status(500).json({ success: false, message: '网络异常' });
  }
}
```

### 4. Git workflow
每次修改后：
```bash
git add .
git commit -m "feat: ..."
git push
# Vercel 自动检测到 push，自动部署
```

## Key Points
- Vercel 自动识别 `api/` 目录下的 `.js` 文件作为 Serverless Functions，`vercel.json` 可省略
- 前端表单 fetch:
  ```javascript
  fetch('/api/contact', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, wechat, phone, message })
  })
  ```
- 免费额度：Vercel 100GB·h/月，Server酱每天500条
- 注意：Server酱推送依赖微信服务号，国内可用；Telegram 不适用（国内无法使用）

## 适用场景
- 个人网站联系表单，不想暴露微信/邮箱
- 想在微信端实时收到通知
- 不想维护独立服务器
