---
name: sav-to-spss-view
description: 将 SPSS .sav 文件转为可视化 PNG 截图或 HTML，模拟 SPSS 数据视图，用于无 SPSS 软件时交作业
triggers:
  - ".sav 文件"
  - "SPSS 数据"
  - "没有 SPSS"
  - "sav 可视化"
  - "数据视图 截图"
---

# SPSS .sav 文件转可视化视图

## 触发条件
用户有 `.sav`（SPSS 数据文件）需要处理，但没有 SPSS 软件，希望生成可视化截图或 HTML 替代。

## 核心步骤

### 1. 安装 pyreadstat
```bash
pip install pyreadstat -q
```

### 2. 读取 .sav 文件
```python
import pyreadstat
import pandas as pd

df, meta = pyreadstat.read_sav("文件路径.sav")
df.columns = ['Id', 'Gender', 'Salary']  # 根据实际列名调整
```

### 3. 数据操作
```python
# 按某列排序
sorted_df = df.sort_values('Salary', ascending=False).reset_index(drop=True)

# 条件筛选
high_df = df[df['Salary'] > 40000]

# 新增计算列
df['income'] = df['Salary'] * (1 + (df['Salary'] > 40000) * 0.1 + 0.1)

# 分组统计
stats = df.groupby('Gender')['Salary'].agg(['mean', 'count', 'std', 'min', 'max'])
```

### 4. 生成 PNG 截图（模仿 SPSS 数据视图风格）
```python
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
plt.rcParams['font.family'] = ['Arial Unicode MS', 'STHeiti', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

fig, ax = plt.subplots(figsize=(10, 9))
ax.axis('off')
fig.patch.set_facecolor('#f0f4f8')

table_data = []
for i, row in df.iterrows():
    table_data.append([i+1, int(row['Id']), row['Gender'],
                       f"${row['Salary']:,.0f}", f"${row['income']:,.0f}"])

col_labels = [' ', 'Id', 'Gender', 'Salary', 'income']
table = ax.table(
    cellText=table_data, colLabels=col_labels,
    cellLoc='center', loc='center', bbox=[0, 0, 1, 1]
)
table.auto_set_font_size(False)
table.set_fontsize(10)

# 表头：深蓝底白字
for j in range(len(col_labels)):
    table[(0, j)].set_facecolor('#2c5e8a')
    table[(0, j)].set_text_props(color='white', fontweight='bold')
    table[(0, j)].set_height(0.08)

# 交替行颜色
for i in range(len(table_data)):
    for j in range(len(col_labels)):
        table[(i+1, j)].set_facecolor('#eaf3fb' if i % 2 == 0 else 'white')
        table[(i+1, j)].set_height(0.048)

ax.set_title('标题', fontsize=13, color='#2c5e8a', fontweight='bold', pad=14)
plt.tight_layout()
plt.savefig('输出.png', dpi=150, bbox_inches='tight', facecolor='#f0f4f8')
plt.close()
```

### 5. HTML 版本（SPSS 数据编辑器风格，可直接浏览器截图）
深蓝标题栏 + 交替行色，保存为 .html 后用浏览器打开截图。

## 踩坑记录
- pyreadstat 必须单独安装，pandas 本身无法读写 .sav
- matplotlib 中文字体：Mac 用 `Arial Unicode MS`，Linux 用 `STHeiti`
- income 公式等价变形：`salary * (1 + (salary > 40000)*0.1 + 0.1)` → >40000 时 ×1.2，否则 ×1.1
