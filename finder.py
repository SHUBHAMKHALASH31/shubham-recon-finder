#!/usr/bin/env python3
"""
Shubham Recon Finder
Enter a website link -> find IP, server info and hidden pages.
Use only on your own website or a test website with permission.
"""
import socket, ssl, sys, hashlib, random, string, concurrent.futures, urllib.request, urllib.error
from urllib.parse import urlparse

GREEN="\033[92m"; RED="\033[91m"; YELLOW="\033[93m"; CYAN="\033[96m"; BOLD="\033[1m"; END="\033[0m"

PATHS=["admin","login","admin/login","dashboard","wp-admin","wp-login.php","backup","backup.zip",
"config","config.php",".env","robots.txt","sitemap.xml","api","api/docs","uploads","images",
"css","js","assets","private","secret","test","dev","old","new","panel","cpanel","phpmyadmin",
"database","db","sql",".git",".git/config","server-status","info.php","phpinfo.php","readme",
"license","install","setup","register","signup","forgot-password","profile","account","settings",
"admin.php","administrator","manager","control","portal","secure","auth","user","users","data",
"files","download","downloads","media","static","tmp","temp","log","logs","error","debug"]

def banner():
    print(f"""{CYAN}{BOLD}
  ____  _           _     _                     ____
 / ___|| |__  _   _| |__ | |__   __ _ _ __ ___ |  _ \\ ___  ___ ___  _ __
 \\___ \\| '_ \\| | | | '_ \\| '_ \\ / _` | '_ ` _ \\| |_) / _ \\/ __/ _ \\| '_ \\
  ___) | | | | |_| | |_) | | | | (_| | | | | | |  _ <  __/ (_| (_) | | | |
 |____/|_| |_|\\__,_|_.__/|_| |_|\\__,_|_| |_| |_|_| \\_\\___|\\___\\___/|_| |_|
        Shubham Recon Finder - IP + Server + Hidden Pages{END}
""")

def get_ip(host):
    try:
        infos=socket.getaddrinfo(host,None)
        ips=sorted({i[4][0] for i in infos})
        return ips
    except Exception as e:
        return []

def fetch(url,timeout=5):
    req=urllib.request.Request(url,headers={"User-Agent":"ShubhamReconFinder/1.0"},method="GET")
    try:
        with urllib.request.urlopen(req,timeout=timeout) as r:
            body=r.read(200000)
            return r.status, dict(r.headers), body
    except urllib.error.HTTPError as e:
        try: body=e.read(200000)
        except Exception: body=b""
        return e.code, dict(e.headers or {}), body
    except Exception:
        return None, {}, b""

def fingerprint(status,body):
    return (status,len(body),hashlib.md5(body).hexdigest())

def check_path(base,path,baseline):
    url=base.rstrip("/")+"/"+path
    status,_,body=fetch(url,timeout=4)
    if not status or status not in (200,301,302,401,403):
        return None
    # Remove false results: same reply as a page that does not exist = page is not real
    if fingerprint(status,body)==baseline:
        return None
    if baseline[0]==200 and status==200 and abs(len(body)-baseline[1])<200:
        return None
    return path,status

def main():
    banner()
    link=input(f"{YELLOW}Enter website link (like https://example.com): {END}").strip()
    if not link:
        print(f"{RED}Link is empty.{END}"); return
    if not link.startswith(("http://","https://")):
        link="https://"+link
    parsed=urlparse(link)
    host=parsed.hostname
    if not host:
        print(f"{RED}Link is not correct.{END}"); return
    base=f"{parsed.scheme}://{parsed.netloc}"

    print(f"\n{BOLD}[1] Website Information{END}")
    print(f"  Link   : {base}")
    print(f"  Domain : {host}")
    ips=get_ip(host)
    if ips:
        for ip in ips:
            print(f"  {GREEN}IP     : {ip}{END}")
    else:
        print(f"  {RED}IP not found{END}")

    status,headers,_=fetch(base)
    print(f"  Status : {status if status else 'no reply'}")
    for key in ("Server","X-Powered-By","Content-Type"):
        if key in headers:
            print(f"  {key}: {headers[key]}")
    print(f"  HTTPS  : {'Yes, safe' if parsed.scheme=='https' else 'No, risky'}")

    print(f"\n{BOLD}[2] Searching hidden pages ({len(PATHS)} pages, fast check together)...{END}")
    fake="".join(random.choices(string.ascii_lowercase,k=18))+"-not-exist"
    bstatus,_,bbody=fetch(base.rstrip("/")+"/"+fake,timeout=5)
    baseline=fingerprint(bstatus,bbody)
    found=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=30) as ex:
        for result in ex.map(lambda p: check_path(base,p,baseline), PATHS):
            if result:
                path,code=result
                found.append(result)
                color=GREEN if code==200 else YELLOW
                print(f"  {color}[{code}] /{path}{END}")
    print(f"\n{BOLD}Result: {len(found)} pages found{END}")
    if found:
        print(f"{YELLOW}Note: close or protect these pages. Hackers use these doors to enter.{END}")
    else:
        print(f"{GREEN}No hidden page found. Website looks safe.{END}")

if __name__=="__main__":
    main()
