import React from 'react';
import { Cpu, Gauge, Thermometer, Fuel, Zap } from 'lucide-react';

function ECUPanel({ ecus, sensors, actuators }) {
    const engineECU = ecus?.engine || {};
    const bcm = ecus?.bcm || {};
    const gateway = ecus?.gateway || {};

    return (
        <>
            {/* Gauges */}
            <div className="panel-section">
                <div className="panel-header">
                    <span className="panel-title">Instruments</span>
                </div>
                <div className="panel-content">
                    <div className="gauge-container">
                        {/* Speed Gauge */}
                        <div className="gauge">
                            <div
                                className="gauge-circle"
                                style={{ '--value': Math.min(100, (sensors?.speed?.reading?.value || 0) / 2.5) }}
                            >
                                <div className="gauge-inner">
                                    <span className="gauge-value">{Math.round(sensors?.speed?.reading?.value || 0)}</span>
                                    <span className="gauge-unit">km/h</span>
                                </div>
                            </div>
                            <span className="gauge-label">Speed</span>
                        </div>

                        {/* RPM Gauge */}
                        <div className="gauge">
                            <div
                                className="gauge-circle"
                                style={{
                                    '--value': Math.min(100, (engineECU?.signals?.rpm?.value || 0) / 80),
                                    background: `conic-gradient(var(--accent-orange) ${Math.min(100, (engineECU?.signals?.rpm?.value || 0) / 80)}%, var(--bg-tertiary) 0)`
                                }}
                            >
                                <div className="gauge-inner">
                                    <span className="gauge-value">{Math.round((engineECU?.signals?.rpm?.value || 0) / 100)}</span>
                                    <span className="gauge-unit">x100</span>
                                </div>
                            </div>
                            <span className="gauge-label">RPM</span>
                        </div>

                        {/* Fuel Gauge */}
                        <div className="gauge">
                            <div
                                className="gauge-circle"
                                style={{
                                    '--value': sensors?.fuel?.percentage || 0,
                                    background: `conic-gradient(var(--accent-green) ${sensors?.fuel?.percentage || 0}%, var(--bg-tertiary) 0)`
                                }}
                            >
                                <div className="gauge-inner">
                                    <span className="gauge-value">{Math.round(sensors?.fuel?.percentage || 0)}</span>
                                    <span className="gauge-unit">%</span>
                                </div>
                            </div>
                            <span className="gauge-label">Fuel</span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Engine ECU */}
            <div className="panel-section">
                <div className="panel-header">
                    <span className="panel-title">ECU Status</span>
                </div>
                <div className="panel-content">
                    <div className="ecu-card engine">
                        <div className="ecu-header">
                            <span className="ecu-name">
                                <Cpu size={14} style={{ marginRight: '0.5rem' }} />
                                Engine ECU
                            </span>
                            <span className={`ecu-status ${engineECU?.state || 'off'}`}>
                                {engineECU?.state || 'OFF'}
                            </span>
                        </div>
                        <div className="ecu-signals">
                            <div className="signal-item">
                                <span className="signal-name">RPM</span>
                                <span className="signal-value">{engineECU?.signals?.rpm?.value || 0}</span>
                            </div>
                            <div className="signal-item">
                                <span className="signal-name">Speed</span>
                                <span className="signal-value">{engineECU?.signals?.vehicle_speed?.value || 0} km/h</span>
                            </div>
                            <div className="signal-item">
                                <span className="signal-name">Temp</span>
                                <span className="signal-value">{engineECU?.signals?.engine_temp?.value || 20}°C</span>
                            </div>
                            <div className="signal-item">
                                <span className="signal-name">Throttle</span>
                                <span className="signal-value">{Math.round(engineECU?.signals?.throttle?.value || 0)}%</span>
                            </div>
                        </div>
                    </div>

                    {/* Body Control Module */}
                    <div className="ecu-card bcm">
                        <div className="ecu-header">
                            <span className="ecu-name">
                                <Zap size={14} style={{ marginRight: '0.5rem' }} />
                                Body Control Module
                            </span>
                            <span className={`ecu-status ${bcm?.state || 'off'}`}>
                                {bcm?.state || 'OFF'}
                            </span>
                        </div>
                        <div className="ecu-signals">
                            <div className="signal-item">
                                <span className="signal-name">Lights</span>
                                <span className="signal-value">{bcm?.signals?.headlights?.value || 'off'}</span>
                            </div>
                            <div className="signal-item">
                                <span className="signal-name">Left Turn</span>
                                <span className="signal-value">{bcm?.signals?.left_turn?.value ? 'ON' : 'OFF'}</span>
                            </div>
                            <div className="signal-item">
                                <span className="signal-name">Right Turn</span>
                                <span className="signal-value">{bcm?.signals?.right_turn?.value ? 'ON' : 'OFF'}</span>
                            </div>
                            <div className="signal-item">
                                <span className="signal-name">Wipers</span>
                                <span className="signal-value">{bcm?.signals?.wiper_mode?.value || 'off'}</span>
                            </div>
                        </div>
                    </div>

                    {/* Gateway ECU */}
                    <div className="ecu-card gateway">
                        <div className="ecu-header">
                            <span className="ecu-name">
                                <Gauge size={14} style={{ marginRight: '0.5rem' }} />
                                Gateway
                            </span>
                            <span className={`ecu-status ${gateway?.state || 'off'}`}>
                                {gateway?.state || 'OFF'}
                            </span>
                        </div>
                        <div className="ecu-signals">
                            <div className="signal-item">
                                <span className="signal-name">CAN Load</span>
                                <span className="signal-value">{gateway?.signals?.bus_load_can?.value || 0}%</span>
                            </div>
                            <div className="signal-item">
                                <span className="signal-name">LIN Load</span>
                                <span className="signal-value">{gateway?.signals?.bus_load_lin?.value || 0}%</span>
                            </div>
                            <div className="signal-item">
                                <span className="signal-name">Messages</span>
                                <span className="signal-value">{gateway?.signals?.messages_routed?.value || 0}</span>
                            </div>
                            <div className="signal-item">
                                <span className="signal-name">Errors</span>
                                <span className="signal-value">{gateway?.signals?.errors?.value || 0}</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            {/* Actuator Status */}
            <div className="panel-section">
                <div className="panel-header">
                    <span className="panel-title">Actuators</span>
                </div>
                <div className="panel-content">
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.5rem' }}>
                        <StatusBadge
                            label="Headlights"
                            status={actuators?.headlights?.mode || 'off'}
                            active={actuators?.headlights?.state?.status !== 'off'}
                        />
                        <StatusBadge
                            label="Tail Lights"
                            status={actuators?.tail_lights?.tail_on ? 'on' : 'off'}
                            active={actuators?.tail_lights?.tail_on}
                        />
                        <StatusBadge
                            label="Brake Lights"
                            status={actuators?.tail_lights?.brake_on ? 'on' : 'off'}
                            active={actuators?.tail_lights?.brake_on}
                        />
                        <StatusBadge
                            label="Wiper Motor"
                            status={actuators?.wiper_motor?.speed || 'off'}
                            active={actuators?.wiper_motor?.state?.status !== 'off'}
                        />
                    </div>
                </div>
            </div>
        </>
    );
}

function StatusBadge({ label, status, active }) {
    return (
        <div style={{
            padding: '0.5rem 0.75rem',
            background: active ? 'rgba(63, 185, 80, 0.15)' : 'var(--bg-tertiary)',
            borderRadius: '6px',
            borderLeft: `3px solid ${active ? 'var(--accent-green)' : 'var(--text-muted)'}`,
        }}>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>{label}</div>
            <div style={{
                fontSize: '0.85rem',
                fontWeight: 500,
                color: active ? 'var(--accent-green)' : 'var(--text-secondary)',
                textTransform: 'uppercase'
            }}>
                {status}
            </div>
        </div>
    );
}

export default ECUPanel;
