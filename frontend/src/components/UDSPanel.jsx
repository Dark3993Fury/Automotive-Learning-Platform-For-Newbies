import React, { useState } from 'react';
import { Terminal, Send, Lock, Unlock, RefreshCw, Download, FileText } from 'lucide-react';

function UDSPanel({ udsState = {}, onRequest }) {
    const [selectedService, setSelectedService] = useState(null);
    const [requestLog, setRequestLog] = useState([]);
    const [customData, setCustomData] = useState('');

    const services = [
        {
            id: 'session_control', sid: '0x10', name: 'Session Control', subFunctions: [
                { value: 0x01, name: 'Default Session' },
                { value: 0x02, name: 'Programming Session' },
                { value: 0x03, name: 'Extended Session' }
            ]
        },
        {
            id: 'ecu_reset', sid: '0x11', name: 'ECU Reset', subFunctions: [
                { value: 0x01, name: 'Hard Reset' },
                { value: 0x02, name: 'Key Off/On' },
                { value: 0x03, name: 'Soft Reset' }
            ]
        },
        {
            id: 'security_access', sid: '0x27', name: 'Security Access', subFunctions: [
                { value: 0x01, name: 'Request Seed (Level 1)' },
                { value: 0x03, name: 'Request Seed (Level 2)' }
            ]
        },
        {
            id: 'read_did', sid: '0x22', name: 'Read DID', dids: [
                { value: [0xF1, 0x86], name: 'Active Session' },
                { value: [0xF1, 0x87], name: 'ECU Manufacturer' },
                { value: [0xF1, 0x90], name: 'VIN' },
                { value: [0xF1, 0x88], name: 'SW Version' }
            ]
        },
        { id: 'tester_present', sid: '0x3E', name: 'Tester Present' },
        { id: 'request_download', sid: '0x34', name: 'Request Download' },
        { id: 'transfer_data', sid: '0x36', name: 'Transfer Data' },
        { id: 'transfer_exit', sid: '0x37', name: 'Transfer Exit' }
    ];

    const handleServiceClick = (service) => {
        setSelectedService(service);
    };

    const sendRequest = (service, data = []) => {
        onRequest(service, data);
        setRequestLog(prev => [...prev, {
            time: new Date().toLocaleTimeString(),
            service,
            data,
            direction: 'tx'
        }]);
    };

    return (
        <div style={{
            display: 'flex',
            flexDirection: 'column',
            height: '100%',
            background: 'var(--bg-primary)',
            padding: '1rem',
            overflowY: 'auto'
        }}>
            {/* Header */}
            <div style={{
                display: 'flex',
                alignItems: 'center',
                gap: '1rem',
                marginBottom: '1rem',
                paddingBottom: '1rem',
                borderBottom: '1px solid var(--border-color)'
            }}>
                <Terminal size={24} color="var(--uds-color)" />
                <div>
                    <h2 style={{ fontSize: '1.25rem', fontWeight: 600 }}>UDS Diagnostics</h2>
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                        ISO 14229 - Unified Diagnostic Services
                    </p>
                </div>
            </div>

            {/* Current Session Info */}
            <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(3, 1fr)',
                gap: '1rem',
                marginBottom: '1.5rem'
            }}>
                <InfoCard
                    label="Session"
                    value={udsState.current_session || 'DEFAULT'}
                    icon={<Terminal size={16} />}
                />
                <InfoCard
                    label="Security"
                    value={udsState.security_unlocked ? 'Unlocked' : 'Locked'}
                    icon={udsState.security_unlocked ? <Unlock size={16} /> : <Lock size={16} />}
                    color={udsState.security_unlocked ? 'var(--accent-green)' : 'var(--accent-red)'}
                />
                <InfoCard
                    label="Download"
                    value={udsState.download_active ? 'Active' : 'Inactive'}
                    icon={<Download size={16} />}
                    color={udsState.download_active ? 'var(--accent-blue)' : 'var(--text-muted)'}
                />
            </div>

            {/* Service Buttons */}
            <div style={{ marginBottom: '1.5rem' }}>
                <h3 style={{
                    fontSize: '0.8rem',
                    color: 'var(--text-muted)',
                    marginBottom: '0.75rem',
                    textTransform: 'uppercase',
                    letterSpacing: '0.5px'
                }}>
                    UDS Services
                </h3>
                <div className="uds-services">
                    {services.map(service => (
                        <button
                            key={service.id}
                            className="uds-btn"
                            onClick={() => handleServiceClick(service)}
                            style={{
                                borderColor: selectedService?.id === service.id ? 'var(--uds-color)' : undefined
                            }}
                        >
                            <span className="uds-btn-code">{service.sid}</span>
                            <span className="uds-btn-name">{service.name}</span>
                        </button>
                    ))}
                </div>
            </div>

            {/* Service Detail Panel */}
            {selectedService && (
                <div style={{
                    background: 'var(--bg-card)',
                    borderRadius: '12px',
                    padding: '1rem',
                    marginBottom: '1rem',
                    border: '1px solid var(--border-color)'
                }}>
                    <div style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        marginBottom: '1rem'
                    }}>
                        <h4 style={{ fontWeight: 600 }}>
                            {selectedService.name} ({selectedService.sid})
                        </h4>
                        <button
                            className="btn btn-secondary"
                            onClick={() => setSelectedService(null)}
                            style={{ padding: '0.25rem 0.5rem', fontSize: '0.75rem' }}
                        >
                            Close
                        </button>
                    </div>

                    {/* Sub-functions */}
                    {selectedService.subFunctions && (
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                            {selectedService.subFunctions.map(sf => (
                                <button
                                    key={sf.value}
                                    className="btn btn-primary"
                                    onClick={() => sendRequest(selectedService.id, [sf.value])}
                                    style={{ fontSize: '0.8rem' }}
                                >
                                    <Send size={14} />
                                    0x{sf.value.toString(16).toUpperCase().padStart(2, '0')} - {sf.name}
                                </button>
                            ))}
                        </div>
                    )}

                    {/* DIDs */}
                    {selectedService.dids && (
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                            {selectedService.dids.map(did => (
                                <button
                                    key={did.name}
                                    className="btn btn-primary"
                                    onClick={() => sendRequest(selectedService.id, did.value)}
                                    style={{ fontSize: '0.8rem' }}
                                >
                                    <FileText size={14} />
                                    {did.name}
                                </button>
                            ))}
                        </div>
                    )}

                    {/* Simple services */}
                    {!selectedService.subFunctions && !selectedService.dids && (
                        <button
                            className="btn btn-primary"
                            onClick={() => sendRequest(selectedService.id, [])}
                        >
                            <Send size={14} />
                            Send {selectedService.name}
                        </button>
                    )}
                </div>
            )}

            {/* Quick Actions for Software Download */}
            <div style={{
                background: 'var(--bg-card)',
                borderRadius: '12px',
                padding: '1rem',
                marginBottom: '1rem',
                border: '1px solid var(--border-color)'
            }}>
                <h4 style={{
                    fontWeight: 600,
                    marginBottom: '1rem',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem'
                }}>
                    <Download size={16} color="var(--accent-blue)" />
                    Software Download Sequence
                </h4>
                <p style={{
                    fontSize: '0.8rem',
                    color: 'var(--text-muted)',
                    marginBottom: '1rem'
                }}>
                    Execute the complete UDS software download sequence step by step:
                </p>
                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                    <button
                        className="btn btn-secondary"
                        onClick={() => sendRequest('session_control', [0x02])}
                    >
                        1. Programming Session
                    </button>
                    <button
                        className="btn btn-secondary"
                        onClick={() => sendRequest('security_access', [0x01])}
                    >
                        2. Request Seed
                    </button>
                    <button
                        className="btn btn-secondary"
                        onClick={() => sendRequest('request_download', [0x00, 0x44, 0x00, 0x10, 0x00, 0x00, 0x00, 0x10, 0x00])}
                    >
                        3. Request Download
                    </button>
                    <button
                        className="btn btn-secondary"
                        onClick={() => sendRequest('transfer_data', [0x01, 0xAA, 0xBB, 0xCC, 0xDD])}
                    >
                        4. Transfer Data
                    </button>
                    <button
                        className="btn btn-secondary"
                        onClick={() => sendRequest('transfer_exit', [])}
                    >
                        5. Transfer Exit
                    </button>
                    <button
                        className="btn btn-secondary"
                        onClick={() => sendRequest('ecu_reset', [0x01])}
                    >
                        6. ECU Reset
                    </button>
                </div>
            </div>

            {/* Learning Info */}
            <div style={{
                background: 'rgba(88, 166, 255, 0.1)',
                borderRadius: '8px',
                padding: '1rem',
                border: '1px solid rgba(88, 166, 255, 0.3)',
                marginTop: 'auto'
            }}>
                <h5 style={{
                    color: 'var(--accent-blue)',
                    marginBottom: '0.5rem',
                    fontWeight: 600
                }}>
                    💡 Learning Tip
                </h5>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                    UDS (ISO 14229) is the standard diagnostic protocol for vehicle ECUs.
                    Positive responses add 0x40 to the service ID (e.g., 0x10 → 0x50).
                    Negative responses use 0x7F followed by the service ID and a Negative Response Code (NRC).
                </p>
            </div>
        </div>
    );
}

function InfoCard({ label, value, icon, color = 'var(--text-primary)' }) {
    return (
        <div style={{
            background: 'var(--bg-card)',
            borderRadius: '8px',
            padding: '1rem',
            border: '1px solid var(--border-subtle)'
        }}>
            <div style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                marginBottom: '0.5rem',
                color: 'var(--text-muted)'
            }}>
                {icon}
                <span style={{ fontSize: '0.75rem', textTransform: 'uppercase' }}>{label}</span>
            </div>
            <div style={{
                fontSize: '1rem',
                fontWeight: 600,
                color,
                fontFamily: 'var(--font-mono)'
            }}>
                {value}
            </div>
        </div>
    );
}

export default UDSPanel;
