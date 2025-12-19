import chardet

with open("/Users/duardo/Downloads/2025-06-18/geo_contribuinte.csv", "rb") as f:
    raw_data = f.read()
    result = chardet.detect(raw_data)
    print(result)
