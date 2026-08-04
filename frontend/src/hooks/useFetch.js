import { useEffect, useState } from 'react';
import { apiFetch } from '../api.js';

/**
 * Minimal data-fetching hook. Wraps the standard useState+useEffect pattern
 * so every page can do:
 *
 *     const { data, error, loading, reload } = useFetch('/tickets');
 *
 * Re-fetches when any item in `deps` changes. The `reload` function lets
 * pages refresh after a mutation (e.g. after creating a comment).
 */
export function useFetch(path, deps = []) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);

    apiFetch(path)
      .then((res) => {
        if (!cancelled) setData(res);
      })
      .catch((err) => {
        if (!cancelled) setError(err);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [path, reloadKey, ...deps]);

  function reload() {
    setReloadKey((k) => k + 1);
  }

  return { data, error, loading, reload };
}
