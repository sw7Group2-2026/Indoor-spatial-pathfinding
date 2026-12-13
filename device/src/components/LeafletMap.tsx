import { MapContainer, TileLayer, Polygon, Polyline, CircleMarker, Pane, Marker, useMap } from 'react-leaflet'
import type { LatLngExpression } from 'leaflet'
import L from 'leaflet'
import type { Shape, Coordinate, RouteSegment, PointOnRoute, RouteDestination } from '@/types'
import proj4 from 'proj4'
import { buildingColours } from '@/building_colours'
import markerIcon from 'leaflet/dist/images/marker-icon.png'
import { useEffect, useState } from 'react'
import 'leaflet-rotate'
import { createDestinationIcon, createStartIcon } from '@/assets/mapMarkers'


const rotationOptions = {
  rotate: true,
  touchRotate: true,
  touchZoom: true,
  rotateControl: true,
}

type LeafletMapProps = {
  shapes: Shape[]
  selectedFloor: number
  route: RouteSegment[]
  startLocation: PointOnRoute
  destination: RouteDestination | null
}


export default function LeafletMap({
  shapes,
  selectedFloor,
  route,
  startLocation,
  destination,
}: LeafletMapProps) {


  proj4.defs(
    'EPSG:25832',
    '+proj=utm +zone=32 +ellps=GRS80 +units=m +no_defs +type=crs'
  )

  // Convert start position to denmark
  const [startLng, startLat] = proj4('EPSG:25832', 'WGS84', startLocation.point)

  // Since page rerenders each time a route is gotten, these values update as well
  // Get the last segment of the entire route for desetination
  const destinationSegment = route[route.length - 1]
  const destinationPositions =
    destination && destinationSegment?.floor === selectedFloor
      ? destination.multi_polygon.map((polygon) =>
          polygon.map((ring) =>
            ring.map((point): Coordinate => {
              const [lng, lat] = proj4('EPSG:25832', 'WGS84', point)
              return [lat, lng]
            }),
          ),
        )
      : null

  // This just gets center of the destination and places pin there instead
  const destinationBounds = destinationPositions ? L.polygon(destinationPositions).getBounds() : null
  const destinationPin = destinationBounds?.isValid() ? destinationBounds.getCenter() : null

  // Main shape transformation for all polygons
  // This changes whenever selectedFloor changes because react rerenders it.
  const transformedShapes = shapes
    .filter((shape) => {
      // Don't show exit areas
      if (shape.space_type === 'exit_area') {
        return false
      }

      // Display building regardless of floor
      if (shape.space_type === 'building') {
        return true
      }

      // Check transition area floor restrictions
      const allowedFloors = shape.transition_area_floor_restriction
      if (allowedFloors !== null) {
        return allowedFloors.includes(selectedFloor)
      }

      // Display shapes on the selected floor
      return shape.floor === selectedFloor
    })
    .filter((shape) =>
      Array.isArray(shape.multipolygon) && shape.multipolygon.length > 0
    )
    .map((shape) => ({
      ...shape,
      // Keep the polygons and rings intact while converting each point for Leaflet.
      leafletMultiPolygon: shape.multipolygon.map((polygon) =>
        polygon.map((ring) =>
          ring.map(([x, y]): Coordinate => {
            const [lng, lat] = proj4('EPSG:25832', 'WGS84', [x, y])
            return [lat, lng]
          })
        )
      ),
    }))
      
  const points: LatLngExpression[][] = route
    .filter((segment) => segment.floor === selectedFloor)
    .map((segment) =>
      segment.points.map(([x, y]): Coordinate => {
        const [lng, lat] = proj4('EPSG:25832', 'WGS84', [x, y])
        return [lat, lng]
      })
    )

  // Overriding normal latlng to make more precise polygon smoothing at any zoom level
  // It was broken with previous zoom lvl
  // This keeps fractional pixels to prevent rounding when zooming
  L.Map.include({
    latLngToLayerPoint(latlng: LatLngExpression) {
      return this.project(L.latLng(latlng))
        .subtract(this.getPixelOrigin())
    },
  })

  // Since i'm doing custom rendering and leaflet doesnt like to render things outside of the viewpane
  // i add something called render padding that pads the render so that users can scroll on the map
  // without issue
  const [spacesRenderer] = useState(() =>
    L.svg({ pane: 'spaces', padding: 1 }),
  )

  const startIcon = createStartIcon()
  const destIcon = createDestinationIcon()


  // Leaflet but for react
  // Disabled zoomsnap since it caused buggy rotation, but this broke zoom on computer
  // so i hardcode computer zoom
  return (
    <MapContainer
      {...rotationOptions}
      center={[startLat, startLng]}
      zoom={19}
      minZoom={17}
      maxZoom={22}
      style={{ height: '100%', width: '100%' }}
      bounceAtZoomLimits={false}
      zoomSnap={0}
      wheelPxPerZoomLevel={6}
    >
      <TileLayer
        attribution='&copy; OpenStreetMap contributors'
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        maxNativeZoom={19}
        maxZoom={22}
      />
      <Pane name="buildings" pane="overlayPane" style={{ zIndex: 350 }} />
      <Pane name="spaces" pane="overlayPane" style={{ zIndex: 400 }} />
      <Pane name="stairs-and-elevators" pane="overlayPane" style={{ zIndex: 425 }} />
      <Pane name="routes" pane="overlayPane" style={{ zIndex: 450 }} />
      <Pane name="start-location" pane="overlayPane" style={{ zIndex: 500 }} />
      <Pane name="destination" pane="overlayPane" style={{ zIndex: 650 }} />

      {transformedShapes.map((shape, index) => (
          <Polygon
            key={`${selectedFloor}-${index}`}
            renderer={spacesRenderer}
            positions={shape.leafletMultiPolygon}
            smoothFactor={0}
            noClip={true}
            pathOptions={{
              color: 'black',
              fill: shape.space_type !== 'building',
              fillColor: buildingColours[shape.space_type ?? ''] ?? '#e5e7eb',
              fillOpacity: 1,
              weight: 1,
            }}
          />
        ))}
        {destinationPositions && (
      <Polygon
          renderer={spacesRenderer}
          positions={destinationPositions}
          pathOptions={{
            color: '#dc2626',
            weight: 2,
            fillColor: '#dc2626',
            fillOpacity: 0.2,
          }}
          interactive={false}
        />
      )}
      <Polyline
        pane="routes"
        positions={points}
        pathOptions={{
          color: 'red',
          weight: 3,
          opacity: 1,
        }}
      />
      {startLocation.floor === selectedFloor && (
        <Marker
          position={[startLat, startLng]}
          icon={startIcon}
          alt="Start location"
          interactive={false}
          keyboard={false}
        />
      )}

      {destinationPin && (
        <Marker
          position={destinationPin}
          icon={destIcon}
          alt="Destination"
        />
      )}

    </MapContainer>
  )
}