import React, { useState } from 'react';
import axios from 'axios';

const MedicalNoteForm = () => {
  const [note, setNote] = useState('');
  const [entities, setEntities] = useState({});
  const [selectedAPI, setSelectedAPI] = useState('all');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await axios.post('http://localhost:8000/api/extract-entities/', {
        text: note,
        type: selectedAPI
      });
      setEntities(res.data);
    } catch (err) {
      setError('Error extracting medical data.');
      setEntities({});
    } finally {
      setLoading(false);
    }
  };

  const formatLabel = (ent) => {
    if (ent.Category === 'PROTECTED_HEALTH_INFORMATION') {
      return `PHI (${ent.Type})`;
    }
    if (ent.Category) {
      return ent.Type ? `${ent.Category} (${ent.Type})` : ent.Category;
    }
    return ent.Type || 'Unknown';
  };

  const renderEntityList = () => {
    if (selectedAPI !== 'all') {
      if (!Array.isArray(entities)) return null;
      return (
        <ul className="mt-3">
          {entities.map((ent, i) => (
            <li key={i}>
              <strong>{formatLabel(ent)}</strong>: {ent.Text}
            </li>
          ))}
        </ul>
      );
    } else {
      return Object.entries(entities).map(([apiName, items]) => (
        <div key={apiName} className="mt-3">
          <h6 className="text-capitalize">{apiName.replace(/_/g, ' ')}</h6>
          <ul>
            {items.map((ent, i) => (
              <li key={i}>
                <strong>{formatLabel(ent)}</strong>: {ent.Text}
              </li>
            ))}
          </ul>
        </div>
      ));
    }
  };

  return (
    <div className="container mt-4">
      <h4>Extract Medical Entities</h4>
      <form onSubmit={handleSubmit}>
        <textarea
          value={note}
          onChange={(e) => setNote(e.target.value)}
          placeholder="Paste doctor's notes here..."
          rows={10}
          className="form-control"
        />

        <select
          className="form-select mt-2"
          value={selectedAPI}
          onChange={(e) => setSelectedAPI(e.target.value)}
        >
          <option value="all">All APIs</option>
          <option value="detect_entities_v2">General Entities</option>
          <option value="detect_phi">PHI Detection</option>
          <option value="infer_icd10_cm">ICD-10-CM Codes</option>
          <option value="infer_rx_norm">RxNorm</option>
          <option value="infer_snomedct">SNOMED CT</option>
        </select>

        <button type="submit" className="btn btn-primary mt-2" disabled={loading}>
          {loading ? 'Extracting...' : 'Extract'}
        </button>
      </form>

      {error && <div className="alert alert-danger mt-3">{error}</div>}

      <div className="mt-4">
        <h5>Extracted Medical Data:</h5>
        {renderEntityList()}
      </div>
    </div>
  );
};

export default MedicalNoteForm;
