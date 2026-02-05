import React, { useState } from 'react';
import { validateModel, convertDax, batchConvertDax, convertBackend, convertViz } from './api';
import './App.css';

const DaxTab = () => {
  const [script, setScript] = useState('');
  const [expression, setExpression] = useState('');
  const [csvFile, setCsvFile] = useState(null);
  const [validationResult, setValidationResult] = useState(null);
  const [daxResult, setDaxResult] = useState('');
  const [batchResult, setBatchResult] = useState('');
  const [loadingValidation, setLoadingValidation] = useState(false);
  const [loadingConvert, setLoadingConvert] = useState(false);
  const [loadingBatch, setLoadingBatch] = useState(false);
  const [showRawJson, setShowRawJson] = useState(false);

  const handleValidate = async () => {
    setLoadingValidation(true);
    setValidationResult(null);
    try {
      const res = await validateModel(script);
      const data = res.data.result;
      const parsedData = typeof data === 'string' ? JSON.parse(data) : data;
      setValidationResult(parsedData);
    } catch (err) {
      setValidationResult({ error: err.message });
    }
    setLoadingValidation(false);
  };

  const handleConvert = async () => {
    setLoadingConvert(true);
    setDaxResult('');
    try {
      const res = await convertDax(expression);
      setDaxResult(res.data.dax);
    } catch (err) {
      setDaxResult('Error: ' + err.message);
    }
    setLoadingConvert(false);
  };

  const handleBatch = async () => {
    if (!csvFile) return;
    setLoadingBatch(true);
    setBatchResult('');
    const text = await csvFile.text();
    try {
      const res = await batchConvertDax(text);
      setBatchResult(res.data.csv);
    } catch (err) {
      setBatchResult('Error: ' + err.message);
    }
    setLoadingBatch(false);
  };

  const parseCsvToTable = (csvText) => {
    const lines = csvText.trim().split('\n');
    if (lines.length < 2) return null;
    
    const headers = lines[0].split(',').map(h => h.trim().replace(/"/g, ''));
    const rows = lines.slice(1).map(line => {
      const values = [];
      let current = '';
      let inQuotes = false;
      
      for (let char of line) {
        if (char === '"') {
          inQuotes = !inQuotes;
        } else if (char === ',' && !inQuotes) {
          values.push(current.trim().replace(/"/g, ''));
          current = '';
        } else {
          current += char;
        }
      }
      values.push(current.trim().replace(/"/g, ''));
      return values;
    });
    
    return { headers, rows };
  };

  return (
    <div className="tab-content">
      <h2>DAX Converter</h2>
      
      {/* Step 1: Validation */}
      <section>
        <h3>Step 1: Validate Data Model</h3>
        <textarea 
          value={script} 
          onChange={(e) => setScript(e.target.value)} 
          placeholder="Paste your Qlik Script here..." 
          rows={8} 
        />
        <button onClick={handleValidate} disabled={loadingValidation}>
          {loadingValidation ? 'Validating...' : 'Validate Model'}
        </button>
      </section>

      {loadingValidation && (
        <div className="loading-section">
          <div className="loading-spinner"></div>
          <div className="loading-text">Validating data model...</div>
        </div>
      )}

      {validationResult && !validationResult.error && (
        <section className="success-section">
          <div className="success-badge">Model Validated</div>
          
          {validationResult.tables && (
            <div className="table-container">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Table Name</th>
                    <th>Columns</th>
                    <th>Column Count</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(validationResult.tables).map(([tableName, columns], index) => (
                    <tr key={tableName}>
                      <td>{index}</td>
                      <td><strong>{tableName}</strong></td>
                      <td>{Array.isArray(columns) ? columns.join(', ') : columns}</td>
                      <td>{Array.isArray(columns) ? columns.length : 0}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <div className="json-toggle">
            <button 
              className="secondary-btn" 
              onClick={() => setShowRawJson(!showRawJson)}
            >
              {showRawJson ? 'Hide' : 'View'} Raw JSON
            </button>
          </div>

          {showRawJson && (
            <pre className="result">{JSON.stringify(validationResult, null, 2)}</pre>
          )}
        </section>
      )}

      {validationResult && validationResult.error && (
        <div className="error">{validationResult.error}</div>
      )}

      {/* Step 2: Single Expression */}
      <section>
        <h3>Step 2: Convert Single Expression</h3>
        <textarea 
          value={expression} 
          onChange={(e) => setExpression(e.target.value)} 
          placeholder="Enter Qlik Expression to convert..." 
          rows={5} 
        />
        <button onClick={handleConvert} disabled={loadingConvert || !validationResult}>
          {loadingConvert ? 'Converting...' : 'Convert to DAX'}
        </button>
        {!validationResult && (
          <p style={{ color: '#dc2626', fontSize: '14px', marginTop: '8px' }}>
            Please validate data model first (Step 1)
          </p>
        )}
      </section>

      {loadingConvert && (
        <div className="loading-section">
          <div className="loading-spinner"></div>
          <div className="loading-text">Converting to DAX...</div>
        </div>
      )}

      {daxResult && !daxResult.startsWith('Error:') && (
        <section className="dax-result-section">
          <div className="dax-header">
            <h3>DAX - Converted Expression</h3>
            <button className="copy-btn" onClick={() => navigator.clipboard.writeText(daxResult)}>
              Copy code
            </button>
          </div>
          <div className="dax-code-block">
            <pre className="dax-code">{daxResult}</pre>
          </div>
        </section>
      )}

      {daxResult && daxResult.startsWith('Error:') && (
        <div className="error">{daxResult}</div>
      )}

      {/* Step 3: Batch Convert */}
      <section>
        <h3>Step 3: Batch Convert (CSV)</h3>
        <input 
          type="file" 
          accept=".csv" 
          onChange={(e) => setCsvFile(e.target.files[0])} 
        />
        <button onClick={handleBatch} disabled={loadingBatch || !csvFile || !validationResult}>
          {loadingBatch ? 'Processing...' : 'Batch Convert'}
        </button>
        {!validationResult && (
          <p style={{ color: '#dc2626', fontSize: '14px', marginTop: '8px' }}>
            Please validate data model first (Step 1)
          </p>
        )}
      </section>

      {loadingBatch && (
        <div className="loading-section">
          <div className="loading-spinner"></div>
          <div className="loading-text">Processing batch conversion...</div>
        </div>
      )}

      {batchResult && !batchResult.startsWith('Error:') && (() => {
        const tableData = parseCsvToTable(batchResult);
        return tableData ? (
          <section className="batch-result-section">
            <div className="success-badge">Batch conversion completed</div>
            <h3>Converted Measures</h3>
            <div className="table-container">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>#</th>
                    {tableData.headers.map((header, idx) => (
                      <th key={idx}>{header}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {tableData.rows.map((row, rowIdx) => (
                    <tr key={rowIdx}>
                      <td>{rowIdx}</td>
                      {row.map((cell, cellIdx) => (
                        <td key={cellIdx}>{cell}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        ) : (
          <section>
            <h3>Batch Results</h3>
            <pre className="result">{batchResult}</pre>
          </section>
        );
      })()}

      {batchResult && batchResult.startsWith('Error:') && (
        <div className="error">{batchResult}</div>
      )}
    </div>
  );
};

const BackendTab = () => {
  const [script, setScript] = useState('');
  const [mode, setMode] = useState('transformation');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleConvert = async () => {
    setLoading(true);
    try {
      const res = await convertBackend(script, mode);
      setResult(res.data);
    } catch (err) {
      setResult({ error: err.message });
    }
    setLoading(false);
  };

  return (
    <div className="tab-content">
      <h2>Backend Converter</h2>
      
      <section>
        <h3>Qlik Data Load Script</h3>
        <textarea 
          value={script} 
          onChange={(e) => setScript(e.target.value)} 
          placeholder="Paste your Qlik data load script here..." 
          rows={12} 
        />
        
        <div style={{ marginTop: '16px', marginBottom: '16px' }}>
          <label>
            <input 
              type="radio" 
              value="transformation" 
              checked={mode === 'transformation'} 
              onChange={(e) => setMode(e.target.value)} 
            />
            Transformation Mode
          </label>
          <label>
            <input 
              type="radio" 
              value="extraction" 
              checked={mode === 'extraction'} 
              onChange={(e) => setMode(e.target.value)} 
            />
            Extraction Mode
          </label>
        </div>
        
        <button onClick={handleConvert} disabled={loading}>
          {loading ? 'Converting...' : 'Convert to PySpark'}
        </button>
      </section>

      {result && (
        <>
          {result.pyspark_code && (
            <section>
              <h3>PySpark Code</h3>
              <pre className="result">{result.pyspark_code}</pre>
            </section>
          )}
          {result.semantic_model && (
            <section>
              <h3>Semantic Model</h3>
              <pre className="result">{JSON.stringify(result.semantic_model, null, 2)}</pre>
            </section>
          )}
          {result.error && (
            <div className="error">{result.error}</div>
          )}
        </>
      )}
    </div>
  );
};

const VizTab = () => {
  const [name, setName] = useState('');
  const [image, setImage] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleConvert = async () => {
    if (!image || !name) return;
    setLoading(true);
    const formData = new FormData();
    formData.append('dashboard_name', name);
    formData.append('image', image);
    try {
      const res = await convertViz(formData);
      setResult(res.data);
    } catch (err) {
      setResult({ error: err.message });
    }
    setLoading(false);
  };

  return (
    <div className="tab-content">
      <h2>Visualization Converter</h2>
      
      <section>
        <h3>Dashboard Details</h3>
        <input 
          type="text" 
          value={name} 
          onChange={(e) => setName(e.target.value)} 
          placeholder="Enter dashboard name..." 
        />
        <input 
          type="file" 
          accept="image/*" 
          onChange={(e) => setImage(e.target.files[0])} 
        />
        <button onClick={handleConvert} disabled={loading || !name || !image}>
          {loading ? 'Analyzing Dashboard...' : 'Convert Dashboard'}
        </button>
      </section>

      {result && (
        <>
          {result.specification && (
            <section>
              <h3>Dashboard Specification</h3>
              <pre className="result">{JSON.stringify(result.specification, null, 2)}</pre>
            </section>
          )}
          {result.pbix_structure && (
            <section>
              <h3>Power BI Structure</h3>
              <pre className="result">{JSON.stringify(result.pbix_structure, null, 2)}</pre>
            </section>
          )}
          {result.error && (
            <div className="error">{result.error}</div>
          )}
        </>
      )}
    </div>
  );
};

function App() {
  const [activeTab, setActiveTab] = useState('dax');

  return (
    <div className="App">
      <header><h1>Qlik to Power BI Accelerator</h1></header>
      <nav>
        <button className={activeTab === 'dax' ? 'active' : ''} onClick={() => setActiveTab('dax')}>DAX Converter</button>
        <button className={activeTab === 'backend' ? 'active' : ''} onClick={() => setActiveTab('backend')}>Backend Converter</button>
        <button className={activeTab === 'viz' ? 'active' : ''} onClick={() => setActiveTab('viz')}>Visualization Converter</button>
      </nav>
      <main>
        {activeTab === 'dax' && <DaxTab />}
        {activeTab === 'backend' && <BackendTab />}
        {activeTab === 'viz' && <VizTab />}
      </main>
    </div>
  );
}

export default App;
