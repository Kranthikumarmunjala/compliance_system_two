import React, { useState, useEffect } from 'react';

const API_BASE = 'http://127.0.0.1:8000/api';

export default function App() {
  const [users, setUsers] = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  const [claims, setClaims] = useState([]);
  const [allClaimsForReview, setAllClaimsForReview] = useState([]);
  const [claimLogs, setClaimLogs] = useState([]);
  const [activeTab, setActiveTab] = useState('employee'); 
  
  const [amount, setAmount] = useState('');
  const [desc, setDesc] = useState('');
  const [purpose, setPurpose] = useState('');
  
  const [inspectClaim, setInspectClaim] = useState(null);
  const [evidenceList, setEvidenceList] = useState([]);
  const [fileToUpload, setFileToUpload] = useState(null);

  const [statusHistory, setStatusHistory] = useState([]);
  const [remarks, setRemarks] = useState('');
  const [adjustmentAmount, setAdjustmentAmount] = useState('');
  const [adjustmentReason, setAdjustmentReason] = useState('');

  const [checkedEvidence, setCheckedEvidence] = useState(null);
  const [reuseCheckResult, setReuseCheckResult] = useState(null);
  const [flagNotes, setFlagNotes] = useState('');

  useEffect(() => {
    fetchUsers();
  }, []);

  useEffect(() => {
    if (selectedUser) {
      fetchClaims();
    }
  }, [selectedUser, activeTab]);

  const fetchUsers = async () => {
    try {
      const res = await fetch(`${API_BASE}/users/`);
      const data = await res.json();
      setUsers(data);
      if (data.length > 0 && !selectedUser) {
        setSelectedUser(data[0]);
      }
    } catch (err) {
      console.error("Error fetching users", err);
    }
  };

  const seedUsers = async () => {
    const defaultUsers = [
      { name: "John Employee", email: "john@enterprise.com", role: "EMPLOYEE" },
      { name: "Sarah Reviewer", email: "sarah@enterprise.com", role: "REVIEWER" },
      { name: "Marcus Controller", email: "marcus@enterprise.com", role: "CONTROLLER" }
    ];
    for (const u of defaultUsers) {
      await fetch(`${API_BASE}/users/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(u)
      });
    }
    fetchUsers();
  };

  const fetchClaims = async () => {
    if (!selectedUser) return;
    const headers = { 'X-User-ID': selectedUser.id };
    try {
      if (activeTab === 'employee' && selectedUser.role === 'EMPLOYEE') {
        const res = await fetch(`${API_BASE}/claims/`, { headers });
        const data = await res.json();
        setClaims(data);
      } else if (activeTab === 'reviewer' && selectedUser.role === 'REVIEWER') {
        const res = await fetch(`${API_BASE}/reviewer/claims/`, { headers });
        const data = await res.json();
        setAllClaimsForReview(data);
      } else if (activeTab === 'controller' && selectedUser.role === 'CONTROLLER') {
        const res = await fetch(`${API_BASE}/controller/claims/`, { headers });
        const data = await res.json();
        setClaims(data);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleCreateClaim = async (e) => {
    e.preventDefault();
    if (!selectedUser || selectedUser.role !== 'EMPLOYEE') return;
    try {
      const res = await fetch(`${API_BASE}/claims/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-User-ID': selectedUser.id
        },
        body: JSON.stringify({ amount: parseFloat(amount), description: desc, purpose })
      });
      if (res.ok) {
        setAmount('');
        setDesc('');
        setPurpose('');
        fetchClaims();
      } else {
        const errData = await res.json();
        alert(JSON.stringify(errData));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleInspectClaim = async (claim) => {
    setInspectClaim(claim);
    setRemarks('');
    setAdjustmentAmount('');
    setAdjustmentReason('');
    setCheckedEvidence(null);
    setReuseCheckResult(null);
    setFlagNotes('');
    
    try {
      const res = await fetch(`${API_BASE}/claims/${claim.id}/evidence-list/`, {
        headers: { 'X-User-ID': selectedUser.id }
      });
      const data = await res.json();
      setEvidenceList(data);
    } catch (err) {
      console.error(err);
    }

    try {
      const res = await fetch(`${API_BASE}/claims/${claim.id}/history/`, {
        headers: { 'X-User-ID': selectedUser.id }
      });
      const data = await res.json();
      setStatusHistory(data);
    } catch (err) {
      console.error(err);
    }

    try {
      const res = await fetch(`${API_BASE}/claims/${claim.id}/audit/`, {
        headers: { 'X-User-ID': selectedUser.id }
      });
      const data = await res.json();
      setClaimLogs(data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleFileUpload = async (e) => {
    e.preventDefault();
    if (!fileToUpload || !inspectClaim) return;
    const formData = new FormData();
    formData.append('file', fileToUpload);

    try {
      const res = await fetch(`${API_BASE}/claims/${inspectClaim.id}/evidence/`, {
        method: 'POST',
        headers: { 'X-User-ID': selectedUser.id },
        body: formData
      });
      if (res.ok) {
        setFileToUpload(null);
        handleInspectClaim(inspectClaim);
        fetchClaims();
      } else {
        const errData = await res.json();
        alert(JSON.stringify(errData));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleDeleteEvidence = async (evId) => {
    try {
      const res = await fetch(`${API_BASE}/claims/${inspectClaim.id}/evidence/${evId}/`, {
        method: 'DELETE',
        headers: { 'X-User-ID': selectedUser.id }
      });
      if (res.ok) {
        handleInspectClaim(inspectClaim);
        fetchClaims();
      } else {
        const errData = await res.json();
        alert(JSON.stringify(errData));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleSubmitClaim = async (claimId) => {
    try {
      const res = await fetch(`${API_BASE}/claims/${claimId}/submit/`, {
        method: 'POST',
        headers: { 'X-User-ID': selectedUser.id }
      });
      if (res.ok) {
        fetchClaims();
        setInspectClaim(null);
      } else {
        const errData = await res.json();
        alert(JSON.stringify(errData));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleReviewDecision = async (decision) => {
    try {
      const res = await fetch(`${API_BASE}/claims/${inspectClaim.id}/review/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-User-ID': selectedUser.id
        },
        body: JSON.stringify({ decision, remarks })
      });
      if (res.ok) {
        setInspectClaim(null);
        fetchClaims();
      } else {
        const errData = await res.json();
        alert(JSON.stringify(errData));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleFinalize = async () => {
    try {
      const res = await fetch(`${API_BASE}/claims/${inspectClaim.id}/finalize/`, {
        method: 'POST',
        headers: { 'X-User-ID': selectedUser.id }
      });
      if (res.ok) {
        setInspectClaim(null);
        fetchClaims();
      } else {
        const errData = await res.json();
        alert(JSON.stringify(errData));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleAdjust = async () => {
    try {
      const res = await fetch(`${API_BASE}/claims/${inspectClaim.id}/adjust/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-User-ID': selectedUser.id
        },
        body: JSON.stringify({ amount: parseFloat(adjustmentAmount), reason: adjustmentReason })
      });
      if (res.ok) {
        setInspectClaim(null);
        fetchClaims();
      } else {
        const errData = await res.json();
        alert(JSON.stringify(errData));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleCheckEvidenceReuse = async (ev) => {
    setCheckedEvidence(ev);
    try {
      const res = await fetch(`${API_BASE}/evidence/${ev.id}/check-reuse/`, {
        headers: { 'X-User-ID': selectedUser.id }
      });
      const data = await res.json();
      setReuseCheckResult(data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleFlagEvidence = async (secClaimId) => {
    try {
      const res = await fetch(`${API_BASE}/evidence/flag-reuse/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-User-ID': selectedUser.id
        },
        body: JSON.stringify({
          evidence_id: checkedEvidence.id,
          primary_claim_id: inspectClaim.id,
          secondary_claim_id: secClaimId,
          reviewer_notes: flagNotes
        })
      });
      if (res.ok) {
        alert("Compliance Flag Created Successfully.");
        setReuseCheckResult(null);
        setCheckedEvidence(null);
      } else {
        const errData = await res.json();
        alert(JSON.stringify(errData));
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800">
      <header className="bg-white border-b border-slate-200 py-4 px-6 flex justify-between items-center shadow-sm">
        <h1 className="text-xl font-bold tracking-tight text-indigo-700">Enterprise Compliance Workspace</h1>
        
        <div className="flex items-center gap-4">
          <div className="text-sm">
            <span className="text-slate-500 font-medium font-sans">User Identity:</span>
            <select 
              className="ml-2 border border-slate-300 rounded px-2 py-1 bg-white font-semibold font-sans"
              value={selectedUser ? selectedUser.id : ''}
              onChange={(e) => {
                const u = users.find(x => x.id === e.target.value);
                setSelectedUser(u);
              }}
            >
              {users.map(u => (
                <option key={u.id} value={u.id}>{u.name} [{u.role}]</option>
              ))}
            </select>
          </div>
          {users.length === 0 && (
            <button 
              onClick={seedUsers} 
              className="bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-1.5 rounded text-sm font-semibold transition"
            >
              Quick Seed Users
            </button>
          )}
        </div>
      </header>

      <nav className="bg-slate-100 border-b border-slate-200 flex px-6 py-2 gap-4">
        <button 
          onClick={() => setActiveTab('employee')} 
          className={`px-4 py-2 font-semibold text-sm rounded ${activeTab === 'employee' ? 'bg-indigo-600 text-white' : 'text-slate-600 hover:bg-slate-200'}`}
        >
          Employee Sandbox
        </button>
        <button 
          onClick={() => setActiveTab('reviewer')} 
          className={`px-4 py-2 font-semibold text-sm rounded ${activeTab === 'reviewer' ? 'bg-indigo-600 text-white' : 'text-slate-600 hover:bg-slate-200'}`}
        >
          Finance Review Desk
        </button>
        <button 
          onClick={() => setActiveTab('controller')} 
          className={`px-4 py-2 font-semibold text-sm rounded ${activeTab === 'controller' ? 'bg-indigo-600 text-white' : 'text-slate-600 hover:bg-slate-200'}`}
        >
          Finance Control Operations
        </button>
      </nav>

      <main className="p-6 max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        <div className="lg:col-span-2 space-y-6">
          
          {activeTab === 'employee' && (
            <>
              {selectedUser?.role !== 'EMPLOYEE' ? (
                <div className="bg-amber-50 border border-amber-200 text-amber-800 p-4 rounded text-sm">
                  Select an Employee user from the top dropdown list to create and manage claims.
                </div>
              ) : (
                <div className="bg-white p-6 rounded-lg border border-slate-200 shadow-sm space-y-4">
                  <h2 className="text-lg font-bold text-slate-900">Initiate Corporate Expense Claim</h2>
                  <form onSubmit={handleCreateClaim} className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <label className="block text-xs font-bold uppercase text-slate-500 mb-1">Total Amount ($)</label>
                      <input 
                        type="number" step="0.01" value={amount} onChange={(e) => setAmount(e.target.value)} required 
                        className="w-full border border-slate-300 rounded px-3 py-2 text-sm focus:ring-1 focus:ring-indigo-500" 
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-bold uppercase text-slate-500 mb-1">Purpose Category</label>
                      <input 
                        type="text" value={purpose} onChange={(e) => setPurpose(e.target.value)} required placeholder="e.g. Travel, Meals"
                        className="w-full border border-slate-300 rounded px-3 py-2 text-sm focus:ring-1 focus:ring-indigo-500" 
                      />
                    </div>
                    <div className="md:col-span-3">
                      <label className="block text-xs font-bold uppercase text-slate-500 mb-1">Scope Explanation</label>
                      <textarea 
                        value={desc} onChange={(e) => setDesc(e.target.value)} required placeholder="Business context justification..."
                        className="w-full border border-slate-300 rounded px-3 py-2 text-sm focus:ring-1 focus:ring-indigo-500" 
                      />
                    </div>
                    <button type="submit" className="md:col-span-3 bg-emerald-600 hover:bg-emerald-700 text-white py-2 rounded font-bold text-sm transition">
                      Save Claim Draft
                    </button>
                  </form>
                </div>
              )}

              <div className="bg-white p-6 rounded-lg border border-slate-200 shadow-sm">
                <h2 className="text-lg font-bold text-slate-900 mb-4">Your Created Claims</h2>
                <div className="overflow-x-auto">
                  <table className="min-w-full text-sm">
                    <thead>
                      <tr className="bg-slate-100 text-slate-600 font-semibold uppercase text-xs">
                        <th className="py-2 px-3 text-left">Claim ID</th>
                        <th className="py-2 px-3 text-left">Category</th>
                        <th className="py-2 px-3 text-right">Amount</th>
                        <th className="py-2 px-3 text-center">Status</th>
                        <th className="py-2 px-3 text-center">Actions</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {claims.map(c => (
                        <tr key={c.id} className="hover:bg-slate-50">
                          <td className="py-3 px-3 font-mono text-xs text-indigo-600 cursor-pointer" onClick={() => handleInspectClaim(c)}>
                            {c.id.substring(0, 8)}...
                          </td>
                          <td className="py-3 px-3">{c.purpose}</td>
                          <td className="py-3 px-3 text-right font-semibold">${c.amount}</td>
                          <td className="py-3 px-3 text-center">
                            <span className="inline-block px-2.5 py-0.5 text-xs font-bold rounded-full bg-slate-100 text-slate-700">{c.status}</span>
                          </td>
                          <td className="py-3 px-3 text-center">
                            <button 
                              onClick={() => handleInspectClaim(c)}
                              className="text-indigo-600 hover:underline text-xs font-bold px-2"
                            >
                              Manage
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}

          {activeTab === 'reviewer' && (
            <div className="bg-white p-6 rounded-lg border border-slate-200 shadow-sm">
              <h2 className="text-lg font-bold text-slate-900 mb-2">Review Workspace</h2>
              <p className="text-xs text-slate-500 mb-4 font-sans">Displays claims requiring review (SUBMITTED / RESUBMITTED).</p>
              {selectedUser?.role !== 'REVIEWER' ? (
                <div className="bg-amber-50 border border-amber-200 text-amber-800 p-4 rounded text-sm">
                  Switch the user dropdown role to a REVIEWER to enable decision management on these claims.
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="min-w-full text-sm">
                    <thead>
                      <tr className="bg-slate-100 text-slate-600 font-semibold uppercase text-xs">
                        <th className="py-2 px-3 text-left">ID</th>
                        <th className="py-2 px-3 text-left">Purpose</th>
                        <th className="py-2 px-3 text-right">Amount</th>
                        <th className="py-2 px-3 text-center">Status</th>
                        <th className="py-2 px-3 text-center">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {allClaimsForReview.map(c => (
                        <tr key={c.id} className="hover:bg-slate-50">
                          <td className="py-3 px-3 font-mono text-xs text-indigo-600">{c.id.substring(0,8)}</td>
                          <td className="py-3 px-3">{c.purpose}</td>
                          <td className="py-3 px-3 text-right font-semibold">${c.amount}</td>
                          <td className="py-3 px-3 text-center">
                            <span className="inline-block px-2.5 py-0.5 text-xs font-bold rounded-full bg-indigo-50 text-indigo-700">{c.status}</span>
                          </td>
                          <td className="py-3 px-3 text-center">
                            <button 
                              onClick={() => handleInspectClaim(c)}
                              className="bg-indigo-600 hover:bg-indigo-700 text-white text-xs px-3 py-1 rounded font-bold transition animate-pulse"
                            >
                              Inspect
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {activeTab === 'controller' && (
            <div className="bg-white p-6 rounded-lg border border-slate-200 shadow-sm">
              <h2 className="text-lg font-bold text-slate-900 mb-4 font-sans">Controller Ledger Management</h2>
              {selectedUser?.role !== 'CONTROLLER' ? (
                <div className="bg-amber-50 border border-amber-200 text-amber-800 p-4 rounded text-sm">
                  Select a CONTROLLER user to access finalization and financial ledger adjustment features.
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="min-w-full text-sm">
                    <thead>
                      <tr className="bg-slate-100 text-slate-600 font-semibold uppercase text-xs">
                        <th className="py-2 px-3 text-left">ID</th>
                        <th className="py-2 px-3 text-left">Category</th>
                        <th className="py-2 px-3 text-right">Amount</th>
                        <th className="py-2 px-3 text-center">Status</th>
                        <th className="py-2 px-3 text-center">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {claims.map(c => (
                        <tr key={c.id} className="hover:bg-slate-50">
                          <td className="py-3 px-3 font-mono text-xs text-indigo-600">{c.id.substring(0,8)}...</td>
                          <td className="py-3 px-3">{c.purpose}</td>
                          <td className="py-3 px-3 text-right font-semibold">${c.amount}</td>
                          <td className="py-3 px-3 text-center">
                            <span className={`inline-block px-2.5 py-0.5 text-xs font-bold rounded-full ${c.status === 'FINALIZED' ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-100 text-slate-700'}`}>{c.status}</span>
                          </td>
                          <td className="py-3 px-3 text-center">
                            <button 
                              onClick={() => handleInspectClaim(c)}
                              className="bg-slate-700 hover:bg-slate-800 text-white text-xs px-3 py-1 rounded font-bold transition"
                            >
                              Audit / Finalize
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

        </div>

        <div className="lg:col-span-1 space-y-6">
          {inspectClaim ? (
            <div className="bg-white p-6 rounded-lg border border-slate-200 shadow-md space-y-6">
              
              <div className="border-b border-slate-100 pb-4">
                <div className="flex justify-between items-start">
                  <span className="text-xs font-bold uppercase text-slate-400">Claim Details</span>
                  <button onClick={() => setInspectClaim(null)} className="text-slate-400 hover:text-slate-600 font-bold text-sm">✕</button>
                </div>
                <h3 className="text-md font-mono text-indigo-600 font-bold mt-1">{inspectClaim.id}</h3>
                <div className="grid grid-cols-2 gap-2 mt-3 text-sm">
                  <div>
                    <p className="text-xs text-slate-400 uppercase font-semibold">Purpose</p>
                    <p className="font-semibold text-slate-700">{inspectClaim.purpose}</p>
                  </div>
                  <div>
                    <p className="text-xs text-slate-400 uppercase font-semibold">Amount</p>
                    <p className="font-bold text-indigo-700 text-lg">${inspectClaim.amount}</p>
                  </div>
                </div>
                <p className="text-xs text-slate-500 mt-2 bg-slate-50 p-2 rounded italic">"{inspectClaim.description}"</p>
                <div className="mt-2 flex items-center justify-between">
                  <span className="text-xs text-slate-500 font-medium">Record Version: {inspectClaim.version}</span>
                  <span className="inline-block px-2.5 py-0.5 text-xs font-bold rounded bg-indigo-100 text-indigo-800 uppercase">{inspectClaim.status}</span>
                </div>
              </div>

              <div className="space-y-3">
                <h4 className="text-xs font-bold uppercase text-slate-500 tracking-wider">Evidence Attachments</h4>
                
                {evidenceList.length === 0 ? (
                  <p className="text-xs text-slate-400 italic">No evidence attached yet.</p>
                ) : (
                  <ul className="space-y-2">
                    {evidenceList.map(ev => (
                      <li key={ev.id} className="bg-slate-50 border border-slate-200 p-2.5 rounded text-xs flex flex-col gap-2">
                        <div className="flex justify-between items-center">
                          <div className="space-y-1">
                            <p className="font-semibold text-slate-700 truncate w-32">{ev.file_name.split('/').pop()}</p>
                            <p className="text-[9px] text-slate-400 font-mono truncate w-36">SHA: {ev.content_hash.substring(0, 16)}...</p>
                          </div>
                          <div className="flex items-center gap-1.5">
                            {selectedUser?.role === 'REVIEWER' && (
                              <button 
                                onClick={() => handleCheckEvidenceReuse(ev)}
                                className="text-indigo-600 hover:text-indigo-800 font-bold text-[10px]"
                              >
                                Check Reuse
                              </button>
                            )}
                            {selectedUser?.role === 'EMPLOYEE' && (inspectClaim.status === 'DRAFT' || inspectClaim.status === 'CHANGES_REQUESTED') && (
                              <button 
                                onClick={() => handleDeleteEvidence(ev.id)}
                                className="text-red-500 hover:text-red-700 hover:underline font-bold text-[10px]"
                              >
                                Remove
                              </button>
                            )}
                          </div>
                        </div>

                        {checkedEvidence?.id === ev.id && reuseCheckResult && (
                          <div className="bg-slate-100 p-2 rounded border border-indigo-100 text-[10px] space-y-1.5 mt-1">
                            <p className="font-bold text-slate-700">Audit Reuse Result:</p>
                            {reuseCheckResult.flagged ? (
                              <div className="space-y-1">
                                <p className="text-red-600 font-bold font-mono">⚠️ This evidence is used in other claims!</p>
                                <ul className="list-disc pl-3 text-[9px] text-slate-500 font-mono">
                                  {reuseCheckResult.other_claims.map(cid => (
                                    <li key={cid}>Claim ID: {cid.substring(0, 8)}...</li>
                                  ))}
                                </ul>
                                <div className="pt-1.5 space-y-1">
                                  <input 
                                    type="text" placeholder="Add compliance flag remarks..." value={flagNotes} onChange={(e) => setFlagNotes(e.target.value)}
                                    className="w-full border border-slate-300 rounded p-1 text-[10px]" 
                                  />
                                  <button 
                                    onClick={() => handleFlagEvidence(reuseCheckResult.other_claims[0])}
                                    className="w-full bg-red-600 text-white font-bold py-1 rounded text-[9px]"
                                  >
                                    Create Fraud Flag
                                  </button>
                                </div>
                              </div>
                            ) : (
                              <p className="text-emerald-600 font-bold">✓ This document has not been used in other claims.</p>
                            )}
                          </div>
                        )}
                      </li>
                    ))}
                  </ul>
                )}

                {selectedUser?.role === 'EMPLOYEE' && (inspectClaim.status === 'DRAFT' || inspectClaim.status === 'CHANGES_REQUESTED') && (
                  <form onSubmit={handleFileUpload} className="pt-2 border-t border-slate-100 space-y-2">
                    <input 
                      type="file" onChange={(e) => setFileToUpload(e.target.files[0])} required
                      className="w-full text-xs text-slate-500 file:mr-2 file:py-1 file:px-2 file:rounded file:border-0 file:text-xs file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100" 
                    />
                    <button type="submit" className="w-full bg-slate-800 text-white py-1 rounded text-xs font-semibold hover:bg-slate-900 transition">
                      Upload Document
                    </button>
                  </form>
                )}
              </div>

              {selectedUser?.role === 'EMPLOYEE' && (inspectClaim.status === 'DRAFT' || inspectClaim.status === 'CHANGES_REQUESTED') && (
                <div className="pt-4 border-t border-slate-100">
                  <button 
                    onClick={() => handleSubmitClaim(inspectClaim.id)}
                    className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2 rounded text-sm transition"
                  >
                    Submit for Compliance Review
                  </button>
                </div>
              )}

              {selectedUser?.role === 'REVIEWER' && (inspectClaim.status === 'SUBMITTED' || inspectClaim.status === 'RESUBMITTED') && (
                <div className="pt-4 border-t border-slate-100 space-y-3">
                  <label className="block text-xs font-bold uppercase text-slate-500">Remarks / Status Context</label>
                  <textarea 
                    value={remarks} onChange={(e) => setRemarks(e.target.value)} required placeholder="Required explanation notes..."
                    className="w-full border border-slate-300 rounded p-2 text-xs font-sans" 
                  />
                  <div className="grid grid-cols-3 gap-2">
                    <button onClick={() => handleReviewDecision('APPROVED')} className="bg-emerald-600 text-white text-xs font-bold py-1.5 rounded hover:bg-emerald-700 transition">
                      Approve
                    </button>
                    <button onClick={() => handleReviewDecision('CHANGES_REQUESTED')} className="bg-amber-600 text-white text-xs font-bold py-1.5 rounded hover:bg-amber-700 transition">
                      Revision
                    </button>
                    <button onClick={() => handleReviewDecision('REJECTED')} className="bg-red-600 text-white text-xs font-bold py-1.5 rounded hover:bg-red-700 transition">
                      Reject
                    </button>
                  </div>
                </div>
              )}

              {selectedUser?.role === 'CONTROLLER' && (
                <div className="pt-4 border-t border-slate-100 space-y-4">
                  {inspectClaim.status === 'APPROVED' && (
                    <button 
                      onClick={handleFinalize}
                      className="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-2 rounded text-sm transition"
                    >
                      Finalize / Lock Claim Ledger
                    </button>
                  )}

                  {inspectClaim.status === 'FINALIZED' && (
                    <div className="space-y-2 p-3 bg-indigo-50 border border-indigo-100 rounded">
                      <h4 className="text-xs font-bold text-indigo-900 font-sans">Post-Finalization Adjustments</h4>
                      <div>
                        <label className="block text-[10px] uppercase font-bold text-indigo-700">Adjusted Amount ($)</label>
                        <input 
                          type="number" step="0.01" value={adjustmentAmount} onChange={(e) => setAdjustmentAmount(e.target.value)}
                          className="w-full bg-white border border-slate-300 rounded px-2 py-1 text-xs mt-0.5" 
                        />
                      </div>
                      <div>
                        <label className="block text-[10px] uppercase font-bold text-indigo-700">Adjustment Justification</label>
                        <input 
                          type="text" value={adjustmentReason} onChange={(e) => setAdjustmentReason(e.target.value)}
                          className="w-full bg-white border border-slate-300 rounded px-2 py-1 text-xs mt-0.5" 
                        />
                      </div>
                      <button onClick={handleAdjust} className="w-full bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold py-1.5 rounded transition">
                        Submit Adjustment
                      </button>
                    </div>
                  )}
                </div>
              )}

              <div className="pt-4 border-t border-slate-100">
                <h4 className="text-xs font-bold uppercase text-slate-500 tracking-wider mb-2 font-sans">Audit History Logs</h4>
                <div className="space-y-2 max-h-36 overflow-y-auto">
                  {statusHistory.map(h => (
                    <div key={h.id} className="text-[10px] bg-slate-50 p-2 rounded">
                      <span className="font-semibold">{h.old_status || 'DRAFT'} ➔ {h.new_status}</span>
                      <p className="text-slate-400">By {h.changed_by_name} at {new Date(h.changed_at).toLocaleString()}</p>
                      {h.reason && <p className="text-slate-500 italic mt-0.5">"{h.reason}"</p>}
                    </div>
                  ))}
                </div>
              </div>

              <div className="pt-4 border-t border-slate-100">
                <h4 className="text-xs font-bold uppercase text-slate-500 tracking-wider mb-2 font-sans">Immutable Database Logs</h4>
                <div className="space-y-2 max-h-36 overflow-y-auto">
                  {claimLogs.map(log => (
                    <div key={log.id} className="text-[9px] bg-slate-100 border-l-2 border-slate-500 p-1.5 rounded leading-tight font-mono">
                      <div className="font-bold uppercase text-slate-700">{log.action}</div>
                      <div className="text-slate-500">Actor: {log.actor_name}</div>
                      {log.old_value && <div className="text-red-600">Old: {JSON.stringify(log.old_value)}</div>}
                      {log.new_value && <div className="text-emerald-700">New: {JSON.stringify(log.new_value)}</div>}
                    </div>
                  ))}
                </div>
              </div>

            </div>
          ) : (
            <div className="bg-slate-100 p-6 rounded-lg text-center text-slate-400 border border-dashed border-slate-300 font-sans">
              Select a claim ID in the tables to inspect details, manage files, trace audit logs, and trigger decisions.
            </div>
          )}
        </div>

      </main>
    </div>
  );
}