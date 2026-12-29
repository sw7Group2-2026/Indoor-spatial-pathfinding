interface QueryFieldProps {
  onFindRoute: (query: string) => Promise<void>
  isLoading: boolean
}

export default function QueryField({
  onFindRoute,
  isLoading,
}: QueryFieldProps) {

  // Gets the query from the form and removes any whitespace
  // at the beginning and end of the query.
  async function handleRouteSubmit(formData: FormData) {
    const value = formData.get('query')
    const query = typeof value === 'string' ? value.trim() : ''

    // Don't submit an empty query or submit another query while loading
    if (!query || isLoading) return

    await onFindRoute(query)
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
        <input
          name="query"
          placeholder="Where can i read a book?"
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