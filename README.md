# 车主 App 用车权益增长、增量 LTV 与归因分析

这是一个面向数据分析岗位的中文作品集项目，主题是 **车主 App 爱车板块 / 用车权益商城的增长诊断、增量实验、LTV 与触点归因分析**。

项目使用 100% 合成数据，业务语境统一抽象为 `车主 App`、`爱车板块`、`用车权益商城`、`benefit services`。仓库不包含真实品牌、真实项目文档、真实截图、内部数值、调研原始结果或真实客户数据。

## 项目亮点

- 用 DMAIC / 运营改善思路组织报告：业务问题定义、VOC 信号、根因树、数据验证、实验评估、方案优先级。
- 覆盖权益产品增长的关键问题：曝光不足、入口弱、产品组合、价格/次数匹配、服务覆盖、人群选择。
- 同时展示 SQL 与 Python 能力：漏斗、画像、LTV、ROAS、payback、first/last/linear/time-decay 归因、holdout 增量实验、DID。
- 输出可面试讲述的中文报告、指标体系、数据字典、图表和 3 分钟 / 8 分钟讲稿。

## 如何运行

建议在项目根目录执行：

```bash
python3 -m growth_ltv run-all
```

一键命令会完成：

```text
data/synthetic/*.csv
output/analytics.sqlite
reports/benefit_growth_ltv_case.md
reports/figures/*.png
reports/tables/*.csv
output/solution_priority.csv
```

也可以分步运行：

```bash
python3 -m growth_ltv generate --out data/synthetic
python3 -m growth_ltv build-db --csv-dir data/synthetic --db output/analytics.sqlite
python3 -m growth_ltv analyze --db output/analytics.sqlite --report reports/benefit_growth_ltv_case.md
python3 -m growth_ltv score-solutions --db output/analytics.sqlite --out output/solution_priority.csv
```

## 目录结构

```text
growth_ltv/
  data_generation.py   # 合成用户、产品、触点、收入、VOC、实验数据
  database.py          # CSV 导入 SQLite
  analysis.py          # 执行 SQL、生成表格、图表和报告
  plotting.py          # 输出分析图表
  reporting.py         # 中文报告生成
  solutions.py         # 解决方案优先级导出
sql/
  01_benefit_funnel.sql
  02_buyer_profile.sql
  03_voc_behavior_validation.sql
  04_product_ltv_unit_economics.sql
  05_channel_cac_roas_payback.sql
  06_attribution_bias.sql
  07_incrementality_did.sql
  08_solution_priority.sql
docs/
  metric_framework.md
  data_dictionary.md
reports/
  benefit_growth_ltv_case.md
  figures/
  tables/
```

## 核心分析问题

1. 用车权益成交率低，是用户没看到、入口弱、产品不合适、服务覆盖有限，还是人群选错？
2. 爱车板块、商城入口、Banner、Push、短信、内容推文、活动页分别贡献多少访问、购买和毛利？
3. 已购用户画像能否指导精准触达和产品推荐？
4. 洗车、代驾、补胎、保养权益、组合包中，哪个产品包的 LTV、毛利、核销和复购更好？
5. first-touch、last-touch、linear、time-decay 归因口径会不会给出不同预算结论？
6. 个性化触达与产品组合策略相对 holdout/control 的真实增量是多少？
7. 如果只能优先做 3 个优化动作，应该先投资源位曝光、精准人群、入口改版、产品组合，还是服务覆盖？

## 数据表

主要合成表包括：

- `users`：城市层级、车型段、车龄、生命周期、App 活跃、服务偏好。
- `benefit_products`：权益产品、版本、价格、成本、服务次数、覆盖等级。
- `placements`：爱车板块入口、商城入口、Banner、Push、短信、内容推文、活动页等触点。
- `campaigns`：权益活动、目标人群、主推产品、预算与促销策略。
- `touch_events`：曝光、点击、商城访问、商品详情、购买意向、下单事件。
- `revenue_events`：订单收入、服务成本、毛利、核销、退款、复购。
- `survey_feedback`：合成 VOC 标签与严重度。
- `experiment_cells`：holdout / control / treatment 随机分组。
- `solution_scores`：解决方案收益、难度、预算、风险、预期增量评分。

## 验证

```bash
python3 -m compileall .
python3 tests/smoke_test.py
```

测试覆盖：

- 关键 ID 可 join。
- 事件时间不早于注册时间，订单时间不早于触达时间。
- 漏斗满足曝光 ≥ 点击 ≥ 商城访问 ≥ 商品详情 ≥ 意向 ≥ 下单。
- 收入、成本、毛利、退款率、核销率、实验分组比例在合理范围内。
- 8 个 SQL 文件均可执行且返回非空结果。
- 归因模型的 revenue credit 不重复膨胀。
- 中文报告、图表、方案优先级文件可一键生成。
- 合成数据不包含真实个人信息字段或真实业务敏感词。

## 面试讲法

这个项目适合用于说明三类能力：

- **业务拆解**：把“权益产品卖不动”拆成触达、入口、产品、价格、覆盖、人群和复购问题。
- **分析方法**：用 SQL/Python 做漏斗、画像、VOC 验证、LTV、ROAS、归因偏差和增量实验。
- **策略落地**：把结论转成 P0/P1/P2 运营动作，而不是停留在 dashboard 描述。

更完整的讲稿见 [INTERVIEW_TALK_TRACK.md](INTERVIEW_TALK_TRACK.md)。
