from core.ai_engine import AIEngine
import base64
import json
from PIL import Image
import zipfile
import os
from datetime import datetime
import random

class VizConverter:
    TYPES = {"kpi":"card","bar":"clusteredBarChart","column":"clusteredColumnChart","line":"lineChart","pie":"pieChart","donut":"donutChart","table":"tableEx","slicer":"slicer","gauge":"gauge","card":"card"}
    
    def __init__(self):
        self.ai = AIEngine()

    def convert_dashboard(self, image_path, dashboard_name):
        try:
            img = Image.open(image_path)
            w, h = img.size
            img.close()
            
            if w < 800 or h < 600:
                return {"error": "Min 800x600 resolution required", "status": "failed"}
            
            with open(image_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            
            data = self._analyze(b64, w, h)
            pbix = self._generate(data, dashboard_name, w, h)
            
            return {
                "pbix_file": pbix,
                "visual_count": len(data["visuals"]),
                "dashboard_name": dashboard_name,
                "dimensions": {"width": w, "height": h},
                "status": "success"
            }
        except Exception as e:
            import traceback
            return {"error": str(e), "traceback": traceback.format_exc(), "status": "failed"}

    def _analyze(self, b64, w, h):
        prompt = f"""Analyze {w}x{h} dashboard. Return JSON only:
{{"visuals":[{{"type":"bar","title":"Sales","x":50,"y":100,"w":400,"h":300,"cat":"Region","val":"Revenue","data":[{{"Region":"North","Revenue":120000}}]}}]}}

Detect ALL visuals with: type(bar/pie/card/line/column/table/slicer), title, x, y, w, h, cat(category field), val(measure field), data(5 sample rows)."""

        result = self.ai.execute_with_image(prompt, b64, temperature=0.05)
        return self._parse(result, w, h)

    def _parse(self, resp, w, h):
        try:
            cleaned = resp.strip().replace("```json","").replace("```","")
            raw = json.loads(cleaned)
            vlist = raw.get("visuals", raw if isinstance(raw, list) else [])
            
            visuals = []
            all_data = []
            
            for i, v in enumerate(vlist):
                vtype = self.TYPES.get(v.get("type","card").lower(), "card")
                x = max(0, min(int(v.get("x",0)), w-100))
                y = max(0, min(int(v.get("y",0)), h-100))
                vw = min(int(v.get("w",v.get("width",300))), w-x)
                vh = min(int(v.get("h",v.get("height",200))), h-y)
                cat = v.get("cat",v.get("category","Category"))
                val = v.get("val",v.get("measure","Value"))
                data = v.get("data",v.get("sampleData",[]))
                
                if not data:
                    data = [{cat:f"Item{j+1}", val:random.randint(50000,200000)} for j in range(5)]
                
                visuals.append({
                    "id": f"v{i}",
                    "type": vtype,
                    "title": v.get("title",f"Visual {i+1}"),
                    "x": x, "y": y, "w": vw, "h": vh,
                    "cat": cat, "val": val,
                    "color": v.get("color","#118DFF")
                })
                all_data.extend(data)
            
            if not visuals:
                visuals = [{"id":"v0","type":"card","title":"Total","x":20,"y":20,"w":200,"h":120,"cat":"Metric","val":"Value","color":"#118DFF"}]
                all_data = [{"Metric":"Total","Value":100000}]
            
            return {"visuals": visuals, "data": all_data}
        except:
            return {"visuals": [{"id":"v0","type":"card","title":"Total","x":20,"y":20,"w":200,"h":120,"cat":"Metric","val":"Value","color":"#118DFF"}], "data": [{"Metric":"Total","Value":100000}]}

    def _generate(self, data, name, w, h):
        os.makedirs("outputs", exist_ok=True)
        path = f"outputs/{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pbix"
        
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr("Version", "1.0")
            z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="json" ContentType="application/json"/></Types>')
            z.writestr("_rels/.rels", '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="R1" Type="http://schemas.microsoft.com/powerbi/report" Target="/Report/Layout"/></Relationships>')
            z.writestr("SecurityBindings", b"\x00")
            
            layout = self._build_layout(data, name, w, h)
            z.writestr("Report/Layout", json.dumps(layout))
            
            model = self._build_model(data)
            z.writestr("DataModelSchema", json.dumps(model))
            
            mashup = self._build_mashup(data)
            z.writestr("DataMashup", mashup)
        
        return path

    def _build_layout(self, data, name, w, h):
        containers = []
        for i, v in enumerate(data["visuals"]):
            cfg = {
                "name": v["id"],
                "layouts": [{"id": 0, "position": {"x": v["x"], "y": v["y"], "z": i*1000, "width": v["w"], "height": v["h"]}}],
                "singleVisual": {
                    "visualType": v["type"],
                    "projections": self._get_proj(v),
                    "vcObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {"Value": f"'{v['title']}'"}}}, "fontColor": {"solid": {"color": v["color"]}}}}]}
                }
            }
            containers.append({"x": v["x"], "y": v["y"], "z": i*1000, "width": v["w"], "height": v["h"], "config": json.dumps(cfg)})
        
        return {
            "name": name,
            "pages": [{"name": "p1", "displayName": name, "width": w, "height": h, "displayOption": 1, "visualContainers": containers}],
            "sections": [{"name": "p1", "displayName": name, "width": w, "height": h, "visualContainers": containers, "filters": "[]"}]
        }
    
    def _get_proj(self, v):
        if v["type"] == "card":
            return {"Values": [{"queryRef": f"Sum_{v['val']}"}]}
        elif v["type"] in ["clusteredBarChart","clusteredColumnChart","lineChart"]:
            return {"Category": [{"queryRef": v["cat"]}], "Y": [{"queryRef": f"Sum_{v['val']}"}]}
        elif v["type"] in ["pieChart","donutChart"]:
            return {"Category": [{"queryRef": v["cat"]}], "Values": [{"queryRef": f"Sum_{v['val']}"}]}
        elif v["type"] == "slicer":
            return {"Values": [{"queryRef": v["cat"]}]}
        else:
            return {"Values": [{"queryRef": v["cat"]}, {"queryRef": f"Sum_{v['val']}"}]}
    
    def _build_model(self, data):
        cols = set()
        for v in data["visuals"]:
            cols.add((v["cat"], "string"))
            cols.add((v["val"], "int64"))
        
        columns = [{"name": c[0], "dataType": c[1], "sourceColumn": c[0]} for c in cols]
        measures = [{"name": f"Total {v['val']}", "expression": f"SUM(Data[{v['val']}])"} for v in data["visuals"]]
        
        return {
            "name": "Model",
            "compatibilityLevel": 1550,
            "model": {
                "culture": "en-US",
                "tables": [{"name": "Data", "columns": columns, "measures": measures, "partitions": [{"name": "P1", "mode": "import", "source": {"type": "m", "expression": "Data"}}]}]
            }
        }
    
    def _build_mashup(self, data):
        records = ',\n'.join(['{' + ','.join([f'[{k}=' + (f'"{v}"' if isinstance(v,str) else str(v)) + ']' for k,v in r.items()]) + '}' for r in data["data"][:15]])
        mquery = f'let\n  Source = Table.FromRecords({{\n{records}\n  }})\nin\n  Source'
        return json.dumps({"QueryGroups": [{"Queries": [{"Name": "Data", "Formula": mquery}]}]})

