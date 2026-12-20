<img src="assets/icon.svg" width="64" height="64" alt="">

# 5 Free Cloudflare WAF Rules

Five custom WAF rules that fit Cloudflare's free plan. They stop the scanners and bots that probe every site on the internet for `.env` files, WordPress logins, admin panels and injection bugs, and they leave Google, Bing and the AI crawlers on Cloudflare's verified bot list alone.

Copy them into the dashboard in a few minutes. No regex, no paid features.

| # | Rule | Action | What it stops |
|---|------|--------|---------------|
| 1 | [Block secret and backup files](rules/1-block-secret-and-backup-files.txt) | Block | `.env`, `.git`, config files, backups, keys, PHP and server scripts |
| 2 | [Block CMS and admin-panel probes](rules/2-block-cms-and-admin-probes.txt) | Block | WordPress, phpMyAdmin, PHPUnit, Spring actuator, Exchange and router-panel probes |
| 3 | [Block scanner tools and unused methods](rules/3-block-scanner-tools-and-unused-methods.txt) | Block | Known scanner user agents, empty user agents, WebDAV and TRACE |
| 4 | [Challenge cloud servers](rules/4-challenge-cloud-servers.txt) | Managed Challenge | Visits from cheap cloud and VPS hosts, where most scans come from |
| 5 | [Block attack strings in the URL](rules/5-block-attack-strings-in-url.txt) | Block | Script injection, SQL injection, path traversal, file inclusion, Log4Shell |

## Read this first

**Is your site WordPress or PHP?** Then rules 1 and 2 will break it as written. Rule 1 blocks `.php` files and rule 2 blocks `/wp-` paths. Before you paste them:

