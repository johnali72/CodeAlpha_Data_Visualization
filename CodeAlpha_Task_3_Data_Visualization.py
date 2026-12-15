import requests
import pandas as pd
import matplotlib.pyplot as plt

COUNTRIES={"IND":"India","BGD":"Bangladesh","PAK":"Pakistan","NPL":"Nepal","LKA":"Sri Lanka"}
INDICATORS={"NY.GDP.MKTP.CD":"gdp_current_usd","SP.POP.TOTL":"population"}
URL="https://api.worldbank.org/v2/country/{}/indicator/{}"

def get_data():
    rows=[]
    with requests.Session() as s:
        for code,name in COUNTRIES.items():
            for indicator,col in INDICATORS.items():
                r=s.get(URL.format(code,indicator),params={"date":"2000:2024","format":"json","per_page":200},timeout=30)
                r.raise_for_status(); payload=r.json()
                if isinstance(payload,list) and len(payload)>1 and payload[1]:
                    for item in payload[1]:
                        if item.get("date"):
                            rows.append({"country":name,"year":int(item["date"]),col:item.get("value")})
    if not rows: raise SystemExit("No World Bank data received. Check internet and retry.")
    df=pd.DataFrame(rows).groupby(["country","year"],as_index=False).first()
    df["gdp_per_capita_usd"]=df["gdp_current_usd"]/df["population"]
    return df.sort_values("year")

def main():
    df=get_data(); df.to_csv("visualization_source_data.csv",index=False)
    plt.figure(figsize=(10,6))
    for country,g in df.groupby("country"):
        plt.plot(g["year"],g["gdp_current_usd"]/1e9,marker="o",markersize=2,label=country)
    plt.title("GDP Trends in Selected South Asian Countries (Current US$)")
    plt.xlabel("Year"); plt.ylabel("GDP (billion current US$)"); plt.legend(); plt.grid(alpha=.25); plt.tight_layout()
    plt.savefig("gdp_trends.png",dpi=180); plt.close()
    latest=df.dropna(subset=["population"]).sort_values("year").groupby("country").tail(1)
    plt.figure(figsize=(9,5)); plt.bar(latest["country"],latest["population"]/1e6)
    plt.title("Latest Available Population by Country"); plt.xlabel("Country"); plt.ylabel("Population (millions)")
    plt.tight_layout(); plt.savefig("population_comparison.png",dpi=180); plt.close()
    plt.figure(figsize=(10,6))
    for country,g in df.groupby("country"):
        plt.plot(g["year"],g["gdp_per_capita_usd"],marker=".",label=country)
    plt.title("GDP per Capita Trends (Current US$)"); plt.xlabel("Year"); plt.ylabel("GDP per capita (US$)")
    plt.legend(); plt.grid(alpha=.25); plt.tight_layout(); plt.savefig("gdp_per_capita_trends.png",dpi=180); plt.close()
    print("Saved visualization_source_data.csv and three PNG charts.")

if __name__=="__main__": main()
