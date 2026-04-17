# Hyrox 数据采集说明

## 数据来源
- 网站：hyresult.com
- 采集方式：WebFetch 抓取服务端渲染的 HTML
- 采集时间：2026-04-15

## 网站数据结构

### 三级页面
1. **Event 页面** (`/event/{id}`) — 赛事概况，各组别参赛单位数 + 运动员总人数
2. **Ranking 页面** (`/ranking/{event-category}`) — 排名列表，每页 100 条，含：排名、姓名、年龄段、总成绩
3. **Result 页面** (`/result/{result_id}`) — 个人详细成绩，含 8 个 workout 分项时间 + 8 段跑步时间 + Roxzone 时间

### 报名人次 vs 报名队伍数量
- Event 页面右上角显示的是**报名人次**（双人赛每队算 2 人，接力赛每队算 4 人）
- 各组别旁边的数字是**报名队伍数量**（个人赛=1个人，双人赛=1队，接力赛=1队）
- 换算公式：报名人次 = 个人赛人数 + 双人赛队数×2 + 接力赛队数×4
- **分析竞争难度用"报名队伍数量"**，因为奖牌按队伍/个人发放

### URL 命名规则
- Event: `/event/s{season}-{year}-{city}`
- Ranking: `/ranking/s{season}-{year}-{city}-hyrox-{category}`
- Category 名称：men, women, pro-men, pro-women, doubles-men, doubles-women, doubles-mixed, pro-doubles-men, pro-doubles-women, team-relay-men, team-relay-women, team-relay-mixed
- 香港 S7 特殊：使用 elite-men/elite-women 而非 pro

### Result 页面数据字段
- `t_total`: 总时间（秒）
- `t_ra`: 跑步总时间（秒）
- `t_w1` ~ `t_w8`: 8 个 workout 时间（秒）
  - w1=SkiErg, w2=Sled Push, w3=Sled Pull, w4=Burpee Broad Jump
  - w5=Row, w6=Farmers Carry, w7=Sandbag Lunges, w8=Wall Balls
- 每个字段附带 percentile 和 score
- 详细 split 表包含约 33 个计时点（每个 station 的 Roxzone In/Out + Workout In/Out）

## 已采集数据

### 完整数据（全量排名）
- 上海秋 S8 2025：Men 913/914, Women 426, Pro Men 227, Pro Women 76
- 深圳 S8 2025：Men 918/928, Women 456/461, Pro Men 282/285, Pro Women 82/83
- 香港 S8 2025：Men 1190, Women 521 (519 AG counted), Pro Men 92, Pro Women 39

### Top 100 数据
- 北京 S7 2024：Men/Women/Pro Men top100, Pro Women 34 (full)
- 香港 S7 2024：Men/Women top100, Elite 14 each (full)
- 北京 S8 2025：Men/Women/Pro Men top100, Pro Women 78 (full)
- 北京春 S8 2026：Men/Women/Pro Men top100, Pro Women 93 (full)
- 武汉 S8 2026：部分数据（来自初次对话）

### 可疑数据
- 上海 S7 2025 的详细排名数据与深圳 S8 数据高度重叠
  - 可能原因：网站 URL 路由问题或 agent 抓取时发生了重定向
  - 这站的 event overview 数据（组别人数）是可靠的
- 香港 S8 2025：已于 2026-04-14 重新抓取并验证，数据正确（全量排名）

## 待采集数据
- [ ] 双人赛各站年龄段分布
- [ ] 接力赛数据
- [ ] Workout 分项数据（需逐个抓取 /result/ 页面）
- [ ] 上海 S7 的真实排名数据（需验证 URL）
- [ ] 各站 30-34 年龄段的完整排名（不只前 100）