- In rule 1, delete `"php" "php5" "php7" "phtml"` from the extension list, and `"/composer.json"` if your host serves it on purpose (most don't).
- In rule 2, delete the `/wp-`, `wlwmanifest` and `xmlrpc` lines. Keep the rest.

These rules are built for sites that don't run server scripts: static sites, Cloudflare Pages and Workers, Next.js, Astro, Hugo, Ghost, Shopify front ends, single-page apps and APIs.

**Do you have an API or app backend behind Cloudflare?** Rules 3 and 4 have a placeholder, `api.example.com`. Replace it with your API's hostname so mobile apps, webhooks and scripts that call it aren't blocked or challenged. If you have more than one, list them with a space between: `{"api.example.com" "hooks.example.com"}`. If you have none, leave the placeholder as it is. It never matches, so it does no harm.

## What the free plan allows

Checked against Cloudflare's docs in December 2026.

- **5 custom rules per domain.** These five use all of them. If you already have custom rules, see [Fitting them in](#fitting-them-in).
- **No regex.** The `matches` operator needs the Business plan. These rules use only `contains`, `eq`, `in {...}`, `starts_with()`, `lower()` and `url_decode()`, which work on every plan.
- **4,096 characters per expression.** The longest rule here is about 1,200.
- **Every action but Log.** These rules use Block and Managed Challenge.
- **`cf.client.bot`** (known good bots) is available on every plan. The Enterprise-only field `cf.bot_management.verified_bot` isn't used.

Your free plan also includes the **Cloudflare Free Managed Ruleset**. It's on by default, and these rules sit alongside it. Check it under Security, Security rules, Managed rules.

## How to add the rules

1. In the [Cloudflare dashboard](https://dash.cloudflare.com/), open your domain, then **Security**, then **Security rules**.
2. Select **Create rule**, then **Custom rules**.
3. Type the rule name from the table above.
4. Select **Edit expression** and paste the expression from the rule's file in [`rules/`](rules/).
5. Under **Then take action**, pick the action from the table (Block, or Managed Challenge for rule 4).
6. Select **Deploy**.
7. Repeat for the other four.

### Put them in order

Cloudflare runs custom rules from top to bottom, and the first Block or Challenge that matches wins. Drag them into this order on the Custom rules list:

1. Rule 1, Block secret and backup files
2. Rule 2, Block CMS and admin-panel probes
3. Rule 3, Block scanner tools and unused methods
4. Rule 5, Block attack strings in the URL
5. Rule 4, Challenge cloud servers

Rule 4 goes last on purpose, so the cheaper Block rules catch obvious scans before Cloudflare spends a challenge on them. If you already have an allow rule (a Skip rule for your own IP, for example), keep it above all five.

### Check they work

Open **Security**, then **Events**, and filter by the rule name. Within a day you should see blocked requests for paths like `/.env`, `/wp-login.php` and `/.git/config`. To test rule 1 yourself, visit `https://your-domain/.env` and you should get Cloudflare's block page.

## What each rule could break

**Rule 1:** a real file with one of the listed extensions, such as a `.gz` or `.tar` download, a `.log` you publish, or a `.yml` or `.toml` file served on purpose. Delete that extension from the list. `/.well-known/` stays open so app links, security.txt and certificate checks keep working.

**Rule 2:** a real page whose path contains one of these words, such as `/debug/`, `/telescope` or `/solr/`. Delete that line.

**Rule 3:** a monitoring tool or script of yours that sends no user agent to your website. Give it a user agent, or add its hostname to the `api.example.com` list. Google, Bing and other known bots are never caught by the empty user agent check.

**Rule 4:** anything you run on one of these cloud hosts that loads your website without a browser, such as an uptime monitor, a webhook sender or an RSS reader. A challenge needs a browser, so these fail. Real people on a VPN pass the challenge. Add the hostname those tools call to the `api.example.com` list, or move the monitor to another provider. The networks in the list are DigitalOcean (14061), OVH (16276), Hetzner (24940), Contabo (51167), Linode/Akamai (63949), Vultr (20473), M247 (9009), Tencent Cloud (132203), Alibaba Cloud (45102, 37963) and Huawei Cloud (136907), plus several smaller hosting networks that turn up often in scan traffic (212238, 207812, 202425, 62240, 47890, 210644, 211298). Remove any you rely on.

**Rule 5:** a search box or form that puts one of these strings in the URL, such as `../`, `<script` or `sleep(`. Developer docs and security blogs are the usual case. Delete that line, or skip the rule on that path by adding `and not starts_with(http.request.uri.path, "/search")`.

## Search engines and AI crawlers

None of the five rules block Googlebot, Bingbot, or AI crawlers such as GPTBot, ClaudeBot, OAI-SearchBot and PerplexityBot.

- **Rules 1, 2 and 5** match only scanner paths and attack strings, which crawlers don't request.
- **Rule 3** matches scanner tool names. None of them is a crawler's name.
- **Rule 4** skips every bot Cloudflare has verified (`cf.client.bot`). It doesn't trust the user agent alone, because scanners fake Googlebot's.

If you see a "Googlebot" blocked in your events, check where it came from. Real Googlebot comes from Google's network. One from a VPS provider is a fake.

If you want AI crawlers blocked or allowed, use the AI crawler settings under **Security**, **Settings**, **Bot traffic**, not these rules.

## Fitting them in

You get 5 custom rules per domain on the free plan, and every rule here uses one. If you already have rules:

- **Merge** rules that share an action. Two Block rules `A` and `B` become one: `(A) or (B)`. Stay under 4,096 characters.
- **Drop** the rule you need least. Rule 4 is the easiest to give up if you also turn on Bot Fight Mode (Security, Settings), which challenges many of the same visitors.

The free plan also gives each domain one **rate limiting rule**, separate from these five. A good first one limits your login or contact form path.

## Deploy with the API

[`rules.json`](rules.json) holds all five rules in the format the Rulesets API takes. Edit the placeholders in the files under `rules/`, run `python3 scripts/build.py` to rebuild it, then:

```bash
curl "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/rulesets/phases/http_request_firewall_custom/entrypoint" \
  --request PUT \
  --header "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  --header "Content-Type: application/json" \
  --data @rules.json
```

This **replaces every custom rule on the zone** with these five, in the right order. If you have rules of your own, add them to `rules.json` first, or use the dashboard. The API token needs the **Zone WAF: Edit** permission for that zone.

`scripts/build.py` also checks each expression against the free plan's limits: the length, no regex operators, and balanced brackets.

## Contributing

Seen a scanner path, user agent or network these miss, or a false positive? Open an issue or a pull request. Keep every change within the free plan's limits and run `python3 scripts/build.py` before you commit.

## Licence

[MIT](LICENSE). Use these at your own risk, and watch your Security events for a day or two after you add them.
