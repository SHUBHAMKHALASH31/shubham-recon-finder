#!/usr/bin/env python3
"""
Shubham Recon Finder
Enter a website link -> find IP, server info and hidden pages.
Use only on your own website or a test website with permission.
"""
import socket, ssl, sys, os, json, datetime, hashlib, random, string, concurrent.futures, urllib.request, urllib.error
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

PORTS={21:"FTP",22:"SSH",23:"Telnet",25:"SMTP",53:"DNS",80:"HTTP",110:"POP3",143:"IMAP",
443:"HTTPS",445:"SMB",993:"IMAPS",995:"POP3S",3306:"MySQL",3389:"RDP",5432:"PostgreSQL",
5900:"VNC",6379:"Redis",8080:"HTTP-Alt",8443:"HTTPS-Alt",27017:"MongoDB"}

def ip_info(ip):
    try:
        req=urllib.request.Request(f"http://ip-api.com/json/{ip}",headers={"User-Agent":"ShubhamReconFinder/1.0"})
        with urllib.request.urlopen(req,timeout=5) as r:
            return json.loads(r.read().decode())
    except Exception:
        return {}

def check_port(ip,port):
    try:
        with socket.create_connection((ip,port),timeout=1.5):
            return port
    except Exception:
        return None

REPORT=[]
_orig_print=print
def print(*a,**k):
    _orig_print(*a,**k)
    REPORT.append(' '.join(str(x) for x in a))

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

    ipv4=[ip for ip in ips if ":" not in ip]
    if ipv4:
        info=ip_info(ipv4[0])
        if info.get("status")=="success":
            print(f"\n{BOLD}[2] Server Location{END}")
            print(f"  Country : {info.get('country','')}")
            print(f"  City    : {info.get('city','')}, {info.get('regionName','')}")
            print(f"  Company : {info.get('org') or info.get('isp','')}")
            print(f"  ISP     : {info.get('isp','')}")
        print(f"\n{BOLD}[3] Open Ports check...{END}")
        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
            open_ports=[r for r in ex.map(lambda port: check_port(ipv4[0],port), PORTS) if r]
        if open_ports:
            for port in sorted(open_ports):
                print(f"  {GREEN}[OPEN] {port} - {PORTS[port]}{END}")
        else:
            print(f"  {YELLOW}No open port found{END}")

    # Technology check
    tech=[]
    server=headers.get("Server","")
    powered=headers.get("X-Powered-By","")
    if server: tech.append(server)
    if powered: tech.append(powered)
    cookies=headers.get("Set-Cookie","")
    if "wordpress" in cookies.lower() or "wp-" in cookies.lower(): tech.append("WordPress")
    if "PHPSESSID" in cookies: tech.append("PHP")
    if "laravel" in cookies.lower(): tech.append("Laravel")
    print(f"\n{BOLD}[4] Technology{END}")
    print(f"  {' | '.join(tech) if tech else 'Not found'}")

    # SSL check
    print(f"\n{BOLD}[5] SSL Certificate{END}")
    ssl_ok=False
    if parsed.scheme=="https":
        try:
            ctx=ssl.create_default_context()
            with socket.create_connection((host,443),timeout=5) as sock:
                with ctx.wrap_socket(sock,server_hostname=host) as ss:
                    cert=ss.getpeercert()
            end=datetime.datetime.strptime(cert["notAfter"],"%b %d %H:%M:%S %Y %Z")
            days=(end-datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)).days
            issuer=dict(x[0] for x in cert.get("issuer",[])).get("organizationName","")
            print(f"  Issuer : {issuer}")
            print(f"  Expires: {end.date()} ({days} days left)")
            ssl_ok=days>0
        except Exception as e:
            print(f"  {RED}SSL problem: {e}{END}")
    else:
        print(f"  {RED}No HTTPS. No SSL certificate.{END}")

    # Security score
    score=0; reasons=[]
    if parsed.scheme=="https": score+=25; reasons.append("HTTPS on +25")
    if ssl_ok: score+=25; reasons.append("SSL valid +25")
    if "Strict-Transport-Security" in headers: score+=15; reasons.append("HSTS +15")
    if "X-Frame-Options" in headers or "Content-Security-Policy" in headers: score+=15; reasons.append("Clickjack protection +15")
    if "X-Content-Type-Options" in headers: score+=10; reasons.append("Content-Type protection +10")
    if not powered: score+=10; reasons.append("Technology hidden +10")
    color=GREEN if score>=70 else (YELLOW if score>=40 else RED)
    print(f"\n{BOLD}[6] Security Score{END}")
    print(f"  {color}{score}/100{END}  ({', '.join(reasons) if reasons else 'no protection found'})")

    print(f"\n{BOLD}[7] Searching hidden pages ({len(PATHS)} pages, fast check together)...{END}")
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
    # Menu
    while True:
        _orig_print(f"\n{BOLD}What do you want to do?{END}")
        _orig_print("  1. Save this report")
        _orig_print("  2. Research another website")
        _orig_print("  3. Quit")
        choice=input("Enter your choice (1/2/3): ").strip()
        if choice=="1":
            try:
                import re
                clean=[re.sub(r"\033\[[0-9;]*m","",line) for line in REPORT]
                now=datetime.datetime.now()
                folder=os.path.join("all-reports",now.strftime("%Y-%m-%d"))
                os.makedirs(folder,exist_ok=True)
                fname=os.path.join(folder,f"{now.strftime('%H-%M-%S')}-report-{host}.txt")
                with open(fname,"w") as f:
                    f.write("\n".join(clean))
                _orig_print(f"{GREEN}Report saved: {fname}{END}")
            except Exception as e:
                _orig_print(f"{RED}Report not saved: {e}{END}")
        elif choice=="2":
            REPORT.clear()
            main()
            return
        elif choice=="3":
            _orig_print("Goodbye!")
            return
        else:
            _orig_print(f"{YELLOW}Please enter 1, 2 or 3.{END}")

if __name__=="__main__":
    main()
