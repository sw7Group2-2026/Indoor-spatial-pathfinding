import { useRef } from 'react'
import { Drawer as DrawerPrimitive } from '@base-ui/react/drawer'
import { buildingColours } from '@/map_utils/building_colours'
import { Drawer, DrawerTitle, DrawerTrigger } from '@/components/ui/drawer'

const handleClass =
  'mx-auto flex h-10 w-32 touch-none flex-col items-center justify-center gap-1.5 rounded-t-xl bg-white'

function HandleLines() {
  return (
    <span aria-hidden="true" className="flex flex-col gap-1.5">
      <span className="h-0.5 w-16 rounded-full bg-black" />
      <span className="h-0.5 w-16 rounded-full bg-black" />
    </span>
  )
}

export default function MapLegend() {
  const portalContainer = useRef<HTMLDivElement>(null)

  return (
    <Drawer modal={false} swipeDirection="down" disablePointerDismissal>
      <DrawerPrimitive.SwipeArea
        swipeDirection="up"
        className="absolute bottom-0 left-1/2 z-10 -translate-x-1/2 touch-none"
      >
        <DrawerTrigger aria-label="Show map legend" className={handleClass}>
          <HandleLines />
        </DrawerTrigger>
      </DrawerPrimitive.SwipeArea>

      <div ref={portalContainer} />

      <DrawerPrimitive.Portal container={portalContainer}>
        <DrawerPrimitive.Viewport className="pointer-events-none absolute inset-0 z-10 overflow-hidden">
          <DrawerPrimitive.Popup
            className="pointer-events-auto absolute inset-x-0 bottom-0 translate-y-[var(--drawer-swipe-movement-y,0px)] transition-transform duration-200 data-[starting-style]:translate-y-full data-[ending-style]:translate-y-full data-[swiping]:transition-none motion-reduce:transition-none"
          >
            <DrawerTitle className="sr-only">Map legend</DrawerTitle>

            <DrawerPrimitive.Close
              aria-label="Hide map legend"
              className={handleClass}
            >
              <HandleLines />
            </DrawerPrimitive.Close>

            <ul className="flex max-h-28 flex-wrap items-center gap-x-5 gap-y-2 overflow-y-auto bg-white px-4 py-3 text-black">
              {Object.entries(buildingColours).map(([type, colour]) => (
                <li key={type} className="flex items-center gap-2 text-sm capitalize">
                  {type.replaceAll('_', ' ')}
                  <span
                    aria-hidden="true"
                    className="h-5 w-9 shrink-0 rounded-md border border-black/15"
                    style={{ backgroundColor: colour }}
                  />
                </li>
              ))}
            </ul>
          </DrawerPrimitive.Popup>
        </DrawerPrimitive.Viewport>
      </DrawerPrimitive.Portal>
    </Drawer>
  )
}