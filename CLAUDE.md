# 墨晚记账 — 项目文档

## 产品简介

墨晚记账是一款 Windows 桌面记账应用，帮助用户记录日常花销（人民币），支持两级分类管理和数据统计。

## 技术栈

| 组件 | 技术 | 版本 |
|------|------|------|
| 桌面框架 | PySide6 (Qt for Python) | 6.11.1 |
| 运行环境 | Python | 3.14.0 |
| 数据库 | SQLite3 | 内置 |
| 图表 | matplotlib | 3.11.0 |
| 打包工具 | PyInstaller | 6.21.0 |

### 为什么选择 Python + PySide6？

- **安装包小巧**（约 50MB），比 Electron 方案（~150MB）轻量
- **Python 语言简单**，Claude Code 生成 Python 桌面应用代码成熟稳定
- **原生 Windows 风格**，用户使用体验流畅自然
- **SQLite3 内置**，零配置开箱即用
- **打包为 .exe**，最终用户双击即可运行

## 项目结构

```
mowan记账/
├── CLAUDE.md                  # 项目文档（本文件）
├── requirements.txt           # Python 依赖清单
├── main.py                    # 程序入口
├── database.py                # SQLite 数据库操作
├── models.py                  # 数据模型
├── ui/
│   ├── __init__.py
│   ├── main_window.py         # 主窗口（页面切换导航）
│   ├── add_expense.py         # 新增记账页面
│   ├── expense_list.py        # 账单列表页面
│   └── statistics.py          # 统计图表页面
├── resources/
│   └── styles/
│       └── style.qss          # 全局样式表
├── data/                      # 运行时生成（数据库文件）
└── build/                     # 打包输出目录
```

## 分类体系（两级）

| 一级分类 | 二级分类 |
|---------|---------|
| 🍜 餐饮饮食 | 三餐主食、零食饮料、外卖点餐、水果生鲜 |
| 🚗 交通出行 | 公共交通、打车/网约车、加油充电、停车费、车辆保养 |
| 🏠 居住生活 | 房租/房贷、水电燃气、物业费、家居用品 |
| 🛍️ 购物消费 | 服装鞋帽、美妆护肤、数码电子、日用百货 |
| 🎮 娱乐休闲 | 影视会员、游戏充值、运动健身、旅游度假 |
| 🏥 医疗健康 | 看病就医、药品购买、体检、医疗保险 |
| 📚 学习提升 | 书籍购买、课程培训、学习用品 |
| 🎁 人情社交 | 聚餐请客、红包礼金、孝敬父母 |
| 📱 通讯网络 | 手机话费、网络宽带 |
| 📦 其他 | 其他支出 |

## 功能清单

- [x] 新增记账（金额、二级分类、日期、备注）
- [x] 账单列表（按月筛选、表格展示、编辑、删除）
- [x] 统计图表（分类饼图 + 每日支出柱状图）
- [x] 数据持久化（SQLite 本地存储）
- [x] 数据导出（CSV）
- [ ] 打包为 Windows .exe 安装包

## 运行方式

```bash
# 安装依赖
pip install -r requirements.txt

# 启动应用
python main.py

# 打包为 EXE
pyinstaller --name "墨晚记账" --windowed --onefile --add-data "resources;resources" main.py
```

## 数据库设计

### categories 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 分类 ID |
| name | TEXT | 分类名称 |
| level | INTEGER | 1=一级分类，2=二级分类 |
| parent_id | INTEGER | 二级分类所属的一级分类 ID（一级为 NULL） |

### expenses 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 记录 ID |
| amount | REAL | 金额（元） |
| category_id | INTEGER | 关联二级分类 ID |
| date | TEXT | 日期（YYYY-MM-DD） |
| note | TEXT | 备注 |
| created_at | TEXT | 创建时间 |

## 迭代历史

### v1.0（当前版本）
- Phase 1：项目搭建 + 核心记账功能 ✅
- Phase 2：统计图表 + 数据管理 ✅
- Phase 3：界面美化 + 打包 🔄
