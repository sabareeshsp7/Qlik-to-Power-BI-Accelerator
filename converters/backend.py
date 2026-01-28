from core.ai_engine import AIEngine
import json

class BackendConverter:
    def __init__(self):
        self.ai = AIEngine()

    def convert_to_pyspark(self, qlik_script, mode="transformation"):
        prompt = f"""Convert this Qlik Data Load script to PySpark code for Microsoft Fabric.

Mode: {mode}
Qlik Script:
{qlik_script}

Requirements:
- Generate production-ready PySpark code
- Handle ApplyMap, subqueries, date functions, joins, aggregations
- Use proper Spark SQL syntax
- Include data transformations and schema definitions
- Code must be executable in Microsoft Fabric
- NO comments, clean code only

Output ONLY Python/PySpark code:"""
        
        pyspark_code = self.ai.execute(prompt, temperature=0.1, max_tokens=4000)
        
        semantic_model = self._generate_semantic_model(qlik_script, pyspark_code)
        
        return {
            "pyspark_code": pyspark_code,
            "semantic_model": semantic_model
        }

    def _generate_semantic_model(self, qlik_script, pyspark_code):
        prompt = f"""Generate a Power BI Semantic Model JSON from this data transformation.

Qlik Script:
{qlik_script}

PySpark Code:
{pyspark_code}

CRITICAL: Output ONLY raw JSON, NO markdown blocks, NO explanations.

JSON Structure:
{{
  "name": "SemanticModel",
  "tables": [
    {{
      "name": "TableName",
      "columns": [
        {{"name": "ColumnName", "dataType": "string|int64|double|dateTime"}}
      ]
    }}
  ],
  "relationships": [
    {{
      "fromTable": "Table1",
      "fromColumn": "Column1",
      "toTable": "Table2",
      "toColumn": "Column2"
    }}
  ]
}}

Generate JSON now:"""
        
        result = self.ai.execute(prompt, temperature=0.05, max_tokens=3000)
        
        cleaned = result.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            cleaned = "\n".join([l for l in lines if not l.startswith("```")])
        cleaned = cleaned.strip()
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()
        
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            return {
                "name": "SemanticModel",
                "tables": [],
                "relationships": [],
                "error": f"JSON Parse Error: {str(e)}",
                "raw": result
            }
