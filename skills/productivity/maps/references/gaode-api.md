# 高德地图 API 参考

## 当前可用能力（用户 Key: 708a6cf2a5b23192ff5059cd5d413cb6）

### 已确认可用
- **地理编码** `geocode/geo` — 地名→坐标，精准
- **驾车导航** `direction/driving` — 路径规划，距离/时间/打车费

### 已确认不可用
- **公交路径规划** `direction/transit` — `INSUFFICIENT_PRIVILEGES (10012)`  
  原因：Key 缺少公交服务权限，需在控制台「添加服务」

### 关键发现
- 高德 Key 分类型：JS API Key / Web 服务 API Key
- 同一 Key 可能只有部分服务权限，需在控制台逐一开通
- 开通路径：https://console.amap.com/dev/key/app → 应用 → 添加服务 → 勾选「公交路径规划」

## 常用端点

```
地理编码:
https://restapi.amap.com/v3/geocode/geo?key={KEY}&address={地址}&city={城市}&output=json

逆地理编码:
https://restapi.amap.com/v3/geocode/regeo?key={KEY}&location={经度},{纬度}&output=json

驾车规划:
https://restapi.amap.com/v3/direction/driving?key={KEY}&origin={经度},{纬度}&destination={经度},{纬度}&output=json
```

## 响应字段说明（驾车）

```python
route.paths[0].distance   # 米
route.paths[0].duration   # 秒
route.taxi_cost           # 打车预估，元
route.paths[0].strategy   # 路线策略，如"速度最快"
route.paths[0].tolls      # 通行费，元
route.paths[0].toll_distance  # 收费路段长度，米
```

## 免费额度
- 个人开发者：每日 5000 次（地理编码/导航合计）
- 超限会返回 `10011` 错误码

## OSRM 备选（无需 Key）
- 端点: `https://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}`
- 只支持驾车/步行/骑行，无公共交通
- SSL 问题：macOS 系统 Python 可能报 `CERTIFICATE_VERIFY_FAILED`，直接用 curl 绕过后再处理
