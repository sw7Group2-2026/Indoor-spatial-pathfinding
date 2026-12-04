import { useState } from 'react'
import type { FormEvent } from 'react'
import type { PointOnRoute } from '@/types'

interface QueryFieldProps {
  startLocation: PointOnRoute
  onFindRoute: (query: string, startLocation: PointOnRoute) => Promise<void>
}

export default function QueryField({
  startLocation,
  onFindRoute,
}: QueryFieldProps) {
  const [isLoading, setIsLoading] = useState(false)

    async function handleRouteSubmit(formData: FormData) {
        const value = formData.get('query')
        const query = typeof value === 'string' ? value.trim() : ''

        if (!query || isLoading) return

        setIsLoading(true)
        try {
            await onFindRoute(query, startLocation)
        } finally {
            setIsLoading(false)
        }
    }

  return (
    <form
        className="mt-4 flex items-end gap-2"
        onSubmit={(event) => {
            event.preventDefault()
            void handleRouteSubmit(new FormData(event.currentTarget))
        }}
        >
      <label className="block min-w-0 flex-1">
        <span className="mb-2 block">Where do you want to go?</span>
        <input
          name="query"
          placeholder="Where’s the nearest toilet?"
          className="min-h-11 w-full rounded-lg border border-gray-300 px-3"
          required
        />
      </label>

      <button
        type="submit"
        disabled={isLoading}
        className="min-h-11 shrink-0 rounded-lg bg-gray-900 px-3 text-white disabled:opacity-60"
      >
        <span role="status">{isLoading ? 'Loading route…' : 'Find route'}</span>
      </button>
    </form>
  )
}