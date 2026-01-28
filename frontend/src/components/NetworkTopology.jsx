import React from 'react';

function NetworkTopology({ ecus = {}, connected }) {
    const engineState = ecus?.engine?.state || 'off';
    const bcmState = ecus?.bcm?.state || 'off';
    const gatewayState = ecus?.gateway?.state || 'off';

    return (
        <div style={{
            flex: 1,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            background: 'linear-gradient(180deg, #0d1117 0%, #161b22 100%)',
            padding: '2rem',
            position: 'relative'
        }}>
            {/* Title */}
            <h2 style={{
                position: 'absolute',
                top: '1.5rem',
                left: '1.5rem',
                fontSize: '1.25rem',
                fontWeight: 600,
                color: 'var(--text-primary)'
            }}>
                Vehicle Network Topology
            </h2>

            {/* Legend */}
            <div style={{
                position: 'absolute',
                top: '1.5rem',
                right: '1.5rem',
                display: 'flex',
                gap: '1rem'
            }}>
                <LegendItem color="var(--can-color)" label="CAN Bus" />
                <LegendItem color="var(--lin-color)" label="LIN Bus" />
                <LegendItem color="var(--eth-color)" label="Ethernet" />
            </div>

            {/* Network Diagram */}
            <svg viewBox="0 0 800 400" width="100%" height="100%" style={{ maxWidth: '800px', maxHeight: '400px' }}>
                {/* CAN Bus Line */}
                <line x1="100" y1="200" x2="700" y2="200"
                    stroke="var(--can-color)" strokeWidth="4"
                    strokeLinecap="round"
                    style={{ filter: 'drop-shadow(0 0 8px var(--can-color))' }}
                />
                <text x="400" y="220" textAnchor="middle" fill="var(--can-color)" fontSize="12" fontWeight="600">
                    CAN Bus (500 kbps)
                </text>

                {/* LIN Bus Line */}
                <line x1="350" y1="280" x2="550" y2="280"
                    stroke="var(--lin-color)" strokeWidth="3"
                    strokeLinecap="round"
                    style={{ filter: 'drop-shadow(0 0 6px var(--lin-color))' }}
                />
                <text x="450" y="300" textAnchor="middle" fill="var(--lin-color)" fontSize="10" fontWeight="600">
                    LIN Bus (19.2 kbps)
                </text>

                {/* Ethernet Line */}
                <line x1="200" y1="80" x2="400" y2="80"
                    stroke="var(--eth-color)" strokeWidth="4"
                    strokeLinecap="round"
                    strokeDasharray="8 4"
                    style={{ filter: 'drop-shadow(0 0 8px var(--eth-color))' }}
                />
                <text x="300" y="65" textAnchor="middle" fill="var(--eth-color)" fontSize="12" fontWeight="600">
                    Ethernet/DoIP (100 Mbps)
                </text>

                {/* ECU: Engine */}
                <g transform="translate(150, 120)">
                    <rect x="-60" y="-40" width="120" height="80" rx="8"
                        fill="var(--bg-card)"
                        stroke={engineState === 'running' ? 'var(--accent-orange)' : 'var(--border-color)'}
                        strokeWidth="2"
                        style={{ filter: engineState === 'running' ? 'drop-shadow(0 0 10px var(--accent-orange))' : 'none' }}
                    />
                    <text x="0" y="-15" textAnchor="middle" fill="var(--text-primary)" fontSize="14" fontWeight="600">
                        Engine ECU
                    </text>
                    <text x="0" y="5" textAnchor="middle" fill="var(--text-muted)" fontSize="10">
                        0x10
                    </text>
                    <text x="0" y="25" textAnchor="middle"
                        fill={engineState === 'running' ? 'var(--accent-green)' : 'var(--text-muted)'}
                        fontSize="10"
                    >
                        {engineState.toUpperCase()}
                    </text>
                    {/* Connection to CAN */}
                    <line x1="0" y1="40" x2="0" y2="80" stroke="var(--can-color)" strokeWidth="2" />
                </g>

                {/* ECU: Gateway */}
                <g transform="translate(400, 120)">
                    <rect x="-70" y="-50" width="140" height="100" rx="8"
                        fill="var(--bg-card)"
                        stroke={gatewayState === 'running' ? 'var(--accent-purple)' : 'var(--border-color)'}
                        strokeWidth="2"
                        style={{ filter: gatewayState === 'running' ? 'drop-shadow(0 0 10px var(--accent-purple))' : 'none' }}
                    />
                    <text x="0" y="-25" textAnchor="middle" fill="var(--text-primary)" fontSize="14" fontWeight="600">
                        Gateway
                    </text>
                    <text x="0" y="-5" textAnchor="middle" fill="var(--text-muted)" fontSize="10">
                        0x01
                    </text>
                    <text x="0" y="15" textAnchor="middle"
                        fill={gatewayState === 'running' ? 'var(--accent-green)' : 'var(--text-muted)'}
                        fontSize="10"
                    >
                        {gatewayState.toUpperCase()}
                    </text>
                    <text x="0" y="35" textAnchor="middle" fill="var(--text-muted)" fontSize="9">
                        CAN ↔ LIN ↔ ETH
                    </text>
                    {/* Connection to CAN */}
                    <line x1="0" y1="50" x2="0" y2="80" stroke="var(--can-color)" strokeWidth="2" />
                    {/* Connection to LIN */}
                    <line x1="0" y1="50" x2="0" y2="130" stroke="var(--lin-color)" strokeWidth="2" />
                    {/* Connection to Ethernet */}
                    <line x1="0" y1="-50" x2="0" y2="-70" stroke="var(--eth-color)" strokeWidth="2" strokeDasharray="4 2" />
                </g>

                {/* ECU: BCM */}
                <g transform="translate(600, 120)">
                    <rect x="-60" y="-40" width="120" height="80" rx="8"
                        fill="var(--bg-card)"
                        stroke={bcmState === 'running' ? 'var(--accent-green)' : 'var(--border-color)'}
                        strokeWidth="2"
                        style={{ filter: bcmState === 'running' ? 'drop-shadow(0 0 10px var(--accent-green))' : 'none' }}
                    />
                    <text x="0" y="-15" textAnchor="middle" fill="var(--text-primary)" fontSize="14" fontWeight="600">
                        Body Control
                    </text>
                    <text x="0" y="5" textAnchor="middle" fill="var(--text-muted)" fontSize="10">
                        0x20
                    </text>
                    <text x="0" y="25" textAnchor="middle"
                        fill={bcmState === 'running' ? 'var(--accent-green)' : 'var(--text-muted)'}
                        fontSize="10"
                    >
                        {bcmState.toUpperCase()}
                    </text>
                    {/* Connection to CAN */}
                    <line x1="0" y1="40" x2="0" y2="80" stroke="var(--can-color)" strokeWidth="2" />
                </g>

                {/* LIN Nodes */}
                <g transform="translate(400, 340)">
                    <rect x="-50" y="-25" width="100" height="50" rx="6"
                        fill="var(--bg-tertiary)"
                        stroke="var(--lin-color)"
                        strokeWidth="1"
                    />
                    <text x="0" y="-5" textAnchor="middle" fill="var(--text-primary)" fontSize="12" fontWeight="500">
                        Rain Sensor
                    </text>
                    <text x="0" y="10" textAnchor="middle" fill="var(--text-muted)" fontSize="9">
                        LIN Slave
                    </text>
                    <line x1="0" y1="-25" x2="0" y2="-60" stroke="var(--lin-color)" strokeWidth="2" />
                </g>

                <g transform="translate(530, 340)">
                    <rect x="-50" y="-25" width="100" height="50" rx="6"
                        fill="var(--bg-tertiary)"
                        stroke="var(--lin-color)"
                        strokeWidth="1"
                    />
                    <text x="0" y="-5" textAnchor="middle" fill="var(--text-primary)" fontSize="12" fontWeight="500">
                        Seat Control
                    </text>
                    <text x="0" y="10" textAnchor="middle" fill="var(--text-muted)" fontSize="9">
                        LIN Slave
                    </text>
                    <line x1="0" y1="-25" x2="0" y2="-60" stroke="var(--lin-color)" strokeWidth="2" />
                </g>

                {/* Diagnostic Tester (Ethernet) */}
                <g transform="translate(200, 40)">
                    <rect x="-55" y="-30" width="110" height="60" rx="6"
                        fill="var(--bg-tertiary)"
                        stroke="var(--eth-color)"
                        strokeWidth="2"
                        strokeDasharray="4 2"
                    />
                    <text x="0" y="-5" textAnchor="middle" fill="var(--text-primary)" fontSize="12" fontWeight="500">
                        Diagnostic
                    </text>
                    <text x="0" y="10" textAnchor="middle" fill="var(--eth-color)" fontSize="10">
                        Tester
                    </text>
                    <line x1="55" y1="0" x2="100" y2="0" stroke="var(--eth-color)" strokeWidth="2" strokeDasharray="4 2" />
                </g>

                {/* Data flow animation indicators */}
                {connected && (
                    <>
                        <circle r="4" fill="var(--can-color)" opacity="0.8">
                            <animate attributeName="cx" values="100;700;100" dur="4s" repeatCount="indefinite" />
                            <animate attributeName="cy" values="200;200;200" dur="4s" repeatCount="indefinite" />
                        </circle>
                        <circle r="3" fill="var(--lin-color)" opacity="0.8">
                            <animate attributeName="cx" values="350;550;350" dur="3s" repeatCount="indefinite" />
                            <animate attributeName="cy" values="280;280;280" dur="3s" repeatCount="indefinite" />
                        </circle>
                    </>
                )}
            </svg>

            {/* Info Panel */}
            <div style={{
                position: 'absolute',
                bottom: '1.5rem',
                left: '1.5rem',
                right: '1.5rem',
                display: 'flex',
                gap: '1rem'
            }}>
                <InfoBox
                    title="CAN Bus"
                    items={['High-speed communication', 'Multi-master architecture', 'Used for critical ECUs']}
                    color="var(--can-color)"
                />
                <InfoBox
                    title="LIN Bus"
                    items={['Single master/multiple slave', 'Low-cost sensor networks', 'Slower, simpler protocol']}
                    color="var(--lin-color)"
                />
                <InfoBox
                    title="Ethernet/DoIP"
                    items={['Diagnostics over IP', 'High bandwidth flashing', 'Modern vehicle diagnostics']}
                    color="var(--eth-color)"
                />
            </div>
        </div>
    );
}

function LegendItem({ color, label }) {
    return (
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <div style={{
                width: '20px',
                height: '4px',
                background: color,
                borderRadius: '2px',
                boxShadow: `0 0 8px ${color}`
            }} />
            <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>{label}</span>
        </div>
    );
}

function InfoBox({ title, items, color }) {
    return (
        <div style={{
            flex: 1,
            background: 'rgba(0,0,0,0.4)',
            borderRadius: '8px',
            padding: '1rem',
            borderLeft: `3px solid ${color}`
        }}>
            <h4 style={{
                color,
                fontSize: '0.85rem',
                fontWeight: 600,
                marginBottom: '0.5rem'
            }}>
                {title}
            </h4>
            <ul style={{
                listStyle: 'none',
                fontSize: '0.75rem',
                color: 'var(--text-muted)',
                lineHeight: 1.6
            }}>
                {items.map((item, i) => (
                    <li key={i}>• {item}</li>
                ))}
            </ul>
        </div>
    );
}

export default NetworkTopology;
