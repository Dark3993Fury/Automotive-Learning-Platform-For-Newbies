import React, { useEffect, useRef } from 'react';

function TruckAnimation({ animation = {}, sensors = {}, connected }) {
    const {
        blinker_on = false,
        left_turn = false,
        right_turn = false,
        hazard = false,
        headlights = 'off',
        wiper_position = 0,
        speed = 0,
        engine_running = false
    } = animation;

    const leftBlinkerOn = (left_turn || hazard) && blinker_on;
    const rightBlinkerOn = (right_turn || hazard) && blinker_on;
    const headlightsOn = headlights !== 'off';
    const highBeam = headlights === 'high';

    // Calculate road animation speed based on vehicle speed
    const roadAnimationDuration = speed > 0 ? Math.max(0.2, 3 / (speed / 20)) : 100;

    return (
        <div className="animation-container">
            {/* Background - Sky gradient */}
            <div style={{
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                bottom: '120px',
                background: 'linear-gradient(180deg, #0f1419 0%, #1a2332 50%, #2d3a4a 100%)'
            }} />

            {/* Stars (subtle) */}
            <div style={{
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                height: '200px',
                background: 'radial-gradient(1px 1px at 20px 30px, rgba(255,255,255,0.3), transparent), radial-gradient(1px 1px at 100px 80px, rgba(255,255,255,0.2), transparent), radial-gradient(1px 1px at 200px 50px, rgba(255,255,255,0.25), transparent), radial-gradient(1px 1px at 300px 100px, rgba(255,255,255,0.2), transparent), radial-gradient(1px 1px at 400px 40px, rgba(255,255,255,0.3), transparent)',
                backgroundSize: '500px 200px'
            }} />

            {/* Headlight beams */}
            {headlightsOn && (
                <div style={{
                    position: 'absolute',
                    left: '55%',
                    bottom: '120px',
                    width: highBeam ? '600px' : '400px',
                    height: highBeam ? '150px' : '100px',
                    background: `linear-gradient(90deg, rgba(255, 247, 200, ${highBeam ? 0.4 : 0.2}), transparent)`,
                    clipPath: 'polygon(0 30%, 100% 0, 100% 100%, 0 70%)',
                    transform: 'translateX(0)',
                    opacity: headlightsOn ? 1 : 0,
                    transition: 'opacity 0.3s, width 0.3s, height 0.3s'
                }} />
            )}

            {/* Road */}
            <div className="road">
                {/* Road surface texture */}
                <div style={{
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    right: 0,
                    bottom: 0,
                    background: '#3a4556',
                    opacity: 0.5
                }} />

                {/* Road lines container */}
                <div style={{
                    position: 'absolute',
                    top: '50%',
                    left: 0,
                    right: 0,
                    height: '8px',
                    overflow: 'hidden'
                }}>
                    <div style={{
                        display: 'flex',
                        gap: '60px',
                        paddingLeft: '60px',
                        animation: speed > 0 ? `roadMove ${roadAnimationDuration}s linear infinite` : 'none'
                    }}>
                        {Array(20).fill(0).map((_, i) => (
                            <div
                                key={i}
                                style={{
                                    width: '50px',
                                    height: '8px',
                                    background: '#f7dc6f',
                                    borderRadius: '2px',
                                    flexShrink: 0
                                }}
                            />
                        ))}
                    </div>
                </div>

                {/* Road edge lines */}
                <div style={{
                    position: 'absolute',
                    top: '10px',
                    left: 0,
                    right: 0,
                    height: '4px',
                    background: 'white'
                }} />
                <div style={{
                    position: 'absolute',
                    bottom: '10px',
                    left: 0,
                    right: 0,
                    height: '4px',
                    background: 'white'
                }} />
            </div>

            {/* Truck Container */}
            <div className="truck-container" style={{ marginBottom: '20px' }}>
                <svg
                    viewBox="0 0 500 200"
                    width="450"
                    height="180"
                    style={{ filter: 'drop-shadow(0 10px 30px rgba(0,0,0,0.5))' }}
                >
                    {/* Truck Body - Trailer */}
                    <rect x="20" y="50" width="200" height="100" rx="5" fill="#34495e" stroke="#2c3e50" strokeWidth="2" />
                    <rect x="25" y="55" width="190" height="90" rx="3" fill="#3d566e" />

                    {/* Trailer Logo/Text */}
                    <text x="120" y="105" textAnchor="middle" fill="#7f8c8d" fontSize="14" fontFamily="Arial" fontWeight="bold">
                        CARGO
                    </text>

                    {/* Truck Cab */}
                    <path
                        d="M220,50 L220,150 L340,150 L360,110 L360,80 L340,50 Z"
                        fill="#2980b9"
                        stroke="#1a5276"
                        strokeWidth="2"
                    />

                    {/* Cab Window */}
                    <path
                        d="M280,60 L280,95 L350,95 L345,60 Z"
                        fill={headlightsOn ? '#4a6785' : '#1a252f'}
                        stroke="#1a5276"
                        strokeWidth="1"
                    />

                    {/* Cab Door */}
                    <rect x="230" y="70" width="45" height="75" rx="3" fill="#2471a3" stroke="#1a5276" strokeWidth="1" />
                    <circle cx="268" cy="110" r="4" fill="#7b7d7d" />

                    {/* Cab Step */}
                    <rect x="235" y="140" width="30" height="10" fill="#1a5276" />

                    {/* Headlights */}
                    <ellipse
                        cx="355" cy="120" rx="8" ry="12"
                        fill={headlightsOn ? (highBeam ? '#fff9c4' : '#fffde7') : '#5d6d7e'}
                        style={{
                            filter: headlightsOn ? `drop-shadow(0 0 ${highBeam ? '15px' : '10px'} rgba(255, 247, 200, ${highBeam ? 0.8 : 0.5}))` : 'none',
                            transition: 'all 0.3s'
                        }}
                    />

                    {/* Front Turn Signal */}
                    <rect
                        x="350" y="100" width="8" height="5" rx="1"
                        fill={rightBlinkerOn ? '#f39c12' : '#7f6000'}
                        style={{
                            filter: rightBlinkerOn ? 'drop-shadow(0 0 8px #f39c12)' : 'none',
                            transition: 'all 0.1s'
                        }}
                    />

                    {/* Rear Turn Signals on Trailer */}
                    <rect
                        x="20" y="120" width="10" height="20" rx="2"
                        fill={leftBlinkerOn ? '#f39c12' : '#7f6000'}
                        style={{
                            filter: leftBlinkerOn ? 'drop-shadow(0 0 10px #f39c12)' : 'none',
                            transition: 'all 0.1s'
                        }}
                    />

                    {/* Tail Lights */}
                    <rect
                        x="20" y="100" width="10" height="15" rx="2"
                        fill={headlightsOn ? '#e74c3c' : '#641e16'}
                        style={{
                            filter: headlightsOn ? 'drop-shadow(0 0 8px #e74c3c)' : 'none'
                        }}
                    />

                    {/* Wheels */}
                    {/* Trailer wheels */}
                    <g>
                        <circle cx="80" cy="155" r="25" fill="#2c3e50" />
                        <circle cx="80" cy="155" r="20" fill="#1a252f" />
                        <circle cx="80" cy="155" r="12" fill="#34495e" />
                        <circle cx="80" cy="155" r="5" fill="#7f8c8d" />
                        {/* Wheel spokes */}
                        {[0, 60, 120, 180, 240, 300].map((angle, i) => (
                            <line
                                key={i}
                                x1="80" y1="155"
                                x2={80 + 18 * Math.cos(angle * Math.PI / 180)}
                                y2={155 + 18 * Math.sin(angle * Math.PI / 180)}
                                stroke="#5d6d7e"
                                strokeWidth="2"
                                style={{
                                    transformOrigin: '80px 155px',
                                    animation: speed > 0 ? `spin ${Math.max(0.1, 2 / (speed / 20))}s linear infinite` : 'none'
                                }}
                            />
                        ))}
                    </g>

                    <g>
                        <circle cx="160" cy="155" r="25" fill="#2c3e50" />
                        <circle cx="160" cy="155" r="20" fill="#1a252f" />
                        <circle cx="160" cy="155" r="12" fill="#34495e" />
                        <circle cx="160" cy="155" r="5" fill="#7f8c8d" />
                    </g>

                    {/* Cab wheel */}
                    <g>
                        <circle cx="300" cy="155" r="28" fill="#2c3e50" />
                        <circle cx="300" cy="155" r="23" fill="#1a252f" />
                        <circle cx="300" cy="155" r="14" fill="#34495e" />
                        <circle cx="300" cy="155" r="6" fill="#7f8c8d" />
                    </g>

                    {/* Exhaust */}
                    <rect x="345" y="130" width="8" height="25" fill="#5d6d7e" rx="2" />
                    {engine_running && (
                        <g>
                            <ellipse
                                cx="349" cy="150"
                                rx="6" ry="3"
                                fill="rgba(180,180,180,0.4)"
                                style={{
                                    animation: 'exhaust 0.5s ease-out infinite'
                                }}
                            />
                        </g>
                    )}

                    {/* Side Mirrors */}
                    <rect x="220" y="55" width="8" height="25" fill="#2c3e50" />
                    <rect x="218" y="52" width="12" height="8" rx="1" fill="#3d566e" />

                    {/* Windshield Wiper */}
                    <g style={{ transformOrigin: '300px 95px', transform: `rotate(${wiper_position - 90}deg)` }}>
                        <line x1="300" y1="95" x2="340" y2="65" stroke="#1a1a1a" strokeWidth="2" />
                        <line x1="300" y1="95" x2="338" y2="67" stroke="#333" strokeWidth="1" />
                    </g>
                </svg>
            </div>

            {/* Speed Display */}
            <div style={{
                position: 'absolute',
                top: '20px',
                right: '20px',
                background: 'rgba(0,0,0,0.6)',
                padding: '1rem 1.5rem',
                borderRadius: '12px',
                backdropFilter: 'blur(10px)',
                border: '1px solid rgba(255,255,255,0.1)'
            }}>
                <div style={{ fontSize: '2.5rem', fontWeight: 700, fontFamily: 'var(--font-mono)', color: 'white' }}>
                    {Math.round(speed)}
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textAlign: 'center' }}>km/h</div>
            </div>

            {/* Engine Status */}
            <div style={{
                position: 'absolute',
                top: '20px',
                left: '20px',
                background: engine_running ? 'rgba(39, 174, 96, 0.2)' : 'rgba(0,0,0,0.6)',
                padding: '0.75rem 1rem',
                borderRadius: '8px',
                border: `1px solid ${engine_running ? 'var(--accent-green)' : 'rgba(255,255,255,0.1)'}`,
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
            }}>
                <div style={{
                    width: '10px',
                    height: '10px',
                    borderRadius: '50%',
                    background: engine_running ? 'var(--accent-green)' : 'var(--accent-red)',
                    boxShadow: engine_running ? '0 0 10px var(--accent-green)' : 'none'
                }} />
                <span style={{
                    fontSize: '0.85rem',
                    fontWeight: 500,
                    color: engine_running ? 'var(--accent-green)' : 'var(--text-muted)'
                }}>
                    {engine_running ? 'ENGINE ON' : 'ENGINE OFF'}
                </span>
            </div>

            {/* Connection indicator */}
            {!connected && (
                <div style={{
                    position: 'absolute',
                    top: '50%',
                    left: '50%',
                    transform: 'translate(-50%, -50%)',
                    background: 'rgba(0,0,0,0.8)',
                    padding: '2rem 3rem',
                    borderRadius: '12px',
                    textAlign: 'center',
                    border: '1px solid var(--accent-red)'
                }}>
                    <div style={{ color: 'var(--accent-red)', fontSize: '1.2rem', fontWeight: 600 }}>
                        Connecting to Backend...
                    </div>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginTop: '0.5rem' }}>
                        Make sure the Python backend is running on port 8000
                    </div>
                </div>
            )}

            {/* CSS Keyframes */}
            <style>
                {`
          @keyframes roadMove {
            from { transform: translateX(0); }
            to { transform: translateX(-110px); }
          }
          @keyframes spin {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
          }
          @keyframes exhaust {
            0% { opacity: 0.6; transform: translateX(0) scale(1); }
            100% { opacity: 0; transform: translateX(20px) scale(2); }
          }
        `}
            </style>
        </div>
    );
}

export default TruckAnimation;
