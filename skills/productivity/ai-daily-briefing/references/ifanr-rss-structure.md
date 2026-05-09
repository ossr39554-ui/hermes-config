# 爱范儿 RSS / APPSO 内容源调研

**时间：2026-05-08 | 结论状态：已核实**

## 关键发现

### 爱范儿 RSS
- 全站 RSS：`https://www.ifanr.com/feed`
- `ifanr.com/app/feed` 返回空（不是有效 feed）
- 全站 RSS 包含爱范儿、AppSo（APPSO）、董车会等旗下所有品牌内容
- APPSO 文章在 RSS 中**没有独立的 category 标签**，散落在"产品""软件""AI"等分类下

### APPSO（AppSo）现状
- APPSO 曾是独立品牌（微信号 appsolution），现已整合进爱范儿主站
- 线上入口：`https://www.ifanr.com/app`（APPSO 专区页，JS 渲染）
- curl 直接抓取 `ifanr.com/app` 返回空（JS 渲染内容）
- 无独立 RSS，无独立分类标签

### 对 AI 日报的影响
- APPSO 的 App/数码/消费电子评测文章不属于 AI 资讯，**对 AI 日报无增量价值**
- APPSO 里跟 AI 相关的内容（如 AI 视频工具 Vidu Claw）已归入"产品/AI"分类，被全站 RSS 覆盖
- **结论：无需单独处理 APPSO RSS，爱范儿全站 RSS 已够用**

## 常见误区
- ❌ `ifanr.com/app/feed` 不是有效 RSS
- ❌ APPSO 没有独立 RSS（微信公众号也没有官方 RSS）
- ❌ 在 RSS 中搜索 "APPSO" 或 "appsolution" 标签找不到对应文章（文章混在主分类下）

## 方案 B 可行性（如需精准追踪 APPSO）
- 需要自建 RSSHub 实例（Docker on 8.135.0.166）
- 路由：`rsshub.app/wechat/mp/home/:biz`（需微信公众号 biz 参数）
- 当前障碍：SSH 无法访问 8.135.0.166（密钥未配置）
- 如需推进，需先解决服务器 SSH 访问问题
