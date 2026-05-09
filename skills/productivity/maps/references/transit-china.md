# Transit API for China (广州/Guangzhou)

## Status Summary

| API | 广州覆盖 | 需要Key | 免费额度 | 状态 |
|-----|---------|---------|---------|------|
| OSRM | ❌ 无公交 | 否 | N/A | 不适用 |
| OpenRouteService | 有限 | 是(免费) | 有限 | 可用但不推荐 |
| **高德地图** | **✅ 全** | **是** | **足够个人使用** | **推荐** |

---

## 高德地图 Web 服务 API（推荐）

### 1. 申请 Key

1. 打开 https://console.amap.com/dev/key/app
2. 登录（手机号 + 验证码，大陆号）
3. 「创建应用」→ 填写应用名称（如 "Hermes工具"）
4. 添加 Key：「Web服务」类型 ✅
5. 勾选「公交/路径规划」API
6. 实名认证（支付宝人脸，1分钟）
7. 复制 Key，格式：`xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

### 2. 公交路径查询

**Endpoint:**
```
https://restapi.amap.com/v3/direction/transit/integrated
```

**必填参数:**
| 参数 | 含义 | 示例 |
|------|------|------|
| `key` | 你的高德 API Key | `2a3b4c5d6e...` |
| `origin` | 起点经纬度 | `113.3187,23.1105` |
| `destination` | 终点经纬度 | `113.2697,23.1383` |
| `city` | 出发城市中文名 | `广州` |
| `destination city` | 目的城市中文名 | `广州` |

**可选参数:**
| 参数 | 含义 | 默认值 |
|------|------|------|
| `strategy` | 换乘策略 1-5 | 1（时间最短）|
| `nightflag` | 夜班车 0/1 | 0 |
| `datatype` | 数据类型 json/xml | json |

**Strategy 取值:**
- `1` 最快捷
- `2` 最经济
- `3` 最舒适
- `4` 换乘最少
- `5` 步行最少

**调用示例（curl）：**
```bash
curl -s "https://restapi.amap.com/v3/direction/transit/integrated?\
key=你的KEY\
&origin=113.3187,23.1105\
&destination=113.2697,23.1383\
&city=广州\
&destinationcity=广州\
&strategy=1" | python3 -m json.tool
```

**返回结构（摘要）：**
```json
{
  "count": "3",
  "route": {
    "transits": [
      {
        "duration": 1800,          // 总耗时（秒）
        "distance": 11000,          // 总距离（米）
        "segments": [
          {
            "bus": {
              "buslines": [{
                "name": "广州地铁3号线",
                "duration": 600,
                "distance": 5000
              }]
            }
          },
          {
            "walking": {
              "distance": 300,
              "duration": 240
            }
          }
        ]
      }
    ]
  }
}
```

### 3. 地理编码（地址→坐标，高德自带）

如果需要先把地名转成坐标，用高德地理编码 API：

```
https://restapi.amap.com/v3/geocode/geo?address=广州塔&city=广州&key=你的KEY
```

返回：`location: "113.3187,23.1105"`

### 4. 费用说明

- 个人开发者：每天 **5000 次**调用
- 一个月 **15万次**，完全够用
- 超额后 Key 会被限速，不会被扣费（无付费不会自动超支）

### 5. 快速验证 Key 是否有效

```bash
curl "https://restapi.amap.com/v3/geocode/geo?address=广州塔&city=广州&key=你的KEY"
```

返回 `status: "1"` 表示正常；`status: "0"` 表示 Key 无效或配额用尽。

---

## OpenRouteService（备用，非中国首选）

免费注册：https://openrouteservice.org/dev/#/signup

```bash
curl -s "https://api.openrouteservice.org/v2/directions/transit-foot?\
api_key=你的ORS_KEY&\
start=113.3187,23.1105&\
end=113.2697,23.1383"
```

⚠️ 广州公交数据质量不如高德，覆盖也有限。仅作备用。
