import { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';

// Fix for default markers in react-leaflet
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const RankingMap = ({ 
  region = "California", 
  university = "Stanford University", 
  regionalScore = 85, 
  universityScore = 92, 
  location = { lat: 37.4419, lng: -122.1430 },
  className = "" 
}) => {
  const [mapReady, setMapReady] = useState(false);

  useEffect(() => {
    // Ensure map is ready after component mount
    const timer = setTimeout(() => setMapReady(true), 100);
    return () => clearTimeout(timer);
  }, []);

  const getScoreColor = (score) => {
    if (score >= 90) return 'text-green-600 dark:text-green-400';
    if (score >= 75) return 'text-blue-600 dark:text-blue-400';
    if (score >= 60) return 'text-yellow-600 dark:text-yellow-400';
    return 'text-red-600 dark:text-red-400';
  };

  const getScoreBadge = (score) => {
    if (score >= 90) return 'bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200';
    if (score >= 75) return 'bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200';
    if (score >= 60) return 'bg-yellow-100 dark:bg-yellow-900 text-yellow-800 dark:text-yellow-200';
    return 'bg-red-100 dark:bg-red-900 text-red-800 dark:text-red-200';
  };

  return (
    <div className={`h-full flex flex-col ${className}`}>
      {/* Scoring Header */}
      <div className="mb-3 space-y-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300">Regional</span>
          </div>
          <div className={`px-2 py-1 rounded-full text-xs font-semibold ${getScoreBadge(regionalScore)}`}>
            {regionalScore}/100
          </div>
        </div>
        
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300">University</span>
          </div>
          <div className={`px-2 py-1 rounded-full text-xs font-semibold ${getScoreBadge(universityScore)}`}>
            {universityScore}/100
          </div>
        </div>
      </div>

      {/* Map Container */}
      <div className="flex-1 min-h-0 rounded-lg overflow-hidden border border-gray-200 dark:border-gray-600">
        {mapReady && (
          <MapContainer
            center={[location.lat, location.lng]}
            zoom={10}
            style={{ height: '100%', width: '100%' }}
            className="z-0"
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            <Marker position={[location.lat, location.lng]}>
              <Popup>
                <div className="text-center">
                  <div className="font-semibold text-gray-800">{region}</div>
                  <div className="text-sm text-gray-600">{university}</div>
                  <div className="mt-2 space-y-1">
                    <div className="text-xs">
                      <span className="font-medium">Regional Score:</span> 
                      <span className={`ml-1 ${getScoreColor(regionalScore)}`}>{regionalScore}/100</span>
                    </div>
                    <div className="text-xs">
                      <span className="font-medium">University Score:</span> 
                      <span className={`ml-1 ${getScoreColor(universityScore)}`}>{universityScore}/100</span>
                    </div>
                  </div>
                </div>
              </Popup>
            </Marker>
          </MapContainer>
        )}
        
        {!mapReady && (
          <div className="h-full flex items-center justify-center bg-gray-100 dark:bg-gray-700">
            <div className="text-center">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500 mx-auto mb-2"></div>
              <div className="text-sm text-gray-500 dark:text-gray-400">Loading map...</div>
            </div>
          </div>
        )}
      </div>

      {/* Location Info */}
      <div className="mt-2 text-xs text-gray-500 dark:text-gray-400 text-center">
        📍 {region} • {university}
      </div>
    </div>
  );
};

export default RankingMap;