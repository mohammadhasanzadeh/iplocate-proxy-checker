# IPLocate proxy checker

Lightweight async script to fetch free proxy lists by country and check which proxies are working and their latency.

**Highlights**

- Fetches proxy lists from the [iplocate free-proxy-list](https://github.com/iplocate/free-proxy-list) repository.
- Tests proxies concurrently using `aiohttp` + `aiohttp_socks`.
- Filters and prints only working proxies and their latency.

**Requirements**

- Python 3.12+
- See [requirements.txt](requirements.txt) for Python packages.

Install dependencies:

```bash
pip install -r requirements.txt
```

Or with [`mise`](https://mise.jdx.dev/) to automate virtualenv creation:

```bash
mise trust
mise install
mise run install
```

Usage
-----

Test only specific countries (comma-separated alpha-2 ISO country codes):

```bash
python3 proxycheck.py --only US,GB,DE
```

Use `--proxy` to route the upstream proxy-list fetch through an HTTP or SOCKS proxy, for example when GitHub access is restricted or you want to fetch through a local proxy server:

```bash
python3 proxycheck.py --proxy socks5://127.0.0.1:1080 --only US,GB,DE
```

Basic run (tests proxies for all valid countries) (**Not recommended**):

```bash
python3 proxycheck.py
```
**GitHub may temporarily block access for up to 24 hours if you exceed its rate limits.**

Output
------

The script prints each country code followed by working proxies and their measured latency in seconds, for example:

```
US
http://1.2.3.4:8080 0.423S
http://5.6.7.8:1080 0.789S
```

Configuration
-------------

Two top-level constants control concurrency behavior in the script:

- `COUNTRY_BATCH_SIZE` — how many countries to fetch in parallel.
- `PROXY_BATCH_SIZE` — how many proxy checks to run in parallel per country.

Adjust these in `proxycheck.py` to tune performance and resource usage.

Notes
-----

- The script depends on the public `iplocate` proxy lists (raw GitHub URL). Availability or format changes on that source may affect results.
- The script uses `asyncio.TaskGroup` and `itertools.batched`, which require a modern Python runtime (3.12+).
