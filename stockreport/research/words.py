"""The report's words (docs/PLAN.md, "The words"; AGENTS.md rule 2). Four DeepSeek calls: (1) business, industry, moat
and management, (2) the bull case and (3) the bear case, written separately from the same facts and in parallel, so
the report isn't one-sided; then (4) the investment points, risks, outlook, catalysts, what would change our view and
what at the company speaks for and against the brokers' target, given code's rating, target and the steps between the
two (prompts.py).

Every item cites its numbered source lines; a figure is a fact-sheet key ({rev_cagr_5y}) that code fills in, and an
item that breaks a rule is dropped (proofread.py). Its words can't move a number or the rating, so text injected into
a filing or headline can't change a result."""

import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from dotenv import dotenv_values

import httpx

from stockreport.config import CONFIG, ROOT
from stockreport.research import compare, pct, prompts, proofread

log = logging.getLogger(__name__)
CFG = CONFIG["research_words"]
def ask_checked(client, task: str, material: str, k: dict, lines: list[dict], years: set, dropped: list, said: list[str] = ()) -> dict:
    """One call, checked; the items code drops go back once with their reasons, and the rewrites are checked again."""
    first, out = [], None
    asked = material + "\n\n" + task  # the material first: DeepSeek charges a repeated beginning a fraction of the price
    out = proofread.verify(client.ask(prompts.SHARED, asked), k, lines, years, first, said)
    if not first:
        return out
    items = "\n".join(f"- {d['field']}：{d['text']}（原因：{d['why']}）" for d in first)
    again = proofread.verify(client.ask(prompts.SHARED, asked + "\n\n" + prompts.REPAIR.format(items=items)), k, lines, years, dropped, said)
    for field in {d["field"] for d in first}:
        got, have = again.get(field), out.get(field)
        if isinstance(have, list) and isinstance(got, list):  # up to the count asked for, no repeated title or text
            kept = list(have)
            for x in got:  # a rewrite that repeats a kept item is dropped too (NVIDIA gave one risk twice after it)
                if any(proofread.repeats(field, x, h) for h in kept):
                    dropped.append({"field": field, "why": "repeats an earlier item", "text": x["raw"], "item": x})
                else:
                    kept.append(x)
            out[field] = kept[:3 if field in ("points", "risks", "bull", "bear", "moat", "catalysts") else 4]
        elif have is None and isinstance(got, dict):
            out[field] = got
        if out.get(field) == []:  # a line said before is better than an empty part (长鑫科技's outlook)
            out[field] = [d["item"] for d in first + dropped if d["field"] == field and d.get("item")][:1]
    return out


