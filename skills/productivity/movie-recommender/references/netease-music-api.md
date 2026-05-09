# 网易云音乐 API 参考（2026-05 实测）

## 歌手热门歌曲列表
**端点**: `GET https://music.163.com/api/artist/{artistID}`

返回字段：
- `artist.name` — 歌手名
- `hotSongs[]` — 50首热门歌曲，按平台热度排序
  - `songs[].name` — 歌名
  - `songs[].id` — 歌曲ID
  - `songs[].popularity` — 热度值（0-100，100为最高）
  - `songs[].album.name` — 专辑名
  - `songs[].album.publishTime` — 发行时间（Unix ms）
  - `songs[].duration` — 时长（毫秒）

**用法**：先搜索歌手获取ID，再调此端点
```python
url = f"https://music.163.com/api/artist/{artist_id}"
req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0',
    'Referer': 'https://music.163.com/'
})
```

## 搜索歌曲
**端点**: `GET https://music.163.com/api/search/get?s={keyword}&type=1&limit=20`

返回搜索结果，含 `popularity` 字段（同上，但用于搜索场景）。

## 榜单详情
**端点**: `GET https://music.163.com/api/toplist/detail?id={榜单ID}`

| 榜单ID | 名称 |
|--------|------|
| 3778678 | 云音乐热歌榜 |
| 19723756 | 飙升榜 |
| 3779629 | 新歌榜 |

返回 `tracks[]` — 本周前200首曲目列表（`first`=歌名，`second`=歌手）。

## 已知坑
- `popularity` 字段对同一艺人的所有歌往往都返回100，无法用这个字段做艺人内的相对排序
- 艺人内的真实热度排序**以 `api/artist/{id}` 返回的 `hotSongs` 顺序为准**（已确认薛之谦API返回50首已按热度排列）
- 播放量（亿播放）数字在API中不直接暴露，需要查单曲详情或平台公开数据

## 歌手ID参考（实测）
| 歌手 | ID |
|------|-----|
| 薛之谦 | 5781 |
| 林俊杰 | 3684 |
