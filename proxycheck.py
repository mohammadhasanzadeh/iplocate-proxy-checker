import sys
import time
import argparse
import asyncio
from itertools import batched

import aiohttp
from aiohttp_socks import ProxyConnector

VALID_COUNTRIES_CODE = [
    "AD", "AE", "AF", "AG", "AI", "AL", "AM", "AO", "AQ", "AR", "AS", "AT", "AU", "AW", "AX",
    "AZ", "BA", "BB", "BD", "BE", "BF", "BG", "BH", "BI", "BJ", "BL", "BM", "BN", "BO", "BQ",
    "BR", "BS", "BT", "BV", "BW", "BY", "BZ", "CA", "CC", "CD", "CF", "CG", "CH", "CI", "CK",
    "CL", "CM", "CN", "CO", "CR", "CU", "CV", "CW", "CX", "CY", "CZ", "DE", "DJ", "DK", "DM",
    "DO", "DZ", "EC", "EE", "EG", "EH", "ER", "ES", "ET", "FI", "FJ", "FK", "FM", "FO", "FR",
    "GA", "GB", "GD", "GE", "GF", "GG", "GH", "GI", "GL", "GM", "GN", "GP", "GQ", "GR", "GS",
    "GT", "GU", "GW", "GY", "HK", "HM", "HN", "HR", "HT", "HU", "ID", "IE", "IL", "IM", "IN",
    "IO", "IQ", "IR", "IS", "IT", "JE", "JM", "JO", "JP", "KE", "KG", "KH", "KI", "KM", "KN",
    "KP", "KR", "KW", "KY", "KZ", "LA", "LB", "LC", "LI", "LK", "LR", "LS", "LT", "LU", "LV",
    "LY", "MA", "MC", "MD", "ME", "MF", "MG", "MH", "MK", "ML", "MM", "MN", "MO", "MP", "MQ",
    "MR", "MS", "MT", "MU", "MV", "MW", "MX", "MY", "MZ", "NA", "NC", "NE", "NF", "NG", "NI",
    "NL", "NO", "NP", "NR", "NU", "NZ", "OM", "PA", "PE", "PF", "PG", "PH", "PK", "PL", "PM",
    "PN", "PR", "PS", "PT", "PW", "PY", "QA", "RE", "RO", "RS", "RU", "RW", "SA", "SB", "SC",
    "SD", "SE", "SG", "SH", "SI", "SJ", "SK", "SL", "SM", "SN", "SO", "SR", "SS", "ST", "SV",
    "SX", "SY", "SZ", "TC", "TD", "TF", "TG", "TH", "TJ", "TK", "TL", "TM", "TN", "TO", "TR",
    "TT", "TV", "TW", "TZ", "UA", "UG", "UM", "US", "UY", "UZ", "VA", "VC", "VE", "VG", "VI",
    "VN", "VU", "WF", "WS", "YE", "YT", "ZA", "ZM", "ZW"
    ]

COUNTRY_BATCH_SIZE = 5
PROXY_BATCH_SIZE = 5
TEST_URL = "http://api.iplocate.io/ip"

async def check_proxy(proxy):
    connector = ProxyConnector.from_url(proxy)
 
    async with aiohttp.ClientSession(connector=connector) as session:
        try:
            start_time = time.time()
            response = await session.get(TEST_URL)
            latency = time.time() - start_time
            if response.status == 200:
                return {"proxy": proxy, "status": True, "latency": latency}

            return {"proxy": proxy, "status": False, "latency": latency}
        except:
            return {"proxy": proxy, "status": False, "latency": -1}


async def get_proxies(country, proxy=None):
    connector = ProxyConnector.from_url(proxy) if proxy else None
    list_url = f"https://raw.githubusercontent.com/iplocate/free-proxy-list/refs/heads/main/countries/{country}/proxies.txt"
    async with aiohttp.ClientSession(connector=connector) as session:
        async with session.get(list_url) as response:
            if response.status == 200:
                text = await response.text()
                return text.strip().split("\n")
            else:
                print(f"Fetch error for {country}: HTTP {response.status}, Ignoring this country.", file=sys.stderr)
                return []


async def main():
    parser = argparse.ArgumentParser(description="Proxy Check Script")
    parser.add_argument("-o", "--only", help="List of countries code")
    parser.add_argument("-p", "--proxy", help="Proxy to use for fetching proxy lists")
    args = parser.parse_args()

    target_countries = VALID_COUNTRIES_CODE
    if args.only:
        target_countries = args.only.split(",")
        target_countries = [country.strip() for country in target_countries]

    # Fetch proxy lists for the target countries in batches of COUNTRY_BATCH_SIZE:
    proxy_list = {}
    for batch in batched(target_countries, COUNTRY_BATCH_SIZE):
        async with asyncio.TaskGroup() as tg:
            for country in batch:
                if country not in VALID_COUNTRIES_CODE:
                    print(f"Invalid country code: {country}, Ignoring this country.", file=sys.stderr)
                    continue
                proxy_list[country] = tg.create_task(get_proxies(country, args.proxy))

    # Test the proxies for each country in batches of PROXY_BATCH_SIZE:
    country_results = {}
    for country, task in proxy_list.items():
        print("Test proxies for country:", country)
        results = []
        for batch in batched(task.result(), PROXY_BATCH_SIZE):
            async with asyncio.TaskGroup() as tg:
                for proxy in batch:
                    results.append(tg.create_task(check_proxy(proxy)))

        country_results[country] = [item.result() for item in results]

    # Print results:
    for country, proxies in country_results.items():
        print(country)
        for item in proxies:
            if not item["status"]:
                continue
            print(item["proxy"], f"{item["latency"]}S")

if __name__ == "__main__":
    asyncio.run(main())