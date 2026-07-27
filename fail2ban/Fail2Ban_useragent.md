Fail2Ban **does not natively support filtering by User-Agent** in its default configuration — because it typically works by analyzing log files (like `/var/log/auth.log`, `/var/log/nginx/access.log`, etc.) and matching patterns with regular expressions. Most login failure logs (like from SSH or FTP) **don't include User-Agent**.

However, for services like **web servers (Apache, Nginx)** where the User-Agent is logged (in access/error logs), **you *can* write custom Fail2Ban filters** that look for specific User-Agent strings in requests.

---

### ✅ How to Ban by User-Agent in Fail2Ban (Example with Nginx)

Assuming Nginx logs User-Agent in your access log:

#### 1. **Create a Custom Filter**
In `/etc/fail2ban/filter.d/baduseragent.conf`:

```ini
[Definition]
failregex = <HOST> -.*"(GET|POST).*HTTP.*" "[Uu]ser-[Aa]gent: .*BadBotUserAgent.*"
ignoreregex =
```

> Adjust `BadBotUserAgent` to the User-Agent substring you want to block. You may need to tweak the regex depending on your log format.

#### 2. **Create a Custom Jail**
In `/etc/fail2ban/jail.d/baduseragent.local`:

```ini
[baduseragent]
enabled = true
filter = baduseragent
action = iptables[name=BadUserAgent, port=http, protocol=tcp]
logpath = /var/log/nginx/access.log
maxretry = 1
findtime = 3600
bantime = 86400
```

---

### 🔎 Notes

- **Check your log format**: Make sure User-Agent is present. Nginx default log format includes it if you're using the `combined` log format.
- **Test your regex**: Use `fail2ban-regex` to test it:
  ```bash
  fail2ban-regex /var/log/nginx/access.log /etc/fail2ban/filter.d/baduseragent.conf
  ```
- **Fail2Ban version**: Custom filters like this work in Fail2Ban ≥ 0.8.4.

---
==========================

example filters



Here’s a **Fail2Ban filter** you can use to match the malicious traffic from your log, particularly the ones using the suspicious User-Agent `"Custom-AsyncHttpClient"`.

This filter is designed for use with Apache access logs and matches both the URI patterns (such as attempts to reach `eval-stdin.php`, ThinkPHP exploit paths, etc.) **and** the **User-Agent**.

---

### 🔧 Create the filter

Save this as:  
`/etc/fail2ban/filter.d/apache-phpunit-ua.conf`

```ini
[Definition]
failregex = ^<HOST> - - \[.*?\] "GET .*?/vendor/phpunit/phpunit/src/Util/PHP/eval-stdin\.php HTTP/.*?" (404|302) \d+ "-" "Custom-AsyncHttpClient"$
            ^<HOST> - - \[.*?\] "GET /index\.php\?s=/index/\\x5Cthink\\x5Capp/invokefunction.*? HTTP/.*?" \d+ \d+ "-" "Custom-AsyncHttpClient"$
            ^<HOST> - - \[.*?\] "GET /public/index\.php\?s=/index/\\x5Cthink\\x5Capp/invokefunction.*? HTTP/.*?" \d+ \d+ "-" "Custom-AsyncHttpClient"$
            ^<HOST> - - \[.*?\] "GET /index\.php\?lang=.*?pearcmd.*? HTTP/.*?" \d+ \d+ "-" "Custom-AsyncHttpClient"$
            ^<HOST> - - \[.*?\] "GET /containers/json HTTP/.*?" \d+ \d+ "-" "Custom-AsyncHttpClient"$
```

You can add more lines or generalize patterns further as needed.

---

### 🧩 Jail configuration

Then, configure the jail in your `/etc/fail2ban/jail.local` or `/etc/fail2ban/jail.d/custom.conf`:

```ini
[apache-phpunit-ua]
enabled = true
port    = http,https
filter  = apache-phpunit-ua
logpath = /var/log/apache2/access.log
maxretry = 1
bantime = 86400
findtime = 3600
```

---

### ✅ Test your filter

You can test if your filter works correctly with:

```bash
fail2ban-regex /var/log/apache2/access.log /etc/fail2ban/filter.d/apache-phpunit-ua.conf
```

---

Would you like to include other UAs or other known malicious signatures (like `.env`, `.git`, etc.) into this same filter? Or keep them separate for clarity and response flexibility?


================================

It looks like you're seeing a bunch of suspicious access attempts and probes in your server logs (e.g., for `.env`, `.git/config`, malformed requests, etc.). These are classic signs of bots scanning for vulnerabilities.

### To protect your server, setting up **Fail2Ban** is a great move.

Here’s a quick guide to get **Fail2Ban** running and blocking bad actors like the IPs you've posted:

---

## ✅ 1. **Install Fail2Ban**
If it's not installed yet:

```bash
sudo apt update
sudo apt install fail2ban
```

---

## ✅ 2. **Basic Setup**

Create a local config file so updates don’t overwrite your changes:

```bash
sudo cp /etc/fail2ban/jail.conf /etc/fail2ban/jail.local
```

---

## ✅ 3. **Protect NGINX/Apache**

### For **NGINX**, edit `/etc/fail2ban/jail.local` and add:

```ini
[nginx-http-auth]
enabled = true
filter = nginx-http-auth
port = http,https
logpath = /var/log/nginx/error.log
maxretry = 3

[nginx-badbots]
enabled  = true
filter   = nginx-badbots
port     = http,https
logpath  = /var/log/nginx/access.log
maxretry = 1

[nginx-botsearch]
enabled  = true
filter   = nginx-botsearch
port     = http,https
logpath  = /var/log/nginx/access.log
maxretry = 2
```

You can also create a custom filter to block `.env` or `.git/config` attempts.

---

## ✅ 4. **Custom Filter for Probes**

Make a filter to catch `.env`, `.git/config`, and similar probes:

```bash
sudo nano /etc/fail2ban/filter.d/nginx-probing.conf
```

Paste:

```ini
[Definition]
failregex = <HOST> -.*"(GET|POST).*\.env.*HTTP.*"
            <HOST> -.*"(GET|POST).*/\.git/config.*HTTP.*"
ignoreregex =
```

Now add it to your jail config:

```ini
[nginx-probing]
enabled  = true
filter   = nginx-probing
action   = iptables[name=HTTP, port=http, protocol=tcp]
logpath  = /var/log/nginx/access.log
maxretry = 1
findtime = 600
bantime  = 86400
```

---

## ✅ 5. **Restart Fail2Ban**

```bash
sudo systemctl restart fail2ban
sudo systemctl enable fail2ban
```

---

## ✅ 6. **Check Fail2Ban Status**

```bash
sudo fail2ban-client status
sudo fail2ban-client status nginx-probing
```

---

Would you like me to generate the full filter and jail config files for your specific log style (as you pasted), or help automate adding IPs to `iptables` or a blocklist too?


