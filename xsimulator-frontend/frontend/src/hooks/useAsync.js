import { useEffect, useState } from 'react'
export default function useAsync(fn) {
  const [state, set] = useState({ loading: true })
  useEffect(() => {
    let live = true
    fn().then((data) => live && set({ data }), (error) => live && set({ error: error.message }))
    return () => { live = false }
  }, [])
  return state
}
