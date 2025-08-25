import os
import time
import math
import json
import hmac
import base64
from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests

from django.conf import settings


@dataclass
class MarketSnapshot:
    symbol: str
    current_price: float
    high24h: float
    low24h: float
    vol24h: float


class OkxClient:
    def __init__(self) -> None:
        self.api_key = settings.OKX_API_KEY
        self.api_secret = settings.OKX_API_SECRET
        self.api_passphrase = settings.OKX_API_PASSPHRASE
        self.is_simulation = bool(settings.OKX_IS_SIMULATION)
        self.base_url = "https://www.okx.com"
        # 支持代理配置，解决网络连接问题
        self.proxies = {
            'http': os.getenv('HTTP_PROXY', ''),
            'https': os.getenv('HTTPS_PROXY', '')
        }

    def _headers(self, method: str, endpoint: str, body: str = "") -> Dict[str, str]:
        timestamp = str(time.time())
        # 构造待签名字符串：时间戳+请求方法+请求路径+请求体
        message = timestamp + method + endpoint + body
        # 计算HMAC SHA256签名
        signature = base64.b64encode(
            hmac.new(
                self.api_secret.encode('utf-8'),
                message.encode('utf-8'),
                digestmod='sha256'
            ).digest()
        ).decode('utf-8')
        
        headers = {
            "OK-ACCESS-KEY": self.api_key,
            "OK-ACCESS-SIGN": signature,
            "OK-ACCESS-TIMESTAMP": timestamp,
            "OK-ACCESS-PASSPHRASE": self.api_passphrase,
            "Content-Type": "application/json",
        }
        if self.is_simulation:
            headers["x-simulated-trading"] = "1"
        return headers

    def get_ticker(self, symbol: str) -> MarketSnapshot:
        url = f"{self.base_url}/api/v5/market/ticker"
        endpoint = f"/api/v5/market/ticker?instId={symbol}"
        try:
            # 使用代理设置
            proxies = self.proxies if any(self.proxies.values()) else None
            
            # 公共API可以不使用签名，但为了一致性和未来可能的变化，我们还是提供签名
            resp = requests.get(
                url, 
                params={"instId": symbol}, 
                headers=self._headers("GET", endpoint),
                timeout=10, 
                proxies=proxies
            )
            resp.raise_for_status()
            data = resp.json().get("data", [{}])[0]
            return MarketSnapshot(
                symbol=symbol,
                current_price=float(data.get("last", 0)),
                high24h=float(data.get("high24h", 0)),
                low24h=float(data.get("low24h", 0)),
                vol24h=float(data.get("volCcy24h", 0) or 0),
            )
        except requests.exceptions.RequestException as e:
            # 如果网络连接失败，且处于模拟盘模式，返回模拟数据
            if self.is_simulation:
                print(f"网络连接失败，使用模拟数据: {e}")
                return MarketSnapshot(
                    symbol=symbol,
                    current_price=40000.0,  # 模拟价格
                    high24h=41000.0,
                    low24h=39000.0,
                    vol24h=100000000.0,
                )
            raise

    def place_order(self, inst_id: str, side: str, size: float, price: Optional[float] = None) -> Dict[str, Any]:
        # 模拟盘：直接返回本地模拟结果，便于前端立即看到交易记录
        if self.is_simulation:
            return {
                "simulated": True,
                "instId": inst_id,
                "side": side,
                "sz": str(size),
                "px": None if price is None else str(price),
                "ordType": "limit" if price is not None else "market",
                "orderId": f"sim-{int(time.time()*1000)}",
                "state": "filled",
            }

        # 实盘下单（已实现HMAC签名逻辑）
        url = f"{self.base_url}/api/v5/trade/order"
        endpoint = "/api/v5/trade/order"
        payload: Dict[str, Any] = {
            "instId": inst_id,
            "tdMode": "cash",
            "side": side,
            "ordType": "limit" if price is not None else "market",
        }
        if price is not None:
            payload["px"] = str(price)
        payload["sz"] = str(size)
        body = json.dumps(payload)
        
        try:
            # 使用代理设置
            proxies = self.proxies if any(self.proxies.values()) else None
            resp = requests.post(
                url, 
                json=payload, 
                headers=self._headers("POST", endpoint, body),
                timeout=10, 
                proxies=proxies
            )
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.RequestException as e:
            print(f"实盘下单失败: {e}")
            # 返回错误信息，便于前端展示
            return {"error": str(e), "status": "failed"}


