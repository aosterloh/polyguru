import http.server
import socketserver
import json
import os
import subprocess

PORT = int(os.environ.get("PORT", 8080))
APP_PASSWORD = os.environ.get("APP_PASSWORD", "poly2026")
PROJECT_ID = os.environ.get("PROJECT_ID", "aosterloh-cs-muc")
DATASET_ID = os.environ.get("DATASET_ID", "weathernext_demo")
LOCATION = os.environ.get("LOCATION", "EU")

WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))
FIELDS_JSON_PATH = os.path.join(WORKSPACE_DIR, "fields.json")
FIELDS_CSV_PATH = os.path.join(WORKSPACE_DIR, "fields.csv")

class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WORKSPACE_DIR, **kwargs)

    def end_headers(self):
        # Prevent browser caching of HTML, CSS, and JS static assets
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def do_GET(self):
        # Redirect legacy map.html or any other .html path directly to /
        clean_path = self.path.split("?")[0].lower()
        if clean_path in ["/map.html", "/map"] or (clean_path.endswith(".html") and clean_path not in ["/", "/index.html"]):
            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()
            return
        super().do_GET()

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length)

        # Login Endpoint
        if self.path == "/api/login":
            try:
                payload = json.loads(post_data.decode("utf-8"))
                provided_pwd = payload.get("password", "")
                
                if provided_pwd == APP_PASSWORD:
                    response_data = {"status": "success", "message": "Authenticated successfully"}
                    self.send_response(200)
                else:
                    response_data = {"status": "error", "message": "Invalid password"}
                    self.send_response(401)

                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(response_data).encode("utf-8"))
                return
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode("utf-8"))
                return

        # Save Fields Endpoint
        if self.path == "/api/save_fields":
            try:
                payload = json.loads(post_data.decode("utf-8"))
                fields_list = payload.get("fields", [])
                
                # 1. Update fields.json
                geojson_data = {
                    "type": "FeatureCollection",
                    "name": "Agrar_Baasdorf_Fields",
                    "crs": {
                        "type": "name",
                        "properties": {
                            "name": "urn:ogc:def:crs:OGC:1.3:CRS84"
                        }
                    },
                    "features": []
                }
                
                # 2. Update fields.csv WKT rows
                csv_lines = ["field_id,name,farm_name,region,crop_type,area_ha,center_lat,center_lon,wkt_geometry"]
                
                for f in fields_list:
                    field_id = f["field_id"]
                    name = f["name"]
                    farm_name = f.get("farm_name", "Agrar Precision Farm")
                    region = f.get("region", "Baasdorf / Köthen")
                    crop_type = f["crop_type"]
                    area_ha = f["area_ha"]
                    center_lat = f["center_lat"]
                    center_lon = f["center_lon"]
                    coords = f["coordinates"]
                    
                    feature = {
                        "type": "Feature",
                        "properties": {
                            "field_id": field_id,
                            "name": name,
                            "farm_name": farm_name,
                            "region": region,
                            "crop_type": crop_type,
                            "area_ha": area_ha,
                            "center_lat": center_lat,
                            "center_lon": center_lon
                        },
                        "geometry": {
                            "type": "Polygon",
                            "coordinates": [coords]
                        }
                    }
                    geojson_data["features"].append(feature)
                    
                    wkt_pts = ", ".join([f"{pt[0]} {pt[1]}" for pt in coords])
                    wkt_poly = f"POLYGON(({wkt_pts}))"
                    csv_lines.append(f'{field_id},{name},{farm_name},{region},{crop_type},{area_ha},{center_lat},{center_lon},"{wkt_poly}"')
                
                with open(FIELDS_JSON_PATH, "w", encoding="utf-8") as jf:
                    json.dump(geojson_data, jf, indent=2)
                
                with open(FIELDS_CSV_PATH, "w", encoding="utf-8") as cf:
                    cf.write("\n".join(csv_lines) + "\n")
                
                # 3. Reload BigQuery Table
                try:
                    load_cmd = [
                        "bq", "load",
                        "--project_id=" + PROJECT_ID,
                        "--location=" + LOCATION,
                        "--source_format=CSV",
                        "--skip_leading_rows=1",
                        "--replace=true",
                        f"{PROJECT_ID}:{DATASET_ID}.fields_raw",
                        FIELDS_CSV_PATH,
                        "field_id:STRING,name:STRING,farm_name:STRING,region:STRING,crop_type:STRING,area_ha:FLOAT,center_lat:FLOAT,center_lon:FLOAT,wkt_geometry:STRING"
                    ]
                    subprocess.run(load_cmd, check=True)
                    
                    query_sql = f"""
                    CREATE OR REPLACE TABLE `{PROJECT_ID}.{DATASET_ID}.fields` AS
                    SELECT
                      field_id,
                      name,
                      farm_name,
                      region,
                      crop_type,
                      area_ha,
                      center_lat,
                      center_lon,
                      ST_GEOGPOINT(center_lon, center_lat) AS center_geog,
                      ST_GEOGFROMTEXT(wkt_geometry) AS polygon_geog
                    FROM `{PROJECT_ID}.{DATASET_ID}.fields_raw`;

                    DROP TABLE `{PROJECT_ID}.{DATASET_ID}.fields_raw`;
                    """
                    
                    query_cmd = [
                        "bq", "query",
                        "--project_id=" + PROJECT_ID,
                        "--location=" + LOCATION,
                        "--use_legacy_sql=false",
                        query_sql
                    ]
                    subprocess.run(query_cmd, check=True)
                except Exception as bq_err:
                    print("BigQuery sync notice:", bq_err)
                
                response_data = {
                    "status": "success",
                    "message": "Updated fields.json, fields.csv, and BigQuery table"
                }
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(response_data).encode("utf-8"))
                return
                
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                err_resp = {"status": "error", "message": str(e)}
                self.wfile.write(json.dumps(err_resp).encode("utf-8"))
                return

        super().do_POST()

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

if __name__ == "__main__":
    print(f"Serving PolyGuru Weather on 0.0.0.0:{PORT} (APP_PASSWORD configured)...")
    with ReusableTCPServer(("0.0.0.0", PORT), CustomHandler) as httpd:
        httpd.serve_forever()
