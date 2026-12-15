import { useEffect, useState } from 'react'
import { getMaps, getRoute } from '@/api/maps'
import type { RouteDestination, RouteSegment, Shape } from '@/types'
import LeafletMap from '@/components/LeafletMap'
import proj4 from 'proj4'
import QueryField from '@/components/QueryField'
import type { PointOnRoute } from '@/types'
import MapLegend from '@/components/MapLegend'

const floors = [2,1]


// This data below for points is simply for testing to have some base values
const defaultStartLocation: PointOnRoute = {
  floor: 1,
  point: [722900.12,  6172872.71],
}

export default function App() {
  // The first usestate is used to update which current floor is selected. Default value is 1 (floor 1)
  // Second is used to define the map shapes used for leaflet. This has type Shape array and is empty to start
  // Third usestate is used for storing errors from the map in case the data is all messed up
  const [startLocation] = useState(getInitialStartLocation)
  const [selectedFloor, setSelectedFloor] = useState(startLocation.floor)
  const [shapes, setShapes] = useState<Shape[]>([])
  const [route, setRoute] = useState<RouteSegment[]>([])
  const [destination, setDestination] = useState<RouteDestination | null>(null)
  
  // Used for route loading
  const [isLoading, setIsLoading] = useState(false)
  const [routeError, setRouteError] = useState<string | null>(null)


  // Example url for testing. IP_OF_HOST/?floor=2&x=722826.18&y=6172887.49
  // Gets a room on second floor
  // Gets start location frmo the parameters
  function getInitialStartLocation(): PointOnRoute {
    const params = new URLSearchParams(window.location.search)
    const floor = params.get('floor')
    const x = params.get('x')
    const y = params.get('y')

    if (!floor?.trim() || !x?.trim() || !y?.trim()) {
      return defaultStartLocation
    }

    const floorNumber = Number(floor)
    const point: PointOnRoute['point'] = [Number(x), Number(y)]

    // Return default start location if there isn't anything in the parameters
    if (!floors.includes(floorNumber) || !point.every(Number.isFinite)) {
      return defaultStartLocation
    }

    return { floor: floorNumber, point }
  }

  // Use effects run after the component (in this case app) first appear
  // I.E this is when they people enter the website. 
  // So immediatly on entry of website we attempt to query map data, we get it all once
  // Since we'll need to switch anyways between floors. The empty brackets at the end of this
  // Use effect means it won't trigger again (unless the page is reloaded)
  useEffect(() => {
    async function loadMapData(){
      try {
        const mapData = await getMaps()
        setShapes(mapData.shapes)
      } catch (error){
        console.log(error)
      }
    }
    loadMapData()
  }, []);

  async function onFindRoute(query: string, start: PointOnRoute) {
    if (isLoading) return

    setIsLoading(true)
    setRouteError(null)

    try {
      const { route: nextRoute, destination: nextDestination } =
        await getRoute(query, start)

      setRoute(nextRoute)
      setDestination(nextRoute.length > 0 ? nextDestination : null)

      if (nextRoute.length === 0) {
        setRouteError('No route found. Try a different destination.')
      }
    } catch (error) {
      console.error(error)
      setRouteError('Could not load the route. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }
  proj4.defs('EPSG25832', "+proj=utm +zone=32 +ellps=GRS80 +towgs84=0,0,0,0,0,0,0 +units=m +no_defs +type=crs");



  return (
    <main className="mx-auto max-w-xl p-4">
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
        startLocation={startLocation}
        onFindRoute={onFindRoute}
        isLoading={isLoading}
      />
    </main>
  )
}