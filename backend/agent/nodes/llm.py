import json
import re

from openai import OpenAI

from backend.config import load_settings

PRICE_KEYWORDS = (
    "涨价",
    "提价",
    "涨幅",
    "价格上涨",
    "报价上涨",
    "成本上涨",
    "供不应求",
    "供给紧张",
)

COMMODITY_HINTS = (
    "光纤",
    "光缆",
    "铜",
    "铝",
    "锂",
    "碳酸锂",
    "硅料",
    "玻璃",
    "水泥",
    "钢",
    "煤",
    "原油",
    "天然气",
    "纸浆",
    "PCB",
    "存储",
    "芯片",
    "面板",
    "黄金",
    "白银",
    "金银",
    "生猪",
    "猪肉",
    "大豆",
    "花生",
)

STOCK_FALLBACKS = {
    "光纤": [
        {"code": "601869", "name": "长飞光纤", "relevance": "high", "reason": "光纤光缆龙头，直接受益于产品价格上行"},
        {"code": "600487", "name": "亨通光电", "relevance": "high", "reason": "光通信线缆主要供应商"},
        {"code": "600522", "name": "中天科技", "relevance": "medium", "reason": "通信线缆与电力线缆业务相关"},
    ],
    "光缆": [
        {"code": "601869", "name": "长飞光纤", "relevance": "high", "reason": "光纤光缆龙头，直接受益于产品价格上行"},
        {"code": "600487", "name": "亨通光电", "relevance": "high", "reason": "光通信线缆主要供应商"},
    ],
    "碳酸锂": [
        {"code": "002466", "name": "天齐锂业", "relevance": "high", "reason": "锂资源和锂化工龙头"},
        {"code": "002460", "name": "赣锋锂业", "relevance": "high", "reason": "锂盐生产能力较强"},
    ],
    "铜": [
        {"code": "601899", "name": "紫金矿业", "relevance": "high", "reason": "铜矿资源储备丰富"},
        {"code": "000630", "name": "铜陵有色", "relevance": "medium", "reason": "铜冶炼和铜加工业务相关"},
    ],
    "铝": [
        {"code": "601600", "name": "中国铝业", "relevance": "high", "reason": "氧化铝和电解铝龙头"},
        {"code": "000807", "name": "云铝股份", "relevance": "medium", "reason": "电解铝产能相关"},
    ],
    "硅料": [
        {"code": "600438", "name": "通威股份", "relevance": "high", "reason": "多晶硅和光伏产业链龙头"},
        {"code": "688303", "name": "大全能源", "relevance": "high", "reason": "硅料生产商"},
    ],
    "黄金": [
        {"code": "600547", "name": "山东黄金", "relevance": "high", "reason": "黄金采选业务占比较高"},
        {"code": "600489", "name": "中金黄金", "relevance": "high", "reason": "黄金资源和冶炼业务相关"},
    ],
    "金银": [
        {"code": "600547", "name": "山东黄金", "relevance": "high", "reason": "黄金采选业务占比较高"},
        {"code": "000975", "name": "山金国际", "relevance": "medium", "reason": "贵金属资源业务相关"},
    ],
    "生猪": [
        {"code": "002714", "name": "牧原股份", "relevance": "high", "reason": "生猪养殖龙头，猪价上行改善盈利"},
        {"code": "000876", "name": "新希望", "relevance": "medium", "reason": "生猪养殖业务相关"},
    ],
    "大豆": [
        {"code": "000998", "name": "隆平高科", "relevance": "low", "reason": "种业业务与农产品景气度相关"},
        {"code": "600598", "name": "北大荒", "relevance": "medium", "reason": "农业种植资源相关"},
    ],
    "花生": [
        {"code": "000639", "name": "西王食品", "relevance": "low", "reason": "食用油产业链与油料价格相关"},
    ],
}


def _has_api_key() -> bool:
    return bool(load_settings().get("deepseek", {}).get("api_key"))


def _get_client() -> OpenAI:
    settings = load_settings()
    ds = settings["deepseek"]
    return OpenAI(api_key=ds["api_key"], base_url=ds["base_url"])


