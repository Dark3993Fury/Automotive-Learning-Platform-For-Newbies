import React, { useState, useRef, useEffect } from 'react';
import { Filter, Trash2, Download, Pause, Play } from 'lucide-react';

function MessageConsole({ messages = [] }) {
    const [filter, setFilter] = useState({ can: true, lin: true, doip: true });
    const [paused, setPaused] = useState(false);
    const [selectedMessage, setSelectedMessage] = useState(null);
    const consoleRef = useRef(null);
    const [autoScroll, setAutoScroll] = useState(true);

    // Auto-scroll to bottom
    useEffect(() => {
        if (autoScroll && !paused && consoleRef.current) {
            consoleRef.current.scrollTop = consoleRef.current.scrollHeight;
        }
    }, [messages, autoScroll, paused]);

    // Filter messages
    const filteredMessages = paused
        ? messages.slice(0, 50)  // Keep recent messages when paused
        : messages.filter(msg => {
            const type = (msg.type || '').toLowerCase();
            if (type === 'can') return filter.can;
            if (type === 'lin') return filter.lin;
            if (type === 'doip' || type === 'eth') return filter.doip;
            return true;
        });

    const toggleFilter = (type) => {
        setFilter(prev => ({ ...prev, [type]: !prev[type] }));
    };

    // Format timestamp
    const formatTime = (timestamp) => {
        if (!timestamp) return '--:--:--';
        const date = new Date(timestamp * 1000);
        return date.toLocaleTimeString('en-US', {
            hour12: false,
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit',
            fractionalSecondDigits: 3
        });
    };

    return (
        <>
            {/* Console Header */}
            <div className="console-header">
                <div className="console-tabs">
                    <button className="console-tab active">Message Trace</button>
                    <button className="console-tab">Bit View</button>
                    <button className="console-tab">Statistics</button>
                </div>

                <div className="console-filters">
                    <button
                        className={`filter-badge can ${!filter.can ? 'inactive' : ''}`}
                        onClick={() => toggleFilter('can')}
                    >
                        CAN
                    </button>
                    <button
                        className={`filter-badge lin ${!filter.lin ? 'inactive' : ''}`}
                        onClick={() => toggleFilter('lin')}
                    >
                        LIN
                    </button>
                    <button
                        className={`filter-badge doip ${!filter.doip ? 'inactive' : ''}`}
                        onClick={() => toggleFilter('doip')}
                    >
                        DoIP
                    </button>

                    <div style={{ width: '1px', height: '20px', background: 'var(--border-color)', margin: '0 0.5rem' }} />

                    <button
                        className="btn btn-secondary btn-icon"
                        onClick={() => setPaused(!paused)}
                        title={paused ? 'Resume' : 'Pause'}
                    >
                        {paused ? <Play size={14} /> : <Pause size={14} />}
                    </button>

                    <button
                        className="btn btn-secondary btn-icon"
                        title="Clear Log"
                    >
                        <Trash2 size={14} />
                    </button>
                </div>
            </div>

            {/* Console Body */}
            <div className="console-body" ref={consoleRef}>
                <table className="console-table">
                    <thead>
                        <tr>
                            <th style={{ width: '100px' }}>Time</th>
                            <th style={{ width: '60px' }}>Type</th>
                            <th style={{ width: '70px' }}>Channel</th>
                            <th style={{ width: '80px' }}>ID</th>
                            <th style={{ width: '40px' }}>DLC</th>
                            <th>Data</th>
                        </tr>
                    </thead>
                    <tbody>
                        {filteredMessages.slice(-100).map((msg, index) => (
                            <tr
                                key={`${msg.timestamp}-${index}`}
                                onClick={() => setSelectedMessage(msg)}
                                style={{ cursor: 'pointer' }}
                            >
                                <td style={{ color: 'var(--text-muted)' }}>
                                    {formatTime(msg.timestamp)}
                                </td>
                                <td>
                                    <span className={`msg-type ${(msg.type || '').toLowerCase()}`}>
                                        {msg.type || 'UNK'}
                                    </span>
                                </td>
                                <td style={{ color: 'var(--text-secondary)' }}>
                                    {msg.channel || '--'}
                                </td>
                                <td style={{ color: 'var(--accent-cyan)', fontWeight: 500 }}>
                                    {msg.id || msg.id_decimal || '--'}
                                </td>
                                <td style={{ color: 'var(--text-muted)' }}>
                                    {msg.dlc || msg.length || (msg.data_bytes?.length) || '--'}
                                </td>
                                <td>
                                    <div className="data-bytes">
                                        {(msg.data_bytes || []).slice(0, 8).map((byte, i) => (
                                            <span key={i} className="data-byte">{byte}</span>
                                        ))}
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>

                {filteredMessages.length === 0 && (
                    <div style={{
                        padding: '2rem',
                        textAlign: 'center',
                        color: 'var(--text-muted)'
                    }}>
                        No messages to display. Start the vehicle to see communication.
                    </div>
                )}
            </div>

            {/* Bit View Panel (shows when message selected) */}
            {selectedMessage && selectedMessage.bits && (
                <div style={{
                    padding: '1rem',
                    background: 'var(--bg-tertiary)',
                    borderTop: '1px solid var(--border-color)'
                }}>
                    <div style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        marginBottom: '0.75rem'
                    }}>
                        <span style={{
                            fontSize: '0.8rem',
                            fontWeight: 600,
                            color: 'var(--text-secondary)'
                        }}>
                            Frame Bit Analysis - ID: {selectedMessage.id}
                        </span>
                        <button
                            className="btn btn-secondary"
                            onClick={() => setSelectedMessage(null)}
                            style={{ padding: '0.25rem 0.5rem', fontSize: '0.75rem' }}
                        >
                            Close
                        </button>
                    </div>

                    <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                        <BitField label="SOF" bits={selectedMessage.bits.sof} color="var(--accent-purple)" />
                        <BitField label="Arbitration" bits={selectedMessage.bits.arbitration?.slice(0, 11)} color="var(--accent-blue)" />
                        <BitField label="Control" bits={selectedMessage.bits.control} color="var(--accent-green)" />
                        <BitField label="Data" bits={selectedMessage.bits.data?.slice(0, 32)} color="var(--accent-cyan)" />
                        <BitField label="EOF" bits={selectedMessage.bits.eof} color="var(--accent-orange)" />
                    </div>
                </div>
            )}
        </>
    );
}

function BitField({ label, bits, color }) {
    if (!bits) return null;

    return (
        <div>
            <div style={{
                fontSize: '0.65rem',
                color: color,
                marginBottom: '0.25rem',
                fontWeight: 600
            }}>
                {label}
            </div>
            <div className="bit-display">
                {bits.split('').map((bit, i) => (
                    <span key={i} className={`bit ${bit === '1' ? 'one' : 'zero'}`}>
                        {bit}
                    </span>
                ))}
            </div>
        </div>
    );
}

export default MessageConsole;
