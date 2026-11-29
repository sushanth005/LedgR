import { useState, useEffect, useCallback, useRef } from "react";

interface UseApiState<T> {
  data: T | null;
  loading: boolean;
  error: string | null;
  refetch: () => void;
}

export function useApi<T>(fetcher: () => Promise<T>, deps: unknown[] = []): UseApiState<T> {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const counter = useRef(0);

  const refetch = useCallback(() => {
    counter.current += 1;
    const id = counter.current;
    setLoading(true);
    setError(null);
    fetcher()
      .then((result) => {
        if (counter.current === id) {
          setData(result);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (counter.current === id) {
          setError(err?.message || "Request failed");
          setLoading(false);
        }
      });
  }, deps); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    refetch();
  }, [refetch]);

  return { data, loading, error, refetch };
}
