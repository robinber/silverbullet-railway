#!/usr/bin/env python3
"""Exercise an installed server. Credentials stay in memory; test grants are revoked."""
import argparse
import base64
import getpass
import hashlib
import html.parser
import http.cookiejar
import json
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Inputs(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "input" and a.get("type") == "hidden" and a.get("name"):
            self.fields.append((a["name"], a.get("value", "")))


class Client:
    def __init__(self, base):
        self.base = base.rstrip("/")
        self.jar = http.cookiejar.CookieJar()
        self.http = urllib.request.build_opener(
            NoRedirect(), urllib.request.HTTPCookieProcessor(self.jar)
        )

    def request(self, path, method="GET", data=None, form=None, headers=None):
        h = {"Origin": self.base, "X-Sync-Mode": "true"}
        h.update(headers or {})
        body = None
        if data is not None:
            h["Content-Type"] = "application/json"
            body = json.dumps(data).encode()
        if form is not None:
            h["Content-Type"] = "application/x-www-form-urlencoded"
            body = urllib.parse.urlencode(form).encode()
        req = urllib.request.Request(self.base + path, data=body, method=method, headers=h)
        try:
            response = self.http.open(req, timeout=30)
        except urllib.error.HTTPError as e:
            response = e
        with response:
            raw = response.read().decode()
            try:
                result = json.loads(raw)
            except ValueError:
                result = raw
            return response.status, response.headers, result

    def json(self, path, method="GET", **kw):
        status, _, result = self.request(path, method, **kw)
        if status not in (200, 201):
            raise RuntimeError(f"{method} {path.split('?')[0]} returned HTTP {status}")
        return result

    def login(self, username, password):
        result = self.json("/.dashboard/api/login", "POST", data={
            "username": username, "password": password, "sharedComputer": True
        })
        assert result.get("status") == "ok", "Login failed"

    def connect(self, label):
        metadata = self.json("/.well-known/oauth-authorization-server")
        resource = self.json("/.well-known/oauth-protected-resource/.mcp")["resource"]
        redirect = "http://127.0.0.1:48579/callback"
        registration = self.json("/.auth/register", "POST", data={
            "client_name": label, "redirect_uris": [redirect],
            "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"], "token_endpoint_auth_method": "none"
        })
        verifier = secrets.token_urlsafe(48)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
        state = secrets.token_urlsafe(24)
        params = {"response_type": "code", "client_id": registration["client_id"],
                  "redirect_uri": redirect, "code_challenge": challenge,
                  "code_challenge_method": "S256", "resource": resource,
                  "scope": metadata["scopes_supported"][0], "state": state}
        status, _, page = self.request("/.auth/mcp/authorize?" + urllib.parse.urlencode(params))
        assert status == 200, "OAuth consent page unavailable"
        parser = Inputs()
        parser.feed(page)
        assert any(k == "csrf_token" for k, _ in parser.fields), "Missing consent CSRF token"
        fields = parser.fields + [("decision", "approve"), ("space", "notes")]
        status, headers, _ = self.request("/.auth/mcp/authorize", "POST", form=fields)
        assert status == 302, "OAuth consent failed"
        query = urllib.parse.parse_qs(urllib.parse.urlparse(headers["Location"]).query)
        assert query.get("state") == [state] and "code" in query, "OAuth callback failed"
        return self.json("/.auth/mcp/token", "POST", form={
            "grant_type": "authorization_code", "code": query["code"][0],
            "code_verifier": verifier, "redirect_uri": redirect,
            "client_id": registration["client_id"], "resource": resource
        })

    def rpc(self, token, method, params=None):
        result = self.json("/.mcp", "POST", headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": "2025-11-25"
        }, data={"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}})
        assert "error" not in result, "MCP protocol error"
        return result["result"]


def run(base, username, password):
    c = Client(base)
    version = c.json("/.instance")["version"]
    assert version.startswith("3.0.1"), "Unexpected SilverBullet version"
    assert c.request("/.fs/Accueil.md")[0] == 401, "Anonymous note access must be refused"
    assert c.request("/.mcp", "POST", data={})[0] == 401, "Anonymous MCP must be refused"
    c.login(username, password)
    grants = []
    page = "Tests/Smoke-" + secrets.token_hex(8)
    created = False
    try:
        for label in ["deployment-smoke-a", "deployment-smoke-b"]:
            grant = c.connect(label)
            grants.append(grant)
            init = c.rpc(grant["access_token"], "initialize", {
                "protocolVersion": "2025-11-25", "capabilities": {},
                "clientInfo": {"name": label, "version": "1.0"}
            })
            assert init["serverInfo"]["version"].startswith("3.0.1")
        a, b = [g["access_token"] for g in grants]
        names = {t["name"] for t in c.rpc(a, "tools/list")["tools"]}
        assert {"help", "search", "read", "write", "edit"} <= names

        def call(token, name, arguments):
            return c.rpc(token, "tools/call", {"name": name, "arguments": arguments})

        marker = "verification" + secrets.token_hex(8)
        body = "# MCP smoke test\n\n" + marker + "\n"
        args = {"space": "notes", "page": page}
        result = call(a, "write", {**args, "content": body})
        assert not result.get("isError"), "MCP creation failed"
        created = True
        result = call(b, "read", args)
        assert not result.get("isError") and marker in json.dumps(result), "Cross-client read failed"
        revision = result["structuredContent"]["revision"]
        result = call(b, "search", {"space": "notes", "text": marker})
        assert not result.get("isError") and page in json.dumps(result), "Search after write failed"
        result = call(b, "edit", {**args, "ifRevision": revision,
            "edits": [{"oldText": marker, "newText": marker + " updated"}]})
        assert not result.get("isError"), "MCP edit failed"
        result = call(a, "write", {**args, "ifRevision": revision, "content": body})
        assert result.get("isError"), "Stale write should be rejected"
        assert "updated" in json.dumps(call(a, "read", args))
        status, _, result = c.request("/.shell", "POST", data={"cmd": "true"})
        assert status == 405 and result.get("stderr") == "Shell commands are disabled", "Shell must stay disabled"
        assert c.request("/.fs/Accueil.md")[0] == 200
        return {"version": version, "anonymous_access": "denied", "oauth_clients": 2,
                "mcp": ["initialize", "tools/list", "write", "read", "search", "edit"],
                "stale_write": "rejected", "shell": "disabled"}
    finally:
        if created:
            status, _, _ = c.request("/.fs/" + urllib.parse.quote(page, safe="/") + ".md", "DELETE")
            if status not in (200, 204):
                raise RuntimeError("Test note cleanup failed")
        for grant in grants:
            c.json("/.auth/revoke", "POST", form={"token": grant["refresh_token"]})
            assert c.request("/.mcp", "POST", data={}, headers={
                "Authorization": "Bearer " + grant["access_token"]})[0] == 401
        c.request("/.dashboard/api/logout")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--username", default="robin")
    args = parser.parse_args()
    password = os.environ.get("SB_ADMIN_PASSWORD") or getpass.getpass("Password: ")
    print(json.dumps(run(args.url, args.username, password), indent=2))
