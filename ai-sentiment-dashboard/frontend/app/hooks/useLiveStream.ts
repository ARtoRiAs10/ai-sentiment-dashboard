"use client";
import { useEffect, useRef, useState } from "react";
import { LiveEvent } from "../types";

export function useLiveStream() {
  const [event, setEvent] = useState<LiveEvent | null>(null);
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const esRef = useRef<EventSource | null>(null);

  useEffect(() => {
    const es = new EventSource("/api/stream/live");
    esRef.current = es;

    es.onopen = () => {
      setConnected(true);
      setError(null);
    };

    es.onmessage = (e) => {
      try {
        const parsed: LiveEvent = JSON.parse(e.data);
        setEvent(parsed);
      } catch {
        // ignore parse errors
      }
    };

    es.onerror = () => {
      setConnected(false);
      setError("Stream disconnected. Reconnecting...");
    };

    return () => {
      es.close();
      setConnected(false);
    };
  }, []);

  return { event, connected, error };
}
