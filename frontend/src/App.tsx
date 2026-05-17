import { useState, useEffect } from 'react'
import { MapContainer, TileLayer, Marker, Popup, Circle, useMapEvents } from 'react-leaflet'
import L from 'leaflet'
import axios from 'axios'
import './App.css'

interface Node {
  id: string
  name: string
  lat: number
  lon: number
  altitude_m: number
  frequency_mhz: number
  tx_power_dbm: number
  antenna_gain_dbi: number
  antenna_height_m: number
  is_virtual: boolean
  role?: string
  last_seen?: string
  relay_active?: boolean
}

interface Coverage {
  radius: number
}

const API_BASE = 'http://localhost:8000/api'

function MapClickHandler({ onMapClick }: { onMapClick: (lat: number, lon: number) => void }) {
  useMapEvents({
    click(e) {
      onMapClick(e.latlng.lat, e.latlng.lng)
    }
  })
  return null
}

function App() {
  const [nodes, setNodes] = useState<Node[]>([])
  const [coverage, setCoverage] = useState<Record<string, Coverage>>({})
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string>('')
  const [mapCenter, setMapCenter] = useState<[number, number]>([52.1326, 5.2913]) // Netherlands center
  const [selectedNode, setSelectedNode] = useState<Node | null>(null)
  const [showCombinedCoverage, setShowCombinedCoverage] = useState(true)

  const fetchNodes = async () => {
    try {
      setLoading(true)
      const [realRes, virtualRes] = await Promise.all([
        axios.get(`${API_BASE}/nodes`),
        axios.get(`${API_BASE}/virtual-nodes`)
      ])
      const allNodes = [...(realRes.data || []), ...(virtualRes.data || [])]
      setNodes(allNodes)
      setError('')

      // Fetch coverage for all nodes
      const covData: Record<string, Coverage> = {}
      for (const node of allNodes) {
        try {
          const res = await axios.get(`${API_BASE}/coverage/${node.id}`)
          covData[node.id] = res.data
        } catch { }
      }
      setCoverage(covData)
    } catch (err) {
      setError('Fout bij laden nodes')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchNodes()
    const interval = setInterval(fetchNodes, 30000)
    return () => clearInterval(interval)
  }, [])

  const handleMapClick = async (lat: number, lon: number) => {
    const name = prompt('Voer naam in voor nieuwe node:')
    if (!name) return

    try {
      const newNode = {
        name,
        lat,
        lon,
        altitude_m: 10,
        frequency_mhz: 866,
        tx_power_dbm: 14,
        antenna_gain_dbi: 0,
        antenna_height_m: 2
      }
      await axios.post(`${API_BASE}/virtual-nodes`, newNode)
      await fetchNodes()
    } catch {
      setError('Fout bij toevoegen node')
    }
  }

  const handleDeleteNode = async (id: string) => {
    if (!confirm('Zeker?')) return
    try {
      await axios.delete(`${API_BASE}/virtual-nodes/${id}`)
      await fetchNodes()
    } catch {
      setError('Fout bij verwijderen node')
    }
  }

  const realIcon = new L.Icon({
    iconUrl: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSI4IiBmaWxsPSIjRUYyIiBzdHJva2U9IiMzMzMiIHN0cm9rZS13aWR0aD0iMiIvPjwvc3ZnPg==',
    iconSize: [24, 24],
    popupAnchor: [0, -12]
  })

  const virtualIcon = new L.Icon({
    iconUrl: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB4PSI0IiB5PSI0IiB3aWR0aD0iMTYiIGhlaWdodD0iMTYiIGZpbGw9IiMwOEI4RDAiIHN0cm9rZT0iIzMzMyIgc3Ryb2tlLXdpZHRoPSIyIi8+PC9zdmc+',
    iconSize: [24, 24],
    popupAnchor: [0, -12]
  })

  return (
    <div style={{ display: 'flex', height: '100vh', fontFamily: 'sans-serif' }}>
      {/* Sidebar */}
      <div style={{
        width: '300px',
        background: '#1a1a1a',
        color: '#fff',
        padding: '1rem',
        overflowY: 'auto',
        borderRight: '1px solid #333'
      }}>
        <h2 style={{ marginTop: 0, color: '#0fb4d4' }}>MeshPlanner</h2>

        {error && <div style={{ background: '#f44', padding: '0.5rem', marginBottom: '1rem', borderRadius: '4px' }}>{error}</div>}

        <div style={{ marginBottom: '1rem' }}>
          <label style={{ display: 'block', marginBottom: '0.5rem' }}>
            <input
              type="checkbox"
              checked={showCombinedCoverage}
              onChange={(e) => setShowCombinedCoverage(e.target.checked)}
            />
            {' '}Gecombineerde dekking
          </label>
        </div>

        {loading && <p>Laden...</p>}

        <div>
          <h3 style={{ fontSize: '0.9rem', color: '#888', marginBottom: '0.5rem' }}>NODES ({nodes.length})</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            {nodes.map(node => (
              <button
                key={node.id}
                onClick={() => setSelectedNode(node)}
                style={{
                  background: node.is_virtual ? '#1a4a5a' : '#4a1a1a',
                  color: '#fff',
                  border: selectedNode?.id === node.id ? '2px solid #0fb4d4' : '1px solid #444',
                  padding: '0.5rem',
                  borderRadius: '4px',
                  textAlign: 'left',
                  cursor: 'pointer'
                }}
              >
                <div style={{ fontSize: '0.9rem', fontWeight: 'bold' }}>{node.name}</div>
                <div style={{ fontSize: '0.75rem', color: '#aaa' }}>
                  {node.is_virtual ? '⬜ Virtueel' : '🔴 Echt'} | {node.frequency_mhz} MHz
                </div>
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Map */}
      <div style={{ flex: 1 }}>
        <MapContainer center={mapCenter} zoom={13} style={{ height: '100%' }}>
          <TileLayer
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            attribution='&copy; OpenStreetMap contributors'
          />

          <MapClickHandler onMapClick={handleMapClick} />

          {/* Coverage circles */}
          {nodes.map(node => (
            coverage[node.id] && (
              <Circle
                key={`cov-${node.id}`}
                center={[node.lat, node.lon]}
                radius={coverage[node.id].radius || 1000}
                pathOptions={{
                  color: node.is_virtual ? '#0fb4d4' : '#f44',
                  weight: 1,
                  opacity: 0.3,
                  fillOpacity: 0.1
                }}
              />
            )
          ))}

          {/* Markers */}
          {nodes.map(node => (
            <Marker
              key={node.id}
              position={[node.lat, node.lon]}
              icon={node.is_virtual ? virtualIcon : realIcon}
            >
              <Popup>
                <div style={{ minWidth: '200px' }}>
                  <h4 style={{ margin: '0 0 0.5rem 0' }}>{node.name}</h4>
                  <p style={{ margin: '0.25rem 0', fontSize: '0.9rem' }}>
                    {node.is_virtual ? '⬜ Virtueel' : '🔴 Echt'}
                  </p>
                  <p style={{ margin: '0.25rem 0', fontSize: '0.85rem', color: '#666' }}>
                    Freq: {node.frequency_mhz} MHz<br/>
                    TX: {node.tx_power_dbm} dBm<br/>
                    Antenna: {node.antenna_gain_dbi} dBi<br/>
                    Hoogte: {node.antenna_height_m}m
                  </p>
                  {node.is_virtual && (
                    <button
                      onClick={() => handleDeleteNode(node.id)}
                      style={{
                        marginTop: '0.5rem',
                        padding: '0.25rem 0.5rem',
                        background: '#f44',
                        color: '#fff',
                        border: 'none',
                        borderRadius: '3px',
                        cursor: 'pointer',
                        fontSize: '0.85rem'
                      }}
                    >
                      Verwijderen
                    </button>
                  )}
                </div>
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      </div>
    </div>
  )
}

export default App
