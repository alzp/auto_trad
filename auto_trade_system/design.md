欧易小型自动化交易软件v1
1．支持切换模拟盘模式和实盘模式。
2.用户只需要创建交易策略，系统通过OPENAI获得分析结果，决定买入/卖出。
3.其中创建交易策略包含以下字段：交易对、策略类型、风险等级、投资金额。
4.支持支持多种策略类型：网格交易、定投策略、趋势策略、区间策略、突破交易、反
转交易、移动平均策略、布林带策略等；当前版本只需要支持网格交易、趋势策略、
区间策略这三种即可。
5.风险等级划分：保守、稳健、激进。
6.投资金额：不可超过当前账户可用余额(USDT)。
7.创建策略后，在合理时间执行任务并通过prompt让openai返回分析结果，其中
prompt的示例下文中的“Al分析提示词”所描述。
8.通过AI分析结果，执行策略结果。（买入/卖出)。
9.展示策略执行记录，包括策略执行结果、AI分析结果(包含提示词、AI响应等信息)、。
10.展示交易记录。
11.提供可视化图表：账户资产概览、交易趋势、最近交易、每日收益、累计收益、资
产分布等信息等。
12. 使用的“AI分析提示词”如下：
作为一名资深的加密货币交易专家，请分析${symbo1}的市场状况并提供交易建议。
分析应包括市场趋势评估、支撑与阻力位的确认、风险评估，以及针对不同交易策略的具体建议。
当前市场数据：
1.当前价格:${current_price}USDT
2.24小时数据：
	-最高:${high24h_price}USDT
	-最低:${low24h_price}USDT
	-成交量：${volCcy24h_price}USDT
3.时间周期分析：
1. 1小时周期(最近100根k线):
		平均价格:${avg_price}USDT
		价格区间:${min_price}-${max_price}USDT
		价格变化:${price_change}
		成交量趋势：decreasing/increasing
2.  4小时周期(最近100根K线):
		平均价格:${avg_price}USDT
		价格区间:${min_price}-${max_price}USDT
		价格变化：${price_change}
		成交量趋势：decreasing/increasing
3.  日线周期(最近30天)：
		平均价格:${avg_price}USDT
		价格区间：${min_price}-${max_price}USDT
		价格变化：${price_change}
		成交量趋势：decreasing/increasing

分析目标：
1. 市场趋势评估：根据时间周期数据，判断市场是处于上升、下降还是横盘趋势。
2.支撑与阻力确认：识别关键支撑位和阻力位。
3.风险评估：结合波动性和成交量趋势，评估风险为低、中、高。
4.操作建议：根据当前市场状况，提供买入、卖出或持有建议，并建议交易量占总资金的百分比。

策略建议：
请针对以下七种交易策略提供具体建议：
1.网格交易：提供适合当前市场的价格网格范围以及网格步长建议。
2.趋势交易：判断是否适合趋势跟踪，若是，请提供趋势跟随的入场与止损位置。
3.区间交易：确定区间范围及区间内的买入和卖出点。
4.突破交易：判断当前是否适合突破交易，并给出突破点、止损点和止盈点。
5.反转交易：提供反转信号判断，并建议入场、止损与止盈点。
6.移动平均策略：提供短期和长期均线的交叉信号以及入场、止损与止盈点。
7、布林带策略：提供布林带上轨与下轨触及时的买入和卖出点，止损和止盈点的设置。

返回格式：
请以json 格式返回结果，包含以下字段：
{
	"trend":"upward/downward/sideways",
	"action":"buy/sell/hold",
	"volume_percentage": 0-100,
	"support_level": float,
	"resistance_level": float,
	"risk_level":"low/medium/high",
	"grid_strategy":{
		"grid_lower_bound":float,
		"grid_upper_bound":float,
		"grid_step":float
	},
	"trend_strategy": {
	  "entry_price":float,
	  "stop_loss":float,
	  "take_profit":float
	  },  
	  "range_strategy":{
		"range_lower_bound":float,
		"range_upper_bound":float,
		"buy_price":float,
		"sell_price":float
	  },
	  "breakout_strategy":{
		"breakout_point":float,
		"stop_loss":float,
		"take_profit":float	  
	  },
	  "reversal_strategy":{
		"reversal_signal":"pattern/indicator",
		"entry_price":float,
		"stop_loss":float,
		"take_profit":float
	  },
	  "ma_strategy":{
		"short_term_ma":float,
		"long_term_ma":float,
		"entry_signal":"cross_up/cross_down",
		"stop_loss":float,
		"take_profit":float
	  },
	  
	  "bollinger_strategy":{
			"upper_band":float,
			"lower_band":float,
			"middle_band":float,
			"entry_signal":"upper_band_touch/lower_band_touch",
			"stop_loss":float,
			"take_profit":float
	  
	  },
	  "mean_reversion_strategy":{
		"mean_value":float,
		"entry_signal":"price_far_from_mean",
		"stop_loss":float,
		"take_profit":float
	  
	  },
	  "analysis_summary":"简要分析说明"
}
技术栈：
- 后端 ： Django
- 数据库： MySQL
- 前端: Django template
- 前端图标库 ：ECharts 或 chart.js
- 实时数据推送 : Django channels（websocket）
- 欧易api sdk python-okx

开发需知：
1. 已经通过下面的命令创建好Django应用，无需再创建基础文件，请在当前已经代码文件的基础上进行开发
python3 -m venv env/auto_trade
source env/auto_trade/bin/activate
pip install django
cd projects/
django-admin startproject auto_trade_system
cd auto_trade_system
django-admin startapp okx_trade

2.已经通过以下命令创建好数据库；
CREATE DATABASE auto_trading DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'trading'@'localhost'IDENTIFIED BY 'trading123456' ;
GRANT ALL PRIVILEGES ON auto_trading.* TO 'trading'@'localhost';
FLUSH PRIVILEGES;
3. 
欧易API的使用文档如下，请详细阅读后进行开发：https://www.okx.com/docs-v5/zh/
4. 
编写代码过程中，需要把使用到的第三方依赖，更新到requirements.txt中


