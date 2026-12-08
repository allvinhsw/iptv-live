#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""电视 MCP 客户端：连电视的 AI 助手接口，探工具、调工具。
只依赖 Python 3.8+ 标准库，不需要 pip 装任何东西。

用法：
  python tv_mcp.py probe
  python tv_mcp.py call --tool 工具名 --args '{"key":"value"}'
  python tv_mcp.py raw --method 方法名 --params '{}'
默认地址 http://192.168.10.5:10591/mcp，令牌可用 --token 覆盖，也可写进同目录 tv.json：
  {"url": "http://192.168.10.5:10591/mcp", "token": "完整令牌"}
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "tv.json")


class Mcp:
    def __init__(self, url, token, timeout=30):
        self.url = url
        self.token = token
        self.timeout = timeout
        self.session = None
        self.id = 0

    def _post(self, payload):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self.url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json, text/event-stream")
        if self.token:
            req.add_header("Authorization", "Bearer " + self.token)
        if self.session:
            req.add_header("Mcp-Session-Id", self.session)
        try:
            resp = urllib.request.urlopen(req, timeout=self.timeout)
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:400]
            raise SystemExit("请求失败 HTTP %s: %s" % (e.code, msg))
        except urllib.error.URLError as e:
            raise SystemExit("连不上 %s：%s" % (self.url, e.reason))

        sid = resp.headers.get("Mcp-Session-Id")
        if sid:
            self.session = sid
        ctype = resp.headers.get("Content-Type", "")
        body = resp.read().decode("utf-8", "replace")
        if not body.strip():
            return None
        if "text/event-stream" in ctype:
            out = None
            for line in body.splitlines():
                if line.startswith("data:"):
                    txt = line[5:].strip()
                    if not txt:
                        continue
                    try:
                        obj = json.loads(txt)
                    except ValueError:
                        continue
                    if isinstance(obj, dict) and "result" in obj:
                        out = obj
                    elif isinstance(obj, dict) and "error" in obj:
                        out = obj
            return out
        try:
            return json.loads(body)
        except ValueError:
            print("返回不是 JSON：", body[:300])
            return None

    def rpc(self, method, params=None, notify=False):
        self.id += 1
        payload = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            payload["params"] = params
        if not notify:
            payload["id"] = self.id
        return self._post(payload)

    def init(self):
        res = self.rpc("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "tvcheck", "version": "1.0"},
        })
        self.rpc("notifications/initialized", {}, notify=True)
        return res

    def tools(self):
        res = self.rpc("tools/list", {})
        if not res or "result" not in res:
            raise SystemExit("拿不到工具列表：%s" % json.dumps(res, ensure_ascii=False)[:400])
        return res["result"].get("tools", [])


def load_cfg(argv):
    url, token = None, None
    if os.path.exists(CFG):
        try:
            with open(CFG, "r", encoding="utf-8") as f:
                c = json.load(f)
            url = c.get("url")
            token = c.get("token")
        except Exception:
            pass
    return url or "http://192.168.10.5:10591/mcp", token or ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["probe", "call", "raw"])
    ap.add_argument("--url")
    ap.add_argument("--token")
    ap.add_argument("--tool")
    ap.add_argument("--args", default="{}")
    ap.add_argument("--method")
    ap.add_argument("--params", default="{}")
    a = ap.parse_args()

    cfg_url, cfg_token = load_cfg(sys.argv)
    url = a.url or cfg_url
    token = a.token or cfg_token
    if not token:
        print("缺少令牌：用 --token 传入，或写进同目录 tv.json 的 token 字段")
        sys.exit(1)

    c = Mcp(url, token)
    info = c.init()
    if info and "result" in info:
        srv = info["result"].get("serverInfo", {})
        print("已连接：%s %s" % (srv.get("name", "?"), srv.get("version", "")))
    else:
        print("已连接（无 serverInfo）")

    if a.cmd == "probe":
        tools = c.tools()
        path = os.path.join(HERE, "mcp_tools.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(tools, f, ensure_ascii=False, indent=2)
        print("\n共 %d 个工具：" % len(tools))
        for t in tools:
            print(" - %s ： %s" % (t.get("name"), (t.get("description") or "").split("\n")[0][:60]))
        print("\n完整定义已存到 %s（把这个文件发给助手）" % path)
        return

    if a.cmd == "call":
        if not a.tool:
            raise SystemExit("缺 --tool")
        args = json.loads(a.args)
        res = c.rpc("tools/call", {"name": a.tool, "arguments": args})
        print(json.dumps(res, ensure_ascii=False, indent=2)[:2000])
        return

    if a.cmd == "raw":
        if not a.method:
            raise SystemExit("缺 --method")
        res = c.rpc(a.method, json.loads(a.params))
        print(json.dumps(res, ensure_ascii=False, indent=2)[:2000])
        return


if __name__ == "__main__":
    main()
