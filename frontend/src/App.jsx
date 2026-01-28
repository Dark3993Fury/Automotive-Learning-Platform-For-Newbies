import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
    Car, Gauge, Cpu, Radio, Activity, Terminal, Settings,
    Power, Circle, CircleDot, ChevronRight, Zap, Droplets,
    Sun, SunDim, Lightbulb, AlertTriangle, Volume2
} from 'lucide-react';

// Components
import StalkPanel from './components/StalkPanel';
import ECUPanel from './components/ECUPanel';
import MessageConsole from './components/MessageConsole';
import TruckAnimation from './components/TruckAnimation';
import UDSPanel from './components/UDSPanel';
import NetworkTopology from './components/NetworkTopology';

function App() {
    // Connection state
    const [connected, setConnected] = useState(false);
    const [state, setState] = useState(null);
    const [messages, setMessages] = useState([]);
    const wsRef = useRef(null);

    // Tab state
    const [activeView, setActiveView] = useState('dashboard');

    // Connect to WebSocket
    useEffect(() => {
        const connectWebSocket = () => {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const wsUrl = `${protocol}//${window.location.hostname}:8080/ws`;

            try {
                wsRef.current = new WebSocket(wsUrl);

                wsRef.current.onopen = () => {
                    console.log('WebSocket connected');
                    setConnected(true);
                };

                wsRef.current.onclose = () => {
                    console.log('WebSocket disconnected');
                    setConnected(false);
                    // Reconnect after 2 seconds
                    setTimeout(connectWebSocket, 2000);
                };

                wsRef.current.onerror = (error) => {
                    console.error('WebSocket error:', error);
                };

                wsRef.current.onmessage = (event) => {
                    try {
                        const message = JSON.parse(event.data);

                        if (message.type === 'state_update' || message.type === 'initial_state') {
                            setState(message.data);
                            // Extract messages from state update
                            if (message.data.messages && message.data.messages.length > 0) {
                                setMessages(message.data.messages);
                            }
                        } else if (message.type === 'messages') {
                            setMessages(message.data);
                        } else if (message.type === 'uds_response') {
                            // Handle UDS response
                            console.log('UDS Response:', message.data);
                        }
                    } catch (e) {
                        console.error('Error parsing message:', e);
                    }
                };
            } catch (error) {
                console.error('Failed to connect:', error);
                setTimeout(connectWebSocket, 2000);
            }
        };

        connectWebSocket();

        return () => {
            if (wsRef.current) {
                wsRef.current.close();
            }
        };
    }, []);

    // Send message helper
    const sendMessage = useCallback((type, data) => {
        if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.stringify({ type, data }));
        }
    }, []);

    // Control handlers
    const handleStalkControl = useCallback((control, value) => {
        sendMessage('stalk_control', { control, value });
    }, [sendMessage]);

    const handleVehicleCommand = useCallback((command, value) => {
        sendMessage('vehicle_command', { command, value });
    }, [sendMessage]);

    const handleUDSRequest = useCallback((service, data = []) => {
        sendMessage('uds_request', { service, data });
    }, [sendMessage]);

    // Add message to log when state updates
    useEffect(() => {
        if (state?.animation) {
            // Request messages periodically
            const interval = setInterval(() => {
                sendMessage('get_messages', { limit: 200 });
            }, 500);
            return () => clearInterval(interval);
        }
    }, [state, sendMessage]);

    return (
        <div className="app-container">
            {/* Header */}
            <header className="header">
                <div className="logo">
                    <div className="logo-icon">
                        <Car size={20} color="white" />
                    </div>
                    <h1>Automotive Learning Platform</h1>
                </div>

                <nav className="nav-tabs">
                    <button
                        className={`console-tab ${activeView === 'dashboard' ? 'active' : ''}`}
                        onClick={() => setActiveView('dashboard')}
                    >
                        <Gauge size={16} /> Dashboard
                    </button>
                    <button
                        className={`console-tab ${activeView === 'topology' ? 'active' : ''}`}
                        onClick={() => setActiveView('topology')}
                    >
                        <Radio size={16} /> Network
                    </button>
                    <button
                        className={`console-tab ${activeView === 'uds' ? 'active' : ''}`}
                        onClick={() => setActiveView('uds')}
                    >
                        <Terminal size={16} /> UDS
                    </button>
                </nav>

                <div className="connection-status">
                    <span className={`status-dot ${connected ? 'connected' : 'disconnected'}`}></span>
                    <span>{connected ? 'Connected' : 'Disconnected'}</span>
                </div>
            </header>

            {/* Left Panel - Controls */}
            <aside className="left-panel">
                <StalkPanel
                    state={state?.stalks}
                    animation={state?.animation}
                    onStalkControl={handleStalkControl}
                    onVehicleCommand={handleVehicleCommand}
                />
            </aside>

            {/* Main Panel - Animation/Visualization */}
            <main className="main-panel">
                {activeView === 'dashboard' && (
                    <TruckAnimation
                        animation={state?.animation}
                        sensors={state?.sensors}
                        connected={connected}
                    />
                )}
                {activeView === 'topology' && (
                    <NetworkTopology
                        ecus={state?.ecus}
                        connected={connected}
                    />
                )}
                {activeView === 'uds' && (
                    <UDSPanel
                        udsState={state?.uds}
                        onRequest={handleUDSRequest}
                    />
                )}
            </main>

            {/* Right Panel - ECU Status */}
            <aside className="right-panel">
                <ECUPanel
                    ecus={state?.ecus}
                    sensors={state?.sensors}
                    actuators={state?.actuators}
                />
            </aside>

            {/* Bottom Panel - Message Console */}
            <div className="console-panel">
                <MessageConsole messages={messages} />
            </div>
        </div>
    );
}

export default App;
