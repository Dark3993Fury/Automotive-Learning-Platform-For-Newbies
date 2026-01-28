import React from 'react';
import {
    ArrowLeft, ArrowRight, AlertTriangle, Sun, SunDim,
    Lightbulb, Droplets, Power, Volume2
} from 'lucide-react';

function StalkPanel({ state, animation, onStalkControl, onVehicleCommand }) {
    const stallState = state?.state || {};
    const isEngineRunning = animation?.engine_running || false;

    return (
        <>
            {/* Engine Control */}
            <div className="panel-section">
                <div className="panel-header">
                    <span className="panel-title">Vehicle Control</span>
                </div>
                <div className="panel-content">
                    <div className="button-group" style={{ marginBottom: '1rem' }}>
                        <button
                            className={`btn ${isEngineRunning ? 'btn-danger' : 'btn-success'}`}
                            onClick={() => onVehicleCommand(isEngineRunning ? 'stop_engine' : 'start_engine')}
                            style={{ flex: 1 }}
                        >
                            <Power size={16} />
                            {isEngineRunning ? 'Stop Engine' : 'Start Engine'}
                        </button>
                    </div>

                    {/* Speed Control */}
                    <div className="control-group">
                        <label className="control-label">Vehicle Speed</label>
                        <input
                            type="range"
                            min="0"
                            max="120"
                            value={animation?.speed || 0}
                            onChange={(e) => onVehicleCommand('set_speed', parseInt(e.target.value))}
                            style={{ width: '100%' }}
                        />
                        <div style={{ textAlign: 'center', fontFamily: 'var(--font-mono)', marginTop: '0.5rem' }}>
                            {Math.round(animation?.speed || 0)} km/h
                        </div>
                    </div>
                </div>
            </div>

            {/* Turn Signal Stalk */}
            <div className="panel-section">
                <div className="panel-header">
                    <span className="panel-title">Turn Signal Stalk</span>
                    <span className="info-badge">?</span>
                </div>
                <div className="panel-content">
                    <div className="toggle-group">
                        <button
                            className={`toggle-btn ${stallState.turn_signal_value === 1 ? 'active' : ''}`}
                            onClick={() => onStalkControl('turn_signal', 1)}
                        >
                            <ArrowLeft size={14} /> Left
                        </button>
                        <button
                            className={`toggle-btn ${stallState.turn_signal_value === 0 ? 'active' : ''}`}
                            onClick={() => onStalkControl('turn_signal', 0)}
                        >
                            Off
                        </button>
                        <button
                            className={`toggle-btn ${stallState.turn_signal_value === 2 ? 'active' : ''}`}
                            onClick={() => onStalkControl('turn_signal', 2)}
                        >
                            Right <ArrowRight size={14} />
                        </button>
                    </div>

                    {/* Hazard */}
                    <button
                        className={`btn ${stallState.hazard ? 'btn-warning' : 'btn-secondary'}`}
                        onClick={() => onStalkControl('hazard', !stallState.hazard)}
                        style={{ width: '100%', marginTop: '0.75rem', justifyContent: 'center' }}
                    >
                        <AlertTriangle size={16} />
                        Hazard Lights {stallState.hazard ? 'ON' : 'OFF'}
                    </button>

                    {/* Visual indicator */}
                    <div style={{
                        display: 'flex',
                        justifyContent: 'center',
                        gap: '3rem',
                        marginTop: '1rem',
                        padding: '0.5rem'
                    }}>
                        <div style={{
                            width: '30px',
                            height: '30px',
                            borderRadius: '4px',
                            background: (animation?.left_turn && animation?.blinker_on) || (animation?.hazard && animation?.blinker_on)
                                ? 'var(--accent-orange)'
                                : 'var(--bg-tertiary)',
                            boxShadow: (animation?.left_turn && animation?.blinker_on) || (animation?.hazard && animation?.blinker_on)
                                ? '0 0 15px var(--accent-orange)'
                                : 'none',
                            transition: 'all 0.1s'
                        }}>
                            <ArrowLeft size={20} style={{ margin: '5px', opacity: animation?.left_turn ? 1 : 0.3 }} />
                        </div>
                        <div style={{
                            width: '30px',
                            height: '30px',
                            borderRadius: '4px',
                            background: (animation?.right_turn && animation?.blinker_on) || (animation?.hazard && animation?.blinker_on)
                                ? 'var(--accent-orange)'
                                : 'var(--bg-tertiary)',
                            boxShadow: (animation?.right_turn && animation?.blinker_on) || (animation?.hazard && animation?.blinker_on)
                                ? '0 0 15px var(--accent-orange)'
                                : 'none',
                            transition: 'all 0.1s'
                        }}>
                            <ArrowRight size={20} style={{ margin: '5px', opacity: animation?.right_turn ? 1 : 0.3 }} />
                        </div>
                    </div>
                </div>
            </div>

            {/* Light Switch */}
            <div className="panel-section">
                <div className="panel-header">
                    <span className="panel-title">Light Switch</span>
                </div>
                <div className="panel-content">
                    <div className="toggle-group">
                        <button
                            className={`toggle-btn ${stallState.light_value === 0 ? 'active' : ''}`}
                            onClick={() => onStalkControl('light', 0)}
                        >
                            Off
                        </button>
                        <button
                            className={`toggle-btn ${stallState.light_value === 1 ? 'active' : ''}`}
                            onClick={() => onStalkControl('light', 1)}
                        >
                            <SunDim size={14} />
                        </button>
                        <button
                            className={`toggle-btn ${stallState.light_value === 2 ? 'active' : ''}`}
                            onClick={() => onStalkControl('light', 2)}
                        >
                            <Sun size={14} />
                        </button>
                        <button
                            className={`toggle-btn ${stallState.light_value === 3 ? 'active' : ''}`}
                            onClick={() => onStalkControl('light', 3)}
                        >
                            <Lightbulb size={14} />
                        </button>
                    </div>
                    <div style={{
                        display: 'flex',
                        justifyContent: 'space-around',
                        fontSize: '0.7rem',
                        color: 'var(--text-muted)',
                        marginTop: '0.5rem'
                    }}>
                        <span>Off</span>
                        <span>Park</span>
                        <span>Low</span>
                        <span>High</span>
                    </div>
                </div>
            </div>

            {/* Wiper Stalk */}
            <div className="panel-section">
                <div className="panel-header">
                    <span className="panel-title">Wiper Stalk</span>
                </div>
                <div className="panel-content">
                    <div className="toggle-group">
                        <button
                            className={`toggle-btn ${stallState.wiper_value === 0 ? 'active' : ''}`}
                            onClick={() => onStalkControl('wiper', 0)}
                        >
                            Off
                        </button>
                        <button
                            className={`toggle-btn ${stallState.wiper_value === 1 ? 'active' : ''}`}
                            onClick={() => onStalkControl('wiper', 1)}
                        >
                            Int
                        </button>
                        <button
                            className={`toggle-btn ${stallState.wiper_value === 4 ? 'active' : ''}`}
                            onClick={() => onStalkControl('wiper', 4)}
                        >
                            Low
                        </button>
                        <button
                            className={`toggle-btn ${stallState.wiper_value === 5 ? 'active' : ''}`}
                            onClick={() => onStalkControl('wiper', 5)}
                        >
                            <Droplets size={14} />
                        </button>
                    </div>

                    {/* Wiper position indicator */}
                    <div style={{ marginTop: '1rem', textAlign: 'center' }}>
                        <div style={{
                            width: '100%',
                            height: '4px',
                            background: 'var(--bg-tertiary)',
                            borderRadius: '2px',
                            position: 'relative'
                        }}>
                            <div style={{
                                position: 'absolute',
                                width: '10px',
                                height: '10px',
                                background: 'var(--accent-blue)',
                                borderRadius: '50%',
                                top: '-3px',
                                left: `${(animation?.wiper_position || 0) / 180 * 100}%`,
                                transform: 'translateX(-50%)',
                                transition: 'left 0.1s linear'
                            }} />
                        </div>
                        <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                            Position: {Math.round(animation?.wiper_position || 0)}°
                        </span>
                    </div>
                </div>
            </div>

            {/* Horn */}
            <div className="panel-section">
                <div className="panel-header">
                    <span className="panel-title">Horn</span>
                </div>
                <div className="panel-content">
                    <button
                        className="btn btn-secondary"
                        style={{ width: '100%', justifyContent: 'center' }}
                        onMouseDown={() => onStalkControl('horn', true)}
                        onMouseUp={() => onStalkControl('horn', false)}
                        onMouseLeave={() => onStalkControl('horn', false)}
                    >
                        <Volume2 size={16} />
                        Press & Hold
                    </button>
                </div>
            </div>
        </>
    );
}

export default StalkPanel;
