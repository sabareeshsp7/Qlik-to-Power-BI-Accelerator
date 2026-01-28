import React, { useState } from 'react';
import { validateModel, convertDax, batchConvertDax, convertBackend, convertViz } from './api';
import './App.css';

const DaxTab = () => {
  const [script, setScript] = useState('');
  const [expression, setExpression] = useState('');
  const [csvFile, setCsvFile] = useState(null);
  const [result, setResult] = useState('');
  const [loading, setLoading] = useState(false);

  const handleValidate = async () => {
    setLoading(true);
    try {
      const res = await validateModel(script);
      setResult(JSON.stringify(res.data.result, null, 2));
    } catch (err) {
      setResult('Error: ' + err.message);
    }
    setLoading(false);
  };

  const handleConvert = async () => {
    setLoading(true);
    try {
      const res = await convertDax(expression);
      setResult(res.data.dax);
    } catch (err) {
      setResult('Error: ' + err.message);
    }
    setLoading(false);
  };

  const handleBatch = async () => {
    if (!csvFile) return;
    setLoading(true);
    const text = await csvFile.text();
    try {
      const res = await batchConvertDax(text);
      setResult(res.data.csv);
    } catch (err) {
      setResult('Error: ' + err.message);
    }
    setLoading(false);
  };

  return (
    <div className="tab-content">
      <h2>DAX Converter</h2>
      <section>
        <h3>Validate Data Model</h3>
        <textarea value={script} onChange={(e) => setScript(e.target.value)} placeholder="Qlik Script" rows={6} />
        <button onClick={handleValidate} disabled={loading}>Validate</button>
      </section>
      <section>
        <h3>Single Convert</h3>
        <textarea value={expression} onChange={(e) => setExpression(e.target.value)} placeholder="Qlik Expression" rows={4} />
        <button onClick={handleConvert} disabled={loading}>Convert to DAX</button>
      </section>
      <section>
        <h3>Batch Convert</h3>
        <input type="file" accept=".csv" onChange={(e) => setCsvFile(e.target.files[0])} />
        <button onClick={handleBatch} disabled={loading}>Batch Convert</button>
      </section>
      {loading && <div className="loader">Converting...</div>}
      {result && <pre className="result">{result}</pre>}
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
      <textarea value={script} onChange={(e) => setScript(e.target.value)} placeholder="Qlik Data Load Script" rows={10} />
      <div>
        <label><input type="radio" value="transformation" checked={mode === 'transformation'} onChange={(e) => setMode(e.target.value)} /> Transformation</label>
        <label><input type="radio" value="extraction" checked={mode === 'extraction'} onChange={(e) => setMode(e.target.value)} /> Extraction</label>
      </div>
      <button onClick={handleConvert} disabled={loading}>Convert to PySpark</button>
      {loading && <div className="loader">Converting...</div>}
      {result && (
        <div>
          {result.pyspark_code && <div><h3>PySpark Code</h3><pre className="result">{result.pyspark_code}</pre></div>}
          {result.semantic_model && <div><h3>Semantic Model</h3><pre className="result">{JSON.stringify(result.semantic_model, null, 2)}</pre></div>}
          {result.error && <div className="error">{result.error}</div>}
        </div>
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
      <input type="text" value={name} onChange={(e) => setName(e.target.value)} placeholder="Dashboard Name" />
      <input type="file" accept="image/*" onChange={(e) => setImage(e.target.files[0])} />
      <button onClick={handleConvert} disabled={loading}>Convert Dashboard</button>
      {loading && <div className="loader">Analyzing...</div>}
      {result && (
        <div>
          {result.specification && <div><h3>Specification</h3><pre className="result">{JSON.stringify(result.specification, null, 2)}</pre></div>}
          {result.pbix_structure && <div><h3>PBIX Structure</h3><pre className="result">{JSON.stringify(result.pbix_structure, null, 2)}</pre></div>}
          {result.error && <div className="error">{result.error}</div>}
        </div>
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
