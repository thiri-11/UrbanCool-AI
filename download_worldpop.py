
import json
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent

# 1. Load Yangon boundary
boundary_path = ROOT / "data/boundaries/ycdc_boundary.geojson"

with open(boundary_path, encoding="utf-8") as f:
    boundary = json.load(f)

# 2. WorldPop API settings
url = "https://api.worldpop.org/v3/raster"

payload = {
    "geojson": boundary,
    "year": 2025,
    "layer": "population",
    "resolution": "100m"
}

# 3. Request raster
print("Requesting WorldPop 2025 raster...")

response = requests.post(
    url,
    json=payload,
    timeout=300
)

print("HTTP status:", response.status_code)
print("Content type:", response.headers.get("Content-Type"))

response.raise_for_status()

# 4. Save GeoTIFF
if "tiff" not in response.headers.get("Content-Type", "").lower():
    print(response.text[:2000])
    raise RuntimeError("API did not return a GeoTIFF.")

output_dir = ROOT / "data/raw/worldpop"
output_dir.mkdir(parents=True, exist_ok=True)

output_path = output_dir / "yangon_population_2025_100m.tif"
output_path.write_bytes(response.content)

print("Download successful!")
print("Saved to:", output_path)
print("File size:", round(output_path.stat().st_size / (1024 * 1024), 2), "MB")