def build_analysis_prompt(
    symbol: str,
    snapshot: MarketSnapshot,
    timeframe_1h: Dict[str, Any],
    timeframe_4h: Dict[str, Any],
    timeframe_1d: Dict[str, Any],
) -> str:
    return (
        "作为一名资深的加密货币交易专家，请分析${symbol}的市场状况并提供交易建议。\n"
        "分析应包括市场趋势评估、支撑与阻力位的确认、风险评估，以及针对不同交易策略的具体建议。\n"
        f"当前市场数据：\n"
        f"1.当前价格:{snapshot.current_price}USDT\n"
        f"2.24小时数据：\n-最高:{snapshot.high24h}USDT\n-最低:{snapshot.low24h}USDT\n-成交量:{snapshot.vol24h}USDT\n"
        f"3.时间周期分析：\n"
        f"1. 1小时周期(最近100根k线):\n平均价格:{timeframe_1h.get('avg_price')}USDT\n价格区间:{timeframe_1h.get('min_price')}-{timeframe_1h.get('max_price')}USDT\n价格变化:{timeframe_1h.get('price_change')}\n成交量趋势:{timeframe_1h.get('volume_trend')}\n"
        f"2.  4小时周期(最近100根K线):\n平均价格:{timeframe_4h.get('avg_price')}USDT\n价格区间:{timeframe_4h.get('min_price')}-{timeframe_4h.get('max_price')}USDT\n价格变化:{timeframe_4h.get('price_change')}\n成交量趋势:{timeframe_4h.get('volume_trend')}\n"
        f"3.  日线周期(最近30天)：\n平均价格:{timeframe_1d.get('avg_price')}USDT\n价格区间:{timeframe_1d.get('min_price')}-{timeframe_1d.get('max_price')}USDT\n价格变化:{timeframe_1d.get('price_change')}\n成交量趋势:{timeframe_1d.get('volume_trend')}\n"
        "请以json 格式返回结果，包含字段 trend, action, volume_percentage, support_level, resistance_level, risk_level, grid_strategy, trend_strategy, range_strategy, breakout_strategy, reversal_strategy, ma_strategy, bollinger_strategy, mean_reversion_strategy, analysis_summary。"
    )


class AIClient:
    def __init__(self) -> None:
        self.api_key = settings.OPENAI_API_KEY
        # 默认使用 DeepSeek 兼容接口；如需 OpenAI，请在 .env 设置 OPENAI_BASE_URL 和 OPENAI_MODEL
        self.base_url = settings.OPENAI_BASE_URL or "https://api.deepseek.com/v1"
        self.model = os.getenv("OPENAI_MODEL", "deepseek-chat")

    def analyze(self, prompt: str) -> Dict[str, Any]:
        # Use Chat Completions API
        url = f"{self.base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "你是资深的加密货币交易专家，输出严格为JSON。"},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
        }
        try:
            resp = requests.post(url, json=body, headers=headers, timeout=30)
            if resp.status_code == 401:
                return {
                    "trend": "sideways",
                    "action": "hold",
                    "volume_percentage": 0,
                    "support_level": 0,
                    "resistance_level": 0,
                    "risk_level": "medium",
                    "analysis_summary": "OpenAI 未授权或密钥无效，已降级为 hold。",
                }
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            try:
                import json

                return json.loads(content)
            except Exception:
                return {"raw": content}
        except Exception as e:
            return {
                "trend": "sideways",
                "action": "hold",
                "volume_percentage": 0,
                "support_level": 0,
                "resistance_level": 0,
                "risk_level": "medium",
                "analysis_summary": f"AI 调用失败：{e}",
            }