def _call_llm(system_prompt: str, user_prompt: str) -> str:
    settings = load_settings()
    ds = settings["deepseek"]
    client = _get_client()
    resp = client.chat.completions.create(
        model=ds["model"],
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    return resp.choices[0].message.content or "{}"


def _looks_like_price_news(news: dict) -> bool:
    text = f"{news.get('title', '')} {news.get('content', '')}"
    has_price_action = any(k in text for k in PRICE_KEYWORDS)
    has_price_context = any(k in text for k in ("价格", "报价", "成本", "期货", "现货", "商品", "原材料", "贵金属"))
    has_commodity = any(k in text for k in COMMODITY_HINTS)
    is_market_index = any(k in text for k in ("指数", "股指", "日经", "标普", "纳指")) and not has_price_context
    is_forecast = any(k in text for k in ("预测", "预期", "展望")) and not has_price_context
    return has_price_action and (has_price_context or has_commodity) and not is_market_index and not is_forecast


def _guess_commodity(news: dict) -> str:
    text = f"{news.get('title', '')} {news.get('content', '')}"
    for hint in COMMODITY_HINTS:
        if hint in text:
            return hint
    match = re.search(r"([\u4e00-\u9fa5A-Za-z0-9]+?)(?:价格|报价|产品)?(?:涨价|提价|上调|上涨)", text)
    return match.group(1)[-12:] if match else ""


def llm_filter_news(news_list: list[dict]) -> list[dict]:
    """Use DeepSeek to filter price increase news, with a local keyword fallback."""
    if not _has_api_key():
        return [news for news in news_list if _looks_like_price_news(news)]

    system = (
        "你是财经新闻分析师。判断新闻是否涉及商品、原材料、元器件等涨价。"
        "只关注涨价相关，忽略降价、持平和无关新闻。"
        '输出 JSON：{"results":[{"index":0,"is_price_increase":true,"confidence":0.9}]}'
    )
    filtered = []
    chunk_size = 20
    for i in range(0, len(news_list), chunk_size):
        chunk = news_list[i : i + chunk_size]
        user_msg = json.dumps(
            [{"index": j, "title": n["title"], "content": n.get("content", "")[:200]} for j, n in enumerate(chunk)],
            ensure_ascii=False,
        )
        try:
            result = json.loads(_call_llm(system, user_msg))
            for row in result.get("results", []):
                idx = row.get("index", 0)
                if row.get("is_price_increase") and row.get("confidence", 0) >= 0.6 and idx < len(chunk):
                    filtered.append(chunk[idx])
        except Exception as exc:
            print(f"[LLM Filter] chunk {i}: {exc}")
            filtered.extend(news for news in chunk if _looks_like_price_news(news))
    return filtered


def llm_extract_info(news_list: list[dict]) -> list[dict]:
    """Use DeepSeek to extract structured info, with a local fallback."""
    if not _has_api_key():
        results = []
        for news in news_list:
            commodity = _guess_commodity(news)
            results.append(
                {
                    **news,
                    "commodity": commodity,
                    "price_change": "涨价/价格上行",
                    "reason": "新闻提及价格上涨，具体原因需结合原文确认",
                    "affected_industry": "相关产业链",
                }
            )
        return results

    system = (
        "你是财经信息提取专家。从涨价新闻中提取关键结构化信息。"
        '输出 JSON：{"results":[{"commodity":"商品名称","price_change":"涨幅描述",'
        '"reason":"涨价原因","affected_industry":"影响行业"}]}'
    )
    results = []
    for news in news_list:
        user_msg = json.dumps({"title": news["title"], "content": news.get("content", "")[:500]}, ensure_ascii=False)
        try:
            extracted = json.loads(_call_llm(system, user_msg))
            rows = extracted.get("results", [])
            results.extend({**news, **row} for row in rows)
        except Exception as exc:
            print(f"[LLM Extract] error: {exc}")
            results.append({**news, "commodity": _guess_commodity(news)})
    return results


def llm_map_stocks(extracted_list: list[dict]) -> list[dict]:
    """Use DeepSeek to map commodities to related A-share stocks, with a local fallback."""
    if not _has_api_key():
        for item in extracted_list:
            commodity = item.get("commodity", "")
            item["related_stocks"] = STOCK_FALLBACKS.get(commodity, [])
        return extracted_list

    system = (
        "你是 A 股市场分析师。根据涨价商品推理相关 A 股上市公司标的，"
        "考虑直接生产商、上游供应商和下游受益方。"
        '输出 JSON：{"stocks":[{"code":"股票代码","name":"股票名称","relevance":"high/medium/low","reason":"关联原因"}]}'
    )
    for item in extracted_list:
        commodity = item.get("commodity", "")
        if not commodity:
            item["related_stocks"] = []
            continue
        user_msg = json.dumps(
            {"commodity": commodity, "price_change": item.get("price_change", ""), "reason": item.get("reason", "")},
            ensure_ascii=False,
        )
        try:
            result = json.loads(_call_llm(system, user_msg))
            item["related_stocks"] = result.get("stocks", [])
        except Exception as exc:
            print(f"[LLM MapStocks] error: {exc}")
            item["related_stocks"] = STOCK_FALLBACKS.get(commodity, [])
    return extracted_list
