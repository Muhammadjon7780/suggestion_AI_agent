import { Card, Empty } from 'antd';
import { MapContainer, Marker, Popup, TileLayer } from 'react-leaflet';
import L from 'leaflet';
import type { Mashina } from '../types';

// Leaflet default marker ikonkalar Webpack/Vite bilan ishlamaydi —
// CDN'dan o'qiymiz
const defaultIcon = new L.Icon({
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

const busyIcon = new L.Icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png',
  iconRetinaUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

interface Props {
  mashinalar: Mashina[];
  loading: boolean;
}

// Uzbekiston markazi
const UZ_CENTER: [number, number] = [41.0, 65.0];

export function UzbekistanMap({ mashinalar, loading }: Props) {
  const withCoords = mashinalar.filter(m => m.latitude !== null && m.longitude !== null);

  return (
    <Card
      title={`Mashinalar xaritasi (${withCoords.length} ta joylashgan)`}
      loading={loading}
      styles={{ body: { padding: 0 } }}
    >
      {withCoords.length === 0 ? (
        <div style={{ padding: 40 }}>
          <Empty description="Koordinatali mashina yo'q" />
        </div>
      ) : (
        <MapContainer
          center={UZ_CENTER}
          zoom={6}
          style={{ height: 500, width: '100%', borderRadius: '0 0 8px 8px' }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {withCoords.map((m) => (
            <Marker
              key={m.id}
              position={[m.latitude!, m.longitude!]}
              icon={m.status === 'band' ? busyIcon : defaultIcon}
            >
              <Popup>
                <div style={{ minWidth: 180 }}>
                  <div style={{ fontWeight: 600, marginBottom: 4 }}>{m.mashina_raqami}</div>
                  <div style={{ color: '#595959' }}>{m.joriy_lokatsiya}</div>
                  <div style={{ marginTop: 6 }}>
                    Status:{' '}
                    <span style={{ color: m.status === 'bosh' ? '#52c41a' : '#fa541c', fontWeight: 500 }}>
                      {m.status === 'bosh' ? "Bo'sh" : 'Band'}
                    </span>
                  </div>
                  <div style={{ marginTop: 4, fontSize: 12, color: '#8c8c8c' }}>
                    {m.latitude?.toFixed(4)}, {m.longitude?.toFixed(4)}
                  </div>
                </div>
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      )}
    </Card>
  );
}
