import os
import json
from playwright.sync_api import sync_playwright
URL="https://script.google.com/macros/s/AKfake/exec"
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def mk():
        c=b.new_context(viewport={"width":420,"height":900});pg=c.new_page();pg.on("pageerror",lambda e:errs.append(str(e)));log=[]
        def h(r):
            log.append(json.loads(r.request.post_data));r.fulfill(status=200,content_type="application/json",headers={"access-control-allow-origin":"*"},body=json.dumps({"ok":True}))
        c.route("https://script.google.com/**",h);return pg,log
    pg,log=mk();pg.goto("http://localhost:8765/index.html");pg.evaluate("goTab('ajustes')");pg.fill("#gsurl",URL);pg.click("#gson");pg.wait_for_timeout(500)
    tok=pg.evaluate("GS.token")
    pg.context.grant_permissions(["clipboard-read","clipboard-write"]);pg.click("#gslink");pg.wait_for_timeout(300)
    link=pg.evaluate("navigator.clipboard.readText()");print("link:",link[:90])
    pg2,log2=mk();pg2.goto(link);pg2.wait_for_timeout(800)
    print("A) via link -> url ok:",pg2.evaluate("GS.url")==URL,"token igual:",pg2.evaluate("GS.token")==tok,"on:",pg2.evaluate("GS.on"),"URL limpa:",pg2.url)
    pg3,log3=mk();pg3.goto("http://localhost:8765/index.html");pg3.evaluate("goTab('ajustes')");pg3.fill("#gsurl",link);pg3.click("#gson");pg3.wait_for_timeout(500)
    print("B) colando link -> url ok:",pg3.evaluate("GS.url")==URL,"token igual:",pg3.evaluate("GS.token")==tok,"status:",pg3.inner_text("#gsst"))
    print(errs);b.close()
