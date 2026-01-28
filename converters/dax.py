from core.ai_engine import AIEngine

class DaxConverter:
    def __init__(self):
        self.ai = AIEngine()
        self.data_model = None

    def validate_model(self, script):
        prompt = f"""Analyze this Qlik script and extract the data model (tables and columns).
Return ONLY a JSON object with this structure:
{{"tables": {{"TableName": ["Column1", "Column2"]}}}}

Qlik Script:
{script}

Output pure JSON only, no markdown, no explanations."""
        
        result = self.ai.execute(prompt, temperature=0.1)
        if "AI_ERROR" not in result:
            self.data_model = result
        return result

    def convert_single(self, qlik_expression):
        if not self.data_model:
            return "ERROR: Data model not validated. Run validate_model first."
        
        prompt = f"""Convert this Qlik Set Analysis expression to DAX.

Data Model:
{self.data_model}

Qlik Expression:
{qlik_expression}

Requirements:
- Use EXACT table and column names from the data model above
- Generate syntactically correct DAX
- Support Set Analysis, aggregations, filters
- NO placeholders, NO temporary names
- Output ONLY the DAX code, no explanations

DAX Output:"""
        
        return self.ai.execute(prompt, temperature=0.1, max_tokens=2000)

    def convert_batch(self, measures_csv):
        if not self.data_model:
            return "ERROR: Data model not validated."
        
        prompt = f"""Convert Qlik measures to DAX. Return RFC 4180 compliant CSV format.

Data Model:
{self.data_model}

Input CSV:
{measures_csv}

CRITICAL CSV FORMATTING RULES:
1. First line: MeasureName,QlikExpression,DAXExpression
2. Each field MUST be enclosed in double quotes: "field"
3. Escape internal quotes by doubling them: ""
4. One measure per line
5. Use EXACT table/column names from data model
6. Generate syntactically correct DAX
7. NO markdown blocks, NO explanations, NO extra text

Example output format:
"Total Sales","Sum(Amount)","SUM(Orders[Amount])"
"Count Orders","Count(OrderID)","COUNTROWS(Orders)"

Generate CSV now:"""
        
        return self.ai.execute(prompt, temperature=0.05, max_tokens=4000)