class Client:
    """DeepSeek's chat API with the usage of every call counted (tokens, seconds)."""

    def __init__(self, model: str, cfg: dict = CFG):
        key = dotenv_values(ROOT / ".env").get("DEEPSEEK_API_KEY")
        if not key:
            raise RuntimeError("DEEPSEEK_API_KEY is missing from .env")
        self.model, self.cfg, self.calls = model, cfg, []
        self.http = httpx.Client(base_url=CONFIG["notes"]["base_url"], timeout=cfg["timeout"],
                                 headers={"Authorization": f"Bearer {key}"})

    def ask(self, system: str, user: str) -> dict:
        err = None
        for wait in (0, 2, 6):  # a dropped connection cost 腾讯's report all its words (2026-12-27)
            time.sleep(wait)
            started = time.monotonic()
            try:
                resp = self.http.post("/chat/completions", json={
                    "model": self.model, "temperature": self.cfg["temperature"], "thinking": {"type": "disabled"},
                    "response_format": {"type": "json_object"}, "max_tokens": self.cfg["max_tokens"],
                    "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
                resp.raise_for_status()
                body = resp.json()
                u = body.get("usage") or {}
                self.calls.append({"seconds": time.monotonic() - started, "hit": u.get("prompt_cache_hit_tokens", 0),
                                   "miss": u.get("prompt_cache_miss_tokens", u.get("prompt_tokens", 0)),
                                   "out": u.get("completion_tokens", 0)})
                text = body["choices"][0]["message"]["content"].strip().removeprefix("```json").removesuffix("```")
                if isinstance(answer := json.loads(text), dict):
                    return answer
                err = ValueError("not a JSON object")
            except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as e:
                err = e
        raise RuntimeError(f"DeepSeek failed: {type(err).__name__}: {err}")

    def cost(self) -> dict:
        """Tokens and the cost in USD at the peak price (off-peak is half)."""
        p = CFG["prices"][self.model]
        hit, miss, out = (sum(c[x] for c in self.calls) for x in ("hit", "miss", "out"))
        return {"model": self.model, "calls": len(self.calls), "input_tokens": hit + miss, "output_tokens": out,
                "usd": (hit * p[0] + miss * p[1] + out * p[2]) / 1e6, "seconds": [round(c["seconds"], 1) for c in self.calls]}


def write(f: dict, v: dict, lines: list[dict], model: str | None = None) -> dict:
    """The four calls, checked: {business, industry, moat, management, model, bull, bear, points, risks,
    outlook, catalysts, change_view, brokers, moves, dropped, usage}; status 'unavailable' when
    DeepSeek can't be reached (the report then goes out with its numbers and these sections marked 暂不可用)."""
    k = prompts.keys(f, v)
    moves = {f"move{i}": ("近 90 天的异动", f"{m['date']} {'单日' if m['days'] == 1 else '前 ' + str(m['days']) + ' 个交易日累计'} {pct(m['move'], True)}（大盘 {pct(m['index'], True)}）")
             for i, m in enumerate(f["price"].get("moves_90d") or [], 1)}
    k |= moves
    years = proofread.material_dates(lines, k)
    material = f"事实表：\n{prompts.fact_block(k)}\n\n来源：\n{prompts.numbered(lines) or '（无）'}"
    street = compare.street(v) or {}
    steps = "；".join(f"{name}（{said}）：{'拉高' if amount > 0 else '拉低'}本报告目标价" for name, said, amount in street.get("rows") or [])
    apart = f"分歧显著，需要解释。本报告目标价比券商的{{ours_vs_street}}，而该市场的券商目标价普遍比现价高{{street_usual}}。差异分三步：{steps}。主要的一步是{street['main']}" if street.get("main") else "没有需要解释的分歧"
    dropped, out = [], {"status": "done"}
    try:
        client = Client(model or CFG["model"])
        with ThreadPoolExecutor(3) as pool:
            for got in pool.map(lambda task: ask_checked(client, task, material, k, lines, years, dropped), (prompts.BUSINESS, prompts.BULL, prompts.BEAR)):
                out |= got
        done = lambda field: "\n".join(f"- {x['raw']}" for x in out.get(field) or []) or "（无）"
        context = (f"已核对的业务：\n{done('business')}\n{done('industry')}\n{done('moat')}\n多头：\n{done('bull')}\n空头：\n{done('bear')}\n\n"
                   f"和券商平均目标价的差距：{apart}\n\n近 90 天异动：{'、'.join(f'{{{x}}}' for x in moves) or '无'}\n\n报告日期：{v['built'][:10]}")
        out |= ask_checked(client, prompts.THESIS + "\n\n" + context, material, k, lines, years, dropped,
                           [x["raw"] for field in ("business", "industry", "moat", "management", "bull", "bear") for x in out.get(field) or []])
        out["usage"] = client.cost()
    except Exception as e:
        log.warning("%s words: %s", f["code"], e)
        out = {"status": "unavailable", "error": str(e)}
    out["dropped"] = dropped
    if dropped:
        log.info("%s words: %d items dropped after the repair round: %s", f["code"], len(dropped),
                 "; ".join(f"{d['field']}: {d['why']}" for d in dropped))
    return out
