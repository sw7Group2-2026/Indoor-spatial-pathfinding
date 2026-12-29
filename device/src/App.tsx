import { useEffect, useState } from 'react'
import { getMaps, getRoute } from '@/api/maps'
import type { PointOnRoute, RouteDestination, RouteSegment, Shape } from '@/types'

import LeafletMap from '@/components/LeafletMap'
import QueryField from '@/components/QueryField'
import MapLegend from '@/components/MapLegend'

import { getStartLocation, toLeafletPolygon } from '@/map_utils/mapDataUtils'

const floors = [2,1]


// This data below for points is simply for testing to have some base values
const defaultStartLocation: PointOnRoute = {
  floor: 1,
  point: [722900.12,  6172872.71],
}

export default function App() {
  // Gets the starting location from the URL parameters.
  // If no valid parameters are provided we use the default starting location.
  const [startLocation] = useState(() => getStartLocation(defaultStartLocation, floors))

  // Used to update which floor is currently selected
  const [selectedFloor, setSelectedFloor] = useState(startLocation.floor)

  // Used to store the map shapes used for Leaflet.
  const [shapes, setShapes] = useState<Shape[]>([])

  // Used for storing the route segments and destination
  const [route, setRoute] = useState<RouteSegment[]>([])
  const [destination, setDestination] = useState<RouteDestination | null>(null)

  // Used for route loading
  const [isLoading, setIsLoading] = useState(false)
  const [routeError, setRouteError] = useState<string | null>(null)
  


  // Use effects run after the component (in this case app) first appear
  // I.E this is when they people enter the website. 
  // So immediatly on entry of website we attempt to query map data, we get it all once
  // Since we'll need to switch anyways between floors. The empty brackets at the end of this
  // Use effect means it won't trigger again (unless the page is reloaded)
  useEffect(() => {
    async function loadMapData() {
      try {
        const mapData = await getMaps()

        // Map geometries dont change once we've received them from backend
        // Therefore we convert them once when receiving data
        // The ...shape just uses spread notation to spread the
        // floor visibility and space type for every other shape
        const shapes = mapData.shapes.map(shape => ({
          ...shape,
          multipolygon: toLeafletPolygon(shape.multipolygon),
        }))

        setShapes(shapes)
      } catch (error) {
        console.error(error)
      }
    }

    void loadMapData()
  }, [])

  async function onFindRoute(query: string) {
    if (isLoading) return

    setIsLoading(true)
    setRouteError(null)

    try {
      // The query is gotten through the query parameter which is within the queryfield file
      const { route, destination } = await getRoute(query, startLocation)

      setRoute(route)
      setDestination(route.length > 0 ? destination : null)

      if (!route.length) {
        setRouteError('No route found. Try a different destination.')
      }
    } catch (error) {
      console.error(error)
      setRouteError('Could not load the route. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
   <main className="mx-auto w-full max-w-7xl p-4">
      <div className="relative h-[90dvh] overflow-hidden rounded-xl bg-gray-200">
        <div className="relative z-0 h-full w-full" inert={isLoading}>
          <div className="relative z-0 h-full w-full">
            <LeafletMap
              shapes={shapes}
              selectedFloor={selectedFloor}
              route={route}
              startLocation={startLocation}
              destination={destination}
            />
          </div>

          <div className="absolute bottom-3 right-3 grid gap-2">
            {floors.map((floor) => (
              <button
                key={floor}
                type="button"
                aria-pressed={selectedFloor === floor}
                onClick={() => setSelectedFloor(floor)}
                className="size-11 rounded-full bg-white aria-pressed:bg-gray-900 aria-pressed:text-white"
              >
                {floor}
              </button>
            ))}
          </div>

          <MapLegend />
        </div>

        {isLoading && (
          <div className="absolute inset-0 z-10 grid place-items-center bg-black/10">
            <p role="status" className="rounded-lg bg-white px-4 py-2 shadow">
              Loading route…
            </p>
          </div>
        )}

        {routeError && (
          <div className="pointer-events-none absolute inset-0 z-10 grid place-items-center px-4">
            <p
              role="alert"
              className="rounded-lg bg-red-50 px-4 py-2 text-center text-sm text-red-900 shadow"
            >
              {routeError}
            </p>
          </div>
        )}
      </div>

      <QueryField
        onFindRoute={onFindRoute}
        isLoading={isLoading}
      />
    </main>
  )
}